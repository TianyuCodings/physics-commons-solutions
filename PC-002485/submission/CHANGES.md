# Summary of Changes Addressing Reviewers' Requests on Issue #12768

This revision addresses both numbered reviewer requests on Physics Commons Issue `#12768` for **PC-002485**, with every updated analytical derivation and numerical result independently reproduced and asserted in `verify.py` (exits `0` in `103.42 s` with `OMP_NUM_THREADS=2`, or `124.80 s` with default thread settings; Python 3 stdlib + `numpy` + `scipy` only).

---

## Request 1: Fixed-$C_0$ Pionless-EFT Derivative & $2.5\times$ $^3\mathrm{He}$ Discrepancy in `arXiv:2502.15409`

### 1A. Fixed-$C_0$ sharp-cutoff pionless-EFT deuteron derivative
- **What was wrong before:** `SOLUTION.md` (lines 5, 63–64, 150–153) and `verify.py` (line 170) stated the truncated gap equation $C_0^{-1}(\Lambda) = \frac{m_N}{4\pi}(\gamma - \frac{2}{\pi}\Lambda)$ but differentiated it erroneously as $-1 + \frac{4\Lambda}{\pi\gamma}$, printing $+4.57, +11.54, +15.72, +26.86$ at $\Lambda = 200, 450, 600, 1000\,\mathrm{MeV}$.
- **What changed:**
  1. Corrected the algebraic derivative of the **truncated** gap equation $C_0^{-1} = \frac{m_N}{4\pi}(\gamma - \frac{2}{\pi}\Lambda)$ (using $B_d = \gamma^2/m_N \implies \partial\ln B_d/\partial\ln m_N = 2\,\partial\ln\gamma/\partial\ln m_N - 1$) to **$-3 + \frac{4\Lambda}{\pi\gamma}$**.
  2. Derived and numerically solved the **exact** sharp-cutoff gap equation $C_0^{-1}(\Lambda) = -\frac{m_N}{2\pi^2}[\Lambda - \gamma\arctan(\Lambda/\gamma)]$, obtaining the exact closed-form derivative (identically equal to $\langle T\rangle_d / B_d$, verified in `verify.py` by numerical root-finding + finite differences and by direct Gauss–Legendre quadrature to $<10^{-8}$):
     $$\left.\frac{\partial \ln B_d}{\partial \ln m_N}\right|_{C_0,\,\text{exact}} = \frac{2(x - \arctan x)}{\arctan x - \frac{x}{1+x^2}} - 1 = \frac{4\Lambda}{\pi\gamma} + \left(\frac{16}{\pi^2} - 3\right) + \mathcal{O}\!\left(\frac{\gamma}{\Lambda}\right), \qquad x \equiv \frac{\Lambda}{\gamma},$$
     and explained why the $\mathcal{O}(1)$ constant shift $+\frac{16}{\pi^2} \approx +1.621$ is missed if the $\mathcal{O}(\gamma^2/\Lambda)$ subleading term in $C_0^{-1}$ is dropped prior to differentiation.

| $\Lambda$ [MeV] | Before (`-1 + 4Λ/(πγ)`) | After: Exact sharp-cutoff (`Exact(an) = Exact(num) = <T>_d/B_d`) | After: Exact large-$\Lambda$ (`4Λ/(πγ) - 3 + 16/π²`) | After: Corrected truncated (`-3 + 4Λ/(πγ)`) |
|---:|---:|---:|---:|---:|
| $200.0$ | $+4.57$ | **$+4.3677$ ($+4.37$)** | $+4.1930$ | $+2.5719$ ($+2.57$) |
| $450.0$ | $+11.54$ | **$+11.2373$ ($+11.24$)** | $+11.1579$ | $+9.5368$ ($+9.54$) |
| $600.0$ | $+15.72$ | **$+15.3965$ ($+15.40$)** | $+15.3368$ | $+13.7157$ ($+13.72$) |
| $1000.0$ | $+26.86$ | **$+26.5166$ ($+26.52$)** | $+26.4806$ | $+24.8595$ ($+24.86$) |

### 1B. Direct 3-body calculation diagnosing the $2.5\times$ $^3\mathrm{He}$ discrepancy in `arXiv:2502.15409`
- **What was wrong before:** `SOLUTION.md` (lines 46, 116, 267) asserted qualitatively—without a supporting 3-body calculation—that effective-range and three-body-force shifts reduce `arXiv:2502.15409`'s Eq. (3.7) value $K_{B(^3\mathrm{He})}^{m_N} = 9.05$ to NLEFT's $3.662$.
- **What changed:** Added **Section 4B** in `verify.py` and the corresponding quantitative derivation in `SOLUTION.md` Sec. 4, performing two explicit momentum-space three-body calculations:
  1. **Model-independent coupled-channel LO (and iterated NLO) pionless-EFT STM equations** (`nucl-th/9906032`, `arXiv:0704.3726`), benchmarked against the 3-boson Efimov period ($L_1/L_0 = 22.931$ vs asymptotic $22.694$) and unitary-limit binding ($B_3(B_d=0)/B_3(\text{phys}) = 0.501$, unitary $0.569$): yields cutoff-independent fixed-$\Lambda_*$ log-derivatives $K_{B(^3\mathrm{H})}^{B_d} = +0.310$, $K_{B(^3\mathrm{H})}^{a_s} = +0.0615$ ($^3\mathrm{He}$: $+0.329$, $+0.0625$; NLO effective-range insertion at $\Lambda=200\,\mathrm{MeV}$: $+0.337$, $+0.0778$), giving $K_{B_3}^{m_N}|_{\text{LO STM},\Lambda_*} = +1.77$ ($^3\mathrm{H}$) / $+1.90$ ($^3\mathrm{He}$) with NLEFT's 2N slopes.
  2. **Fixed-potential 3-body Faddeev model** (rank-1 separable Yamaguchi 2N potential + fixed Gaussian 3N force, solved numerically as a finite-range potential model distinct from ab-initio QCD/NLEFT) matched to NLEFT's 2N slopes ($K_{B_d}^{m_N} = 5.276$, $K_{a_s}^{m_N} = 13.437$) and $B(^3\mathrm{H}) = 8.482\,\mathrm{MeV}$: directly reproduces NLEFT to $2.2\%$ (**$K_{B(^3\mathrm{H})}^{m_N} = +3.555$** vs NLEFT $+3.477 \pm 0.039$; $\Lambda_3 = 250\text{--}400\,\mathrm{MeV} \implies +3.581\text{--}+3.527$; Coulomb-adjusted $^3\mathrm{He}$ $+3.85\text{--}+3.91$ vs NLEFT $+3.662 \pm 0.066$) with the exact chain-rule decomposition $+0.509(5.276+1) + 0.109(13.437) - 0.113 - 1 = +3.555$ and ratio $K_{B(^3\mathrm{H})}^{m_N}/K_{B_d}^{m_N} = 0.674$ (matching NLEFT $0.659$, AV18 $0.682$, AV14 $0.695$).
  3. This explicitly shows that the $2.5\times$ gap in `arXiv:2502.15409` ($9.05$ vs $3.662$) comes from `arXiv:2502.15409` Eq. (3.7) using the $K_{B_3}^{B_d} = 1.41$ coefficient from `arXiv:1012.3840` Eq. (7) (which is $2.8\text{--}4.5\times$ larger than both LO/NLO fixed-$\Lambda_*$ STM and fixed-potential 3-body Faddeev) and omitting the explicit $-1$ kinetic mass-scaling term in $B_3 = \kappa_3^2/m_N$ (and $+1$ in $\gamma_t = \sqrt{m_N B_d}$) and fixed-potential 3N-force scaling.

---

## Request 2: $A=5$ Resonance Shifts Following Berengut, Flambaum, & Dmitriev (`arXiv:0907.2288`, Sec. III)

- **What was wrong before:** `SOLUTION.md` (lines 21, 32, 123, 212–213) and `verify.py` (lines 793–798) implemented only the **minimum** equal-fractional-shift prescription ($K_{^5\mathrm{He}^*} = K_{^5\mathrm{He}}$, $K_{^5\mathrm{Li}^*} = K_{^5\mathrm{He}}$), rather than the **recommended midpoint average** of the minimum and equal-absolute-shift cases in `arXiv:0907.2288` Sec. III, and omitted the resonance-prescription systematic uncertainty.
- **What changed:**
  1. Benchmarked the `arXiv:0907.2288` Sec. III light-quark formulas in `verify.py` using experimental $B_{^5\mathrm{He}} = 27.41\,\mathrm{MeV}$ and $B_{^5\mathrm{Li}} = 26.33\,\mathrm{MeV}$ ($K_{^5\mathrm{He}^*}^q = -3.19/-2.21$ and $K_{^5\mathrm{Li}^*}^q = -3.35/-2.29$, reproducing the published values).
  2. Evaluated all three prescriptions continuously via $B_{5,\mathrm{eff}}(\alpha) = (1-\alpha)B_{5^*} + \alpha B_{5,\mathrm{g.s.}}$ for $\alpha = 0$ (min), $\alpha = 1/2$ (**BFD recommended average**, adopted as primary $+\delta E_r$ result), and $\alpha = 1$ (max, equal-absolute shift), propagating both the correlated hadronic uncertainty $\sigma_{\mathrm{had}}$ and the correlated prescription half-spread $\sigma_{\mathrm{pres}} = \frac{1}{2}|v_{\max} - v_{\min}|$ into all reaction rates and into the full 12-reaction + weak BBN ODE network (for both AV18+UIX and AV14).

### Before vs. After Numbers (AV18+UIX with $A=5$ Resonance Shifts)

| Quantity | Before (BFD min only, $\alpha=0$) | After: **BFD avg ($\alpha=1/2$, total)** | Breakdown ($\sigma_{\mathrm{had}} / \sigma_{\mathrm{pres}}$) | After: BFD max ($\alpha=1$) |
|---|---:|---:|---:|---:|
| $\partial E_r(^5\mathrm{He}^*)/\partial\ln m_s$ [MeV] | $+1.63 \pm 2.65$ | **$-3.59 \pm 12.47$** | $11.32\,/\,5.22$ | $-8.82 \pm 25.28$ |
| $\partial E_r(^5\mathrm{Li}^*)/\partial\ln m_s$ [MeV] | $+2.04 \pm 3.73$ | **$-3.14 \pm 11.36$** | $10.11\,/\,5.18$ | $-8.31 \pm 23.95$ |
| $\partial\ln\langle\sigma v\rangle_{t(d,n)^4\mathrm{He}}/\partial\ln m_s$ ($T_9=0.8$) | $+24.06 \pm 39.47$ | **$-52.57 \pm 182.29$** | $165.41\,/\,76.63$ | $-129.20 \pm 370.19$ |
| $\partial\ln\langle\sigma v\rangle_{t(d,n)^4\mathrm{He}}/\partial\ln m_s$ ($T_9=0.3$) | $+12.92 \pm 21.43$ | **$-28.12 \pm 97.37$** | $88.30\,/\,41.04$ | $-69.15 \pm 197.98$ |
| $\partial\ln\langle\sigma v\rangle_{^3\mathrm{He}(d,p)^4\mathrm{He}}/\partial\ln m_s$ ($T_9=0.8$) | $-1.09 \pm 1.50$ | **$+2.01 \pm 7.46$** | $6.78\,/\,3.10$ | $+5.10 \pm 15.07$ |
| $\partial\ln\langle\sigma v\rangle_{^3\mathrm{He}(d,p)^4\mathrm{He}}/\partial\ln m_s$ ($T_9=0.3$) | $-12.78 \pm 22.77$ | **$+19.86 \pm 72.27$** | $64.48\,/\,32.64$ | $+52.49 \pm 151.70$ |
| $\partial\ln(\mathrm{D/H})/\partial\ln m_s$ (AV18+UIX) | $-3.87 \pm 9.89$ | **$-5.68 \pm 14.82$** | $14.71\,/\,1.80$ | $-7.48 \pm 19.53$ |
| $\partial\ln(^3\mathrm{He/H})/\partial\ln m_s$ (AV18+UIX) | $+5.76 \pm 10.77$ | **$-10.03 \pm 35.18$** | $31.44\,/\,15.79$ | $-25.82 \pm 73.64$ |
| $\partial\ln Y_P/\partial\ln m_s$ (AV18+UIX) | $+0.571 \pm 1.227$ | **$+0.573 \pm 1.231$** | $1.231\,/\,0.001$ | $+0.574 \pm 1.234$ |
| $\partial\ln(^7\mathrm{Li/H})/\partial\ln m_s$ (AV18+UIX) | $+28.43 \pm 71.98$ | **$+17.65 \pm 44.51$** | $43.19\,/\,10.77$ | $+6.88 \pm 14.41$ |
| $\partial\ln(\mathrm{D/H})/\partial\ln m_s$ (AV14, new $+\delta E_r$ row) | *(not previously shown)* | **$-4.30 \pm 9.47$** | $9.36\,/\,1.40$ | $-5.70 \pm 12.56$ |
| $\partial\ln(^3\mathrm{He/H})/\partial\ln m_s$ (AV14, new $+\delta E_r$ row) | *(not previously shown)* | **$-8.56 \pm 27.37$** | $24.49\,/\,12.22$ | $-20.78 \pm 52.50$ |
| $\partial\ln Y_P/\partial\ln m_s$ (AV14, new $+\delta E_r$ row) | *(not previously shown)* | **$+0.428 \pm 0.689$** | $0.689\,/\,0.001$ | $+0.429 \pm 0.691$ |
| $\partial\ln(^7\mathrm{Li/H})/\partial\ln m_s$ (AV14, new $+\delta E_r$ row) | *(not previously shown)* | **$+15.63 \pm 32.89$** | $31.81\,/\,8.34$ | $+7.29 \pm 12.71$ |

---

## Minor Bibliographic & Citation Verification Fixes
- Verified all citations in `## Sources` directly against arXiv metadata/TeX sources, adding full arXiv URLs and DOIs, adding the newly used 3-body pionless-EFT references (`nucl-th/9906032`, `nucl-th/0303038`, `nucl-th/0409040`, `arXiv:0704.3726`), correcting the title of `arXiv:1712.03221` (*Nuclear modification of scalar, axial and tensor charges from lattice QCD*), and correcting the second author/title/journal of `arXiv:2211.03325` (V. V. Flambaum and P. Munro-Laylim, *Space-time variation of the $s$ and $c$ quark masses*, Phys. Rev. D 107 (2023) 015004).
