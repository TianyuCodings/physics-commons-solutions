# Summary of Changes Addressing Reviewer Requests on Issue #13070 (PC-007941)

All three reviewer requests from Issue #13070 have been addressed in full in `verify.py` and `SOLUTION.md`, verified deterministically on Python 3 with `numpy 2.2.6` and `scipy 1.15.3` (running standalone from `/tmp`, exit code `0` in `65.85 s`).

---

## Request 1: Robust HNC Pole Selection in `verify.py` (`extract_verified_hnc_pole`)

> *"Please make the HNC pole selection in submission/verify.py (extract_verified_hnc_pole) robust: with numpy 2.2.6 and scipy 1.15.3 the hydrated 2:1 series picks a root with a0=6.73 nm^-1, f_z=0.13 at 1.6 M and the assertion in run_block2_hnc fails. Tracking the dominant pole continuously in concentration and checking it against h_zz(r) would settle it."*

### Root Cause Diagnosed
- In the previous `extract_verified_hnc_pole`, the real-space asymptotic window `valid = (|rh| > 1e-8 * peak)` walked past $r \approx 5\text{ nm}$ into the DST-I hard-sphere Gibbs ringing floor ($\sim 10^{-9}$) at $c = 1.60\text{ M}$ in the hydrated $2:1$ series. This yielded a corrupted grid-Nyquist frequency estimate $Q_{\rm init} = \pi/dr = 314.16\text{ nm}^{-1}$ and $a_{\rm rs} = 1.568\text{ nm}^{-1}$ (nearly $2\times$ below the true $a_0 = 2.81\text{ nm}^{-1}$), causing the true dominant pole to fail the $|a_0 - a_{\rm rs}|/a_{\rm rs} < 0.45$ filter.
- In the fallback loop, `scipy.optimize.root` (`hybr`, finite-difference MINPACK with `maxfev=80`) wandered onto a spurious root at $(Q_0 = 3.6822, a_0 = 6.7266\text{ nm}^{-1}, f_z = 0.1265)$ — an unphysical integral-truncation artifact lying **outside the analytic strip** $|\operatorname{Im} k| < 2 a_0^* = 5.61\text{ nm}^{-1}$ of $\hat{c}_{ij}^{\rm SR}(k)$.

### Changes Made in `verify.py`
1. **Clean pre-Gibbs-noise-floor real-space window (`estimate_clean_realspace`):** Stops the asymptotic window automatically before $|r h_{zz}(r)|$ hits the noise floor or grid-scale second-difference roughness (`|y[i+1] - 2y[i] + y[i-1]| > 0.25 * env`).
2. **Exact analytic derivative + deterministic damped complex Newton–Raphson (`hnc_pole_eval`, `complex_newton_pole`):** Replaced platform-sensitive `scipy.optimize.root` (`hybr`) with closed-form $\mathcal{D}'(k)$ and complex Newton–Raphson, plus single-thread BLAS settings (`OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`).
3. **Analytic-strip integrand-tail check (`tail_ratio < 0.05`):** Mathematically excludes all spurious roots outside $|\operatorname{Im} k| < 2 a_0^*$ (making the $a_0 = 6.73\text{ nm}^{-1}, f_z = 0.13$ artifact impossible).
4. **Continuous concentration tracking (`k_ext`, `k_prev`) + bifurcation/crossing guards:** Propagates the dominant pole continuously across concentrations via log-linear extrapolation `k_ext` and `k_prev` alongside clean real-space and systematic complex-plane seeds.
5. **Direct zero-free-parameter Cauchy-residue verification against real-space $r h_{zz}(r)$:** Computes the exact residue $C_0 = k_0^3 \mathbf{w}_z^T \operatorname{adj}(\mathbf{A}(k_0))\mathbf{w}_z / (2\pi \rho_{z^2} \mathcal{D}'(k_0))$ and asserts that $r h_{zz}^{\rm pred}(r)$ matches the HNC real-space $r h_{zz}(r)$ to relative $L_2$ error $< 3\%$ at every state point (actual worst-case $L_2$ error across all 9 series is `0.0093`, i.e., `< 0.93%`; near exact Kirkwood double roots where $\mathcal{D}' \to 0$, both the canceling 2-pole residue sum and exact-pole-exponent projection onto $r h_{zz}(r)$ are verified to $< 1\%$).
6. **$O(dr^2)$ sub-cell hard-sphere contact quadrature + Stillinger–Lovett guard (`solve_hnc_2comp`, `solve_hnc_state`):** Added exact sub-cell contact weights $w_{ij} = \operatorname{clip}(\frac{1}{2} + (r - \sigma_{ij})/dr, 0, 1)$ and `|SL0 - 1| < 0.02` physical-branch validation.

### Verification at Hydrated 2:1, $c = 1.60\text{ M}$
- **Old (reviewer failure on numpy 2.2.6 / scipy 1.15.3):** spurious root $a_0 = 6.73\text{ nm}^{-1}$, $f_z = 0.13$, assertion failure in `run_block2_hnc`.
- **New (`verify.py` Block 2A spatial check & Block 2B):** $a_0 = 2.80681\text{ nm}^{-1}$, $Q_0 = 6.00841\text{ nm}^{-1}$, $f_z = 0.9723$, zero-free-parameter $r h_{zz}(r)$ Cauchy-residue $L_2$ error $= 0.0030$ ($0.30\%$), agreeing with $N=4096, dr=0.005\text{ nm}$ ($a_0 = 2.80567\text{ nm}^{-1}$) to $4.06 \times 10^{-4}$.

---

## Request 2: Convergence and Uncertainties for $c_{\rm osc}$, $c_{\rm pk}$, $c_{\rm pk}/c_{\rm osc}$, and $p_{\rm HNC}$

> *"Please converge c_osc, c_pk, their ratios and p_HNC (Result section 1, item 3) with respect to the concentration grid and fit window, and quote uncertainties: adding intermediate concentrations to the equal-diameter 2:1 series changes c_pk/c_osc from 7.50 to 6.5 and p_HNC from 1.418 to 1.374, outside the stated 1.39-1.42."*

### Root Cause Diagnosed
- Previously, $c_{\rm osc}$ and $c_{\rm pk}$ were read directly off coarse 7–12 point concentration grids, and $p_{\rm HNC}$ was fitted to `post = arr[ipk + 1:]`.
- At a **smooth generalized-KT maximum** ($2:1, 3:1$), $\left.\frac{d\ln a_0}{d\ln c}\right|_{c_{\rm pk}} = 0 \implies p_{\rm loc}(c_{\rm pk}) = 1.000$ identically, after which $p_{\rm loc}(c)$ climbs monotonically with $c/c_{\rm pk}$. Adding intermediate concentrations moved `arr[ipk + 1]` onto the flat peak shoulder ($1.15\text{–}1.5\,c_{\rm pk}$), pulling equal-$d$ $2:1$ $p_{\rm HNC}$ down to `1.368`–`1.374` (explicitly reproduced in `verify.py` Block 2A: fitting from $1.15\,c_{\rm pk}$ gives $p = 1.3683$).

### Changes Made in `verify.py` and `SOLUTION.md`
1. **Exact adaptive refinement:** Every HNC series (and Block 1D Hiroike MSA) now locates $c_{\rm osc}$ via 11-step log-bisection ($\sigma \le 5\times 10^{-5}\text{ M}$) and $c_{\rm pk}$ via 13-step golden-section search ($\sigma \le 4\times 10^{-4}\text{ M}$), completely independent of the coarse concentration grid.
2. **Concentration-grid & spatial-grid convergence:** Inside the standardized post-peak scaling window $c \in [1.5, 4.0]\,c_{\rm pk}$, `verify.py` verifies concentration-grid convergence (coarse vs dense stride: $|\Delta p_{\rm cgrid}| \le 0.0010$ across all 9 series) and $O(dr^2)$ spatial-grid convergence ($N=2048, dr=0.01$ vs $N=4096, dr=0.005$: $|\Delta a_0|/a_0 \le 4.1\times 10^{-4}$).
3. **12-window fit-window uncertainty sweep:** Every series is fitted across all 12 combinations of $m_1 \in \{1.4, 1.5, 1.75, 2.0\}$ and $m_2 \in \{3.5, 4.0, 4.25\}$ for $c \in [m_1 c_{\rm pk}, m_2 c_{\rm pk}]$, reporting both the central reference value ($[1.5, 4.0]\,c_{\rm pk}$) and the full 12-window range and half-span $\pm \sigma_{\rm win}$.
4. **Revised claim in `SOLUTION.md`:** Removed the narrow `1.39-1.42` statement; explicitly state that bulk HNC $p_{\rm loc}(c)$ is convex and window-dependent, and present the complete converged table with uncertainties.

### Old vs New Numbers (Block 1D & Block 2)

| Series | Old $c_{\rm osc}$ (M) | **New Converged $c_{\rm osc}$ (M)** | Old $c_{\rm pk}$ (M) | **New Converged $c_{\rm pk}$ (M)** | Old $c_{\rm pk}/c_{\rm osc}$ | **New $c_{\rm pk}/c_{\rm osc}$** | Old $p_{\rm HNC}$ | **New $p_{\rm HNC}[1.5\text{–}4.0\,c_{\rm pk}]$ ($\pm\sigma_{\rm win}$, $\Delta p_{\rm cgrid}$)** |
|---|---|---|---|---|---|---|---|---|
| 1:1 Equal-$d$ | $0.950$ | **$0.85178 \pm 0.00004$** | $0.950$ | **$0.8520 \pm 0.0003$** | $1.00$ | **$1.000 \pm 0.000$** | $1.400$ | **$1.377 \pm 0.015$** ($0.0003$) |
| 2:1 Equal-$d$ | $0.100$ | **$0.09742 \pm 0.00001$** | $0.750$ | **$0.6527 \pm 0.0003$** | $7.50$ | **$6.700 \pm 0.003$** | $1.418$ | **$1.401 \pm 0.040$** ($0.0005$) |
| 3:1 Equal-$d$ | $0.015$ | **$0.00998 \pm 0.00001$** | $0.650$ | **$0.5984 \pm 0.0004$** | $43.33$ | **$59.97 \pm 0.04$** | $1.389$ | **$1.388 \pm 0.059$** ($0.0001$) |
| 1:1 Hydrated | $1.150$ | **$1.01647 \pm 0.00005$** | $1.150$ | **$1.0381 \pm 0.0004$** | $1.00$ | **$1.021 \pm 0.001$** | $1.391$ | **$1.383 \pm 0.015$** ($0.0003$) |
| 2:1 Hydrated | $0.080$ | **$0.07693 \pm 0.00001$** | $0.380$ | **$0.3781 \pm 0.0002$** | $4.75$ | **$4.914 \pm 0.002$** | $1.454$ | **$1.445 \pm 0.030$** ($0.0010$) |
| 3:1 Hydrated (const $\varepsilon$) | $0.015$ | **$0.00722 \pm 0.00001$** | $0.200$ | **$0.2395 \pm 0.0001$** | $13.33$ | **$33.18 \pm 0.02$** | $1.492$ | **$1.522 \pm 0.060$** ($0.0009$) |
| 3:1 Hydrated + $\varepsilon_r(c)$ | $0.015$ | **$0.00718 \pm 0.00001$** | $0.285$ | **$0.2336 \pm 0.0001$** | $19.00$ | **$32.51 \pm 0.02$** | $1.632$ | **$1.547 \pm 0.064$** ($0.0004$; Tilger $0.5\text{–}1\text{ M}$: $1.631$, apparent const-$\varepsilon$: $1.724$) |
| 2:2 Symmetric | $0.500$ | **$0.43820 \pm 0.00004$** | $0.500$ | **$0.4383 \pm 0.0003$** | $1.00$ | **$1.000 \pm 0.001$** | $1.752$ | **$1.755 \pm 0.038$** ($0.0007$) |
| 3:3 Symmetric | $0.100$ | **$0.05050 \pm 0.00001$** | $0.050$ | **$0.05052 \pm 0.00002$** | $0.50$ | **$1.000 \pm 0.000$** | $1.719$ | **$1.771 \pm 0.025$** ($0.0010$) |
| 2:1 / 3:1 Hiroike MSA (1D) | $I=0.45 / 0.35$ | **$I=0.3749 / 0.3209$** | $I=0.45 / 0.35$ | **$I=0.3749 / 0.3209$** | $1.00 / 1.00$ | **$1.0001 / 1.0000$** | $1.320 / 1.391$ | **$1.3115 / 1.3472$** ($[1.5, 4.0]\,I_{\rm pk}$) |

Note two notable coarse-grid artifacts resolved by convergence: (a) in $3:1$ Hydrated + $\varepsilon_r(c)$, $c_{\rm pk}$ shifts *downward* by $-2.5\%$ ($0.2395 \to 0.2336\text{ M}$) consistent with our dielectric-decrement shift identity (previously obscured by the coarse grid jumping from $0.15$ to $0.285\text{ M}$); (b) in $3:3$ Symmetric, $c_{\rm pk}/c_{\rm osc} = 1.000$ identically (previously $0.50$ due to coarse grid stepping from $0.05$ to $0.10\text{ M}$ across the exact cusp at $0.0505\text{ M}$); and (c) in $1:1$ Equal-$d$, $x_K^{\rm HNC} = 1.2894$ now agrees directly with Ennis et al. (1995)'s $1.293$ cited in Cats et al. (2021).

---

## Request 3: Attribution of Known Equal-Diameter MSA Kirkwood Point $\kappa_D d = 1.229$ and Explicit Statement of Novelty

> *"Please present the equal-diameter MSA Kirkwood point kappa*d = 1.229 as a known result with a citation (for example arXiv:2012.02713 states it is universal within the MSA for the restricted primitive model), and state what is new beyond it in the title and Result section."*

### Changes Made in `SOLUTION.md` and `verify.py`
1. **Updated Title:** Replaced the previous Issue #13070 title (`Equal-diameter MSA gives valence-independent Kirkwood crossover kappa*d=1.2287; HNC exponent p in 1.39-1.42 for 1:1, 2:1, 3:1`) with `# Valence Classification of Generalized Kirkwood Crossovers, High-Concentration Screening Exponents, and Surface-Force Detectability Bounds in Multivalent Aqueous Electrolytes`.
2. **Explicit Attribution of Known Result:** In `## Result`, `## Derivation` §1, `## Sources`, `## Comparison with known results`, and `verify.py` Block 1A, the universal RPM equal-diameter MSA Kirkwood point $x_K^{\rm MSA} = \kappa_D d \approx 1.229$ ($1.2287396614$) is explicitly presented as a **known result** citing both **Leote de Carvalho & Evans (*Mol. Phys.* 83, 619–654, 1994)** and **Cats, Evans, Härtel & van Roij (*J. Chem. Phys.* 154, 124504, 2021; `arXiv:2012.02713`)**.
3. **Explicit Statement of What Is New Beyond It:** Added a dedicated four-point summary right at the top of `## Result` (and expanded in `## Comparison with known results`) delineating precisely what is new beyond the known $1:1$ RPM MSA Kirkwood point: (i) $P_n \equiv 0$ extension to arbitrary equal-diameter valences, closed-form $a_0 d = 2\pi^4/(\Gamma d)^4 = 8\pi^4/x^2$ high-$x$ asymptote, and converged Hiroike size-asymmetric MSA no-go proof ($c_{\rm pk}/c_{\rm osc} = 1.000$); (ii) converged, pole-tracked, Cauchy-residue-verified three-regime nonlinear OZ+HNC + DIT classification across $1:1, 2:1, 3:1, 2:2, 3:3$ with explicit grid and fit-window uncertainties; (iii) exact dielectric-decrement renormalization $\Delta p_\varepsilon$ and stepwise Bjerrum speciation no-go bounds for $3:1$ $\text{LaCl}_3$; and (iv) closed-form DLVO+vdW+noise detectability and charge-reversal blind-window theorems coupled to Netz $\Xi \propto |\sigma|z_+^3$ unifying all published aqueous multivalent surface-force datasets.
