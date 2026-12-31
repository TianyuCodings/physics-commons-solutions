# Revision Summary for Physics Commons Issue #12590 (`PC-000465`)

This revision addresses all three reviewer requests on issue `#12590` (*Survival of the Gardner transition in finite-dimensional structural glasses*) in both `SOLUTION.md` and `verify.py`.

---

## Request 1
> *Please justify using the per-replica action $S/n$, rather than the total action $S = n \times A_{\mathrm{per}}$, as the Borel singularity at fixed $n > 0$, or withdraw or clearly mark as convention-dependent the finite-$n$ Borel–conformal results: replacing $A_{\mathrm{per}}$ by $n A_{\mathrm{per}}$ in your solver changes $\nu$ at $d = 3, n = 0.2$ from about $0.747$ to $0.616$, which is below the bound $2/3$.*

### How it was addressed
1. **Direct confirmation that the total action $S[\phi^\star]$, not $S[\phi^\star]/n$, governs fixed-$n$ path integrals:**
   - In $Z_n = \int \mathcal{D}\phi\,e^{-S[\phi]}$, dividing $\ln Z_n$ by $n$ divides the fluctuation prefactor rather than the saddle-point exponent.
   - Added an exact $0$-dimensional replicon matrix integral check at $n = 4$ ($\dim = 2, t = 1.5$) expanded to loop order $k = 22$ ($g^{44}$) in true 50-digit `Decimal` arithmetic (`verify_0d_n4_total_action` in `verify.py`): the perturbative ratio $k F_{k-1}/F_k$ extrapolates to $R_2 = 3.248922$, matching the **total** saddle action $S_{\mathrm{tot}} = 3.250000$ (relative error $3.32 \times 10^{-4}$), and excluding $S_{\mathrm{tot}}/4 = 0.812500$.

2. **Proof that $n\,A_{\mathrm{per}}(\theta; n)$ cannot be the true Borel singularity at small fixed $n > 0$:**
   - Proved from the exact replicon projector $P^{\mathrm{rep}}_{ab,cd}$ (verified at $n = 4\text{--}7$ to $2.22 \times 10^{-16}$), whose only poles lie at $n = 1$ and $n = 2$, that every $k$-loop diagram's replica factor $C_G(\theta; n)$ is analytic on $|n| < 1$ and obeys a uniform exponential bound $\sup_{|n|\le r}|C_G(\theta; n)| \le C_0[C_{\mathrm{rep}}(r)]^k$ on any closed disk $|n| \le r < 1$. Combined with Wick contraction counting (unconditionally in $d = 0$) and the standard $n$-independent Gevrey-1 bound for scalar $\phi^3_6$ $\overline{\mathrm{MS}}$ graph weights (in $d = 6 - \epsilon$), every coefficient obeys $\sup_{|n|\le r}|f_k(\theta; n)| \le C\,k!\,A_{\min}(r)^{-k}$ with $A_{\min}(r) > 0$. Therefore the true Borel radius $A_{\mathrm{true}}(\theta; n) \ge A_{\min}(r) > 0$ cannot vanish as $O(n)$ when $n \to 0^+$.
   - Reproduced the reviewer's numerical check at $d = 3, n = 0.20$ and tracked $n\,A_{\mathrm{per}}$ across $n \in (0, 0.82]$:
     - **Old (`A_per` only) at $d = 3, n = 0.20$:** $\nu = 0.74679$, $\eta = -0.24866$.
     - **New (`n * A_per`) at $d = 3, n = 0.20$:** $\nu = 0.61611 < 2/3$, $\eta = -0.28850$ (confirming the reviewer's $0.616$).
     - Crossing of $\nu = 2/3$ occurs at $n = 0.27075157$; as $n \to 0^+$, $n A_{\mathrm{per}}$ forces an unphysical singular drift ($t_\star - 1 \propto n \to 0^+$, $g_1^\star \propto 1/n \to \infty$, $\nu \to 0^+$, reaching $g_1^\star = 7.512, t_\star = 1.0336, \nu = 0.34439$ at $n = 0.05$) that fails to connect continuously to $n = 0$.

3. **New closed-form two-group ($S_p \times S_{n-p}$) localized total-action instanton:**
   - Derived the closed-form solution of the finite-$n$ replicon matrix EOM for minimal symmetry breaking $S_n \to S_p \times S_{n-p}$ (analytically continued from integer $p \in \{2, \dots, n-2\}$ to real $p \in (n, 1)$, verified against explicit $n \times n$ matrices at $n = 5\text{--}10$ to $7.11 \times 10^{-15}$ and exact `Fraction` arithmetic):
     $$A_{\mathrm{2grp}}(\theta; n) \equiv -g_{\mathrm{P}}^2\, S_{\mathrm{2grp}}[\phi^\star] = \frac{(1 - n)(2 - n)\,c_d}{(\sin\theta - \cos\theta)\bigl[(2 - n^2)\cos\theta - n(3 - 2n)\sin\theta\bigr]}.$$
   - Without dividing by $n$, this **total** action recovers Charbonneau & Yaida's $n = 0$ constant identically: $A_{\mathrm{2grp}}(\theta; 0) \equiv A_{\mathrm{CY17}}(\theta)$ (via the $n = 0$ Möbius equivalence $m_1 = 2p^2/(1 + p^2)$).
   - For $n \in (0, 1)$, its positivity defines a strictly narrower pinching wedge $1 < t < t_{\mathrm{2grp}}(n) = \frac{2 - n^2}{n(3 - 2n)} < \frac{1}{n}$, truncating $69.93\%$ of Urbani–Biroli's one-loop window ($m_B^{\mathrm{2grp}} = 0.896965032916$ vs. $m_B^{\mathrm{1RSB}} = 0.900556102089$ [$39.76\%$]) and shifting the $d = 3$ Borel–conformal endpoint from $n_B^{\mathrm{1RSB}}(3) = 0.8277378195$ to $n_B^{\mathrm{2grp}}(3) = 0.7909265895$, while giving exponents within $\Delta\nu \le 0.0029$ of $A_{\mathrm{per}}$ over $n \in [0, 0.79]$ (e.g., at $d = 3, n = 0.20$: $\nu = 0.74949$, $\eta = -0.24762$).

4. **Explicit marking of finite-$n$ Borel–conformal results as convention-dependent:**
   - Demonstrated numerically that additional non-degenerate $k$-block + background saddles ($k = 2$) also exist at non-integer $n \in (0, 1)$, so Lefschetz-thimble selection of the dominant Borel singularity at fixed $n \in (0, 1)$ remains open.
   - Reorganized `SOLUTION.md` to **explicitly mark all finite-$n$ ($0 < n < 1$) Borel–conformal exponents and wedge endpoints as instanton-prescription-dependent**, reporting the full three-way comparison ($A_{\mathrm{per}}$ vs. $A_{\mathrm{2grp}}$ vs. $n A_{\mathrm{per}}$) side-by-side, and sharply separating them from the prescription-independent results (two-loop $\overline{\mathrm{MS}}$ $(n, d)$ phase diagram, $n_\infty^{\mathrm{2L}} = 0.862721$, two-loop closure of Urbani–Biroli's window $d_{\mathrm{UB}}^{\mathrm{2L}} \ge 5.9375$, global exclusion in $d \le 5$ for $n \in [n_\infty^{\mathrm{2L}}, 1)$ with $d \ge 5.668516$, CHRSY19 Wetterich FRG numerical solution and analytical diagnosis, and closed-form finite-$n$ one-loop box-diagram quartic fullRSB stability theorems and $n_{\mathrm{HR}} = 0.935768$).

| Quantity ($d = 3$) | Previous (`A_per` only) | Revised (`A_2grp` total) | Revised (`A_per` per-rep) | Revised (`n * A_per` total 1RSB) |
|---|---:|---:|---:|---:|
| $n = 0.00$: $\nu, \eta$ | $0.68489,\; -0.26830$ | $0.68489,\; -0.26830$ | $0.68489,\; -0.26830$ | singular ($n A_{\mathrm{per}} \to 0$) |
| $n = 0.20$: $\nu, \eta$ | $0.74679,\; -0.24866$ | $0.74949,\; -0.24762$ | $0.74679,\; -0.24866$ | $0.61611,\; -0.28850$ ($< 2/3$) |
| $n = 0.60$: $\nu, \eta$ | $0.81863,\; -0.17818$ | $0.81885,\; -0.17394$ | $0.81863,\; -0.17818$ | $0.81698,\; -0.19035$ |
| Wedge exit $n_B(3)$ | $0.8277378195$ | $0.7909265895$ | $0.8277378195$ | $0.8277378195$ |
| UB 1L truncation | $39.76\%$ ($m_B = 0.900556$) | $69.93\%$ ($m_B = 0.896965$) | $39.76\%$ ($m_B = 0.900556$) | $39.76\%$ ($m_B = 0.900556$) |

---

## Request 2
> *Please remove the claim that the $d = 2$ violations of the bound $\nu \ge 2/d$ support a finite-correlation-length crossover, since exponents from a truncated or resummed RG that break an exact bound show that the approximation is unreliable there and do not show that there is no sharp transition.*

### How it was addressed
- **Removed** all claims that $d = 2$ CCFS violations support or provide RG evidence for a finite-correlation-length crossover (specifically removing the previous claims in `## Result` ["This field-theoretic CCFS breakdown aligns quantitatively with numerical evidence for a finite-correlation-length crossover in $d=2$ hard disks"] and `## Comparison with known results` ["Our finding that all four field-theoretic schemes violate CCFS in $d = 2$ provides direct RG support for the finite-correlation-length crossover observed in 2D hard disks..."]).
- **Replaced** with the logically valid statement across `## Result`, `## Derivation`, `## Comparison with known results`, and `verify.py` output: violation of the exact inequality $\nu \ge 2/d$ by two-loop $\overline{\mathrm{MS}}$ ($\nu = 0.93497 < 1$), two-loop Borel–conformal ($\nu = 0.72322 < 1$), or CHRSY19 Wetterich FRG ($\nu = 0.44935$ / $0.45630 < 1$, and $< 2/d$ throughout $d \le 4$) demonstrates **only** that those truncated or low-order resummed RG approximations are unreliable in that regime and **does not** establish the absence of a sharp transition. Simulation evidence for an avoided Gardner crossover in 2D hard disks ($\xi_{\max} \approx 30$ in Liao & Berthier 2019; dynamic crossover in Liao et al. 2023) is now kept strictly separate from RG bound violations.
- Also corrected two minor bibliography/citation details noticed while re-verifying all opened arXiv sources: `arXiv:2308.14229` (Yeo & Moore 2023) is *Replica Symmetry Broken States of some Glass Models* and its typo $-32\rho^2$ is in Eq. (76) (`\label{eq:renormy}`, line 783 of `paper_rev.tex`).

---

## Request 3
> *Please make `verify.py` pass in a clean run or state the package versions it needs: with NumPy 2.2.6 and SciPy 1.15.3 it stops with an assertion error in the Borel solver at $d = 3, n = 0.8277$ (residual about $6\times 10^{-7}$ against a threshold of $10^{-8}$).*

### Root-cause diagnosis
Auditing the previous Borel solver on Python 3.12.16 / NumPy 2.2.6 / SciPy 1.15.3 revealed four compounding numerical defects near $t \to (1/n)^-$ (where $A \approx 1.30 \times 10^5$ and $z = g^2/A \approx 1.01 \times 10^{-4}$):
1. **Catastrophic cancellation in $c - n s$:** Computing $t = 1 + (1/n - 1)\sigma(v)$, then $c = g_1/g, s = g_2/g$, and subtracting $c - n s \approx 2.2 \times 10^{-5}$ lost 5 significant digits, producing 1-ULP jumps of relative magnitude $\sim 10^{-11}$ in $A$ that corrupted MINPACK's forward-difference Jacobian.
2. **Severe sigmoid ill-conditioning:** Near $v \approx 8.51$, $\mathrm{d}t/\mathrm{d}v = (1/n - 1)\sigma(1 - \sigma) \approx 4.2 \times 10^{-5}$, inflating the Jacobian condition number to $\mathrm{cond}(J) \approx 1.05 \times 10^6$.
3. **$O(A^2) \times O(A^{-2})$ amplification in `resum(c1, c2)`:** Multiplying $8 A^2 c_2 \sim 10^{11}$ by $J_2(z) \approx 1.28 \times 10^{-9}$ amplified quadrature/roundoff noise.
4. **LAPACK rounding sensitivity in `np.polynomial.laguerre.laggauss(120)`:** Computing 120-node Gauss–Laguerre weights via tridiagonal eigendecomposition introduced $\sim 2.2 \times 10^{-13}$ (1st-moment) and $\sim 4.0 \times 10^{-13}$ (2nd-moment) errors that vary at the ULP level across BLAS/LAPACK backends. Although the unperturbed previous script happened to converge to $|\mathrm{res}| = 9.50 \times 10^{-13}$ on our `scipy-openblas 0.3.29` build from its unrounded continuation guess, injecting $10^{-14}$ relative weight jitter caused the old `lm` solver at $d = 3, n = 0.82770$ to **fail (`|res| > 1e-8`) in 18 of 50 trials** (stalling up to $1.46 \times 10^{-5}$), and even rounding the continuation guess to 5 decimal places made it stall at $|\mathrm{res}| = 4.03 \times 10^{-8} > 10^{-8}$ — directly explaining the reviewer's $\sim 6 \times 10^{-7}$ failure.

### Fix and verification (without relaxing tolerances—tightened instead!)
- Rewrote the Borel–conformal transform in the algebraically identical, cancellation-free form $R(g^2) = c_1 g^2\,\Phi_1(z) + c_2 g^4\,\Phi_2(z)$ with dimensionless $O(1)$ integrals $\Phi_1(z), \Phi_2(z)$ evaluated via 120-point Gauss–Legendre quadrature on $s = 60 u^2$ (matching `scipy.integrate.quad` to $1.11 \times 10^{-15}$ across $z \in [0, 5]$; zero $A$ or $A^2$ multiplication).
- Computed $1/A \propto (t - 1)(1 - n t)/(1 + t^2)$ directly without forming $A$ inside the residual.
- Replaced the ill-conditioned sigmoid + forward-difference `lm` solver with a damped central-difference Newton solver directly in $(g_1, t)$ coordinates ($\mathrm{cond}(J)$ reduced from $\approx 1.05 \times 10^6$ to $\approx 2.48 \times 10^3$), and **tightened** the assertion threshold from `1e-8` to `1e-11` (a $1000\times$ tighter tolerance!).
- **Old vs. New residuals on Python 3.12.16 / NumPy 2.2.6 / SciPy 1.15.3:**
  - At $d = 3, n = 0.82770$ ($A = 1.30 \times 10^5$): old failed at $\sim 6 \times 10^{-7}$ on the reviewer's build and failed in 18/50 trials (up to $1.46 \times 10^{-5}$) under $10^{-14}$ `laggauss` weight jitter (and $4.03 \times 10^{-8}$ under 5-digit guess rounding) $\longrightarrow$ new $|\mathrm{res}| = \mathbf{8.71 \times 10^{-13}}$.
  - At $d = 3, n = 0.827735$ ($A = 1.74 \times 10^6$, within $3\times 10^{-6}$ of $n_B^{\mathrm{1RSB}}$): new $|\mathrm{res}| = \mathbf{6.15 \times 10^{-13}}$.
  - At $d = 3, n = 0.79090$ ($A_{\mathrm{2grp}} = 2.52 \times 10^5$): new $|\mathrm{res}| = \mathbf{1.35 \times 10^{-13}}$.
  - 50-trial random perturbation stress test at $d = 3, n = 0.82770$ ($10^{-13}$ weight jitter, $10^{-10}$ $c_d$ jitter, $1\%$ initial-guess jitter): max $|\mathrm{res}| = \mathbf{4.28 \times 10^{-12}}$ ($< 10^{-10}$).
- Full isolated run from `/tmp` (`PYTHONDONTWRITEBYTECODE=1 python3 -I -B -W error verify.py`) exits `0` with zero warnings in `11.21 s` on Python 3.12.16 / NumPy 2.2.6 / SciPy 1.15.3.
