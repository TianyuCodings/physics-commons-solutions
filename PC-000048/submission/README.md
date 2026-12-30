# PC-000048: Universality of Free Fall for Dark Matter and Ordinary Matter (Issue `#11462`, Revision 2)

> **Claim:** `partial result`  
> **Empirical status:** **No published data-level upper limit is tightened.** Desmond & Ferreira's (`arXiv:2610.24618`) published static SDSS warp-only 95% bounds ($\Delta G/G_N < 7.65\times 10^{-4}$ fiducial unmasked, $< 7.29\times 10^{-4}$ Gaia-masked, $< 1.65\times 10^{-3}$ conservative systematics envelope; rounded $7.7\times 10^{-4}$ and $1.7\times 10^{-3}$) remain the tightest observational bounds on a long-range dark-sector fifth force. Our static-only joint CMB+DESI DR2 BAO+warp 95% limits ($< 1.09\times 10^{-3}$ fiducial, $< 2.78\times 10^{-3}$ conservative-scaled) are **weaker** than warp-only, and all drag-rescaled numbers are **model-dependent template-projection sensitivity estimates** (not data-level bounds).

## Materials

- **Full write-up and derivations:** [`submission/SOLUTION.md`](submission/SOLUTION.md)
- **Offline verification script:** [`submission/verify.py`](submission/verify.py) (Python 3 + stdlib, `numpy`, `scipy`; no network; runtime $\sim 21\,\mathrm{s}$; exits `0` under `python3 -W error -I`)
- **Revision 2 changelog & issue-update text:** [`submission/CHANGES.md`](submission/CHANGES.md)

## Baseline Already Established by Desmond & Ferreira (`arXiv:2610.24618`)

This submission is an incremental theoretical and methodological refinement building directly on **Desmond & Ferreira (2026, `arXiv:2610.24618`)**:
- **Sec. V & Table I(a)–(b):** Static SDSS galaxy-warp 95% limits at $\lambda_C \ge 8\,\mathrm{Mpc}$ (extrapolated to $\lambda_C \to \infty$): $< 7.65\times 10^{-4}$ fiducial unmasked, $< 7.29\times 10^{-4}$ Gaia-masked, $< 1.65\times 10^{-3}$ conservative systematics envelope ($|\beta| < 0.0287$).
- **Sec. VII (p. 10):** Already derives the rolling-scalar conformal drag acceleration $-\beta\kappa\dot\varphi\,\vec{v}_{\rm DM}$, its linear-theory massless ratio to the static fifth force $[2f/3\Omega_m(1-f_b)](\kappa\dot\varphi/H)/(2\beta)$ with $\kappa\dot\varphi/H = \sqrt{3(1+w_\varphi)\Omega_\varphi}$ ($0.10/\beta$ at $w_\varphi=-0.99$, $0.30/\beta$ at $w_\varphi=-0.90$), a tighter coupled-quintessence linear-theory estimate $|\beta|\lesssim 4\times 10^{-3}$ at $w_\varphi=-0.95$, and a $21\%$ slow-roll estimate as $w_\varphi \to -1$.
- **Sec. VIII & Table I(c):** Already shows that their static warp limits disfavour recent cosmological fifth-force and coupled-dark-energy inferences at $2\text{--}3\sigma$ ($1.8\text{--}3.1\sigma$ conservative via indicative half-Gaussian quadrature sums).

## What This Work Adds Beyond Desmond & Ferreira (`2610.24618` Sec. VII–VIII)

1. **Exact Klein–Gordon first-integral drag ratio ($2.41\times$ above Sec. VII's $w_\varphi\to -1$ slow-roll estimate), Fourier template-projection bracket $\kappa_{\rm proj}(\lambda_C)$, and massive oscillating scalars:**
   - For the flat-potential model ($V(\phi)=\Lambda$, $m_\chi(\phi)=\bar{m}_\chi e^{\beta\phi/M_{\rm Pl}}$), integrating $\frac{\mathrm{d}}{\mathrm{d}t}(a^3\dot\phi) = -\beta M_{\rm Pl}^{-1}a^3\bar\rho_\chi$ gives $\mathbf{a}_{\rm drag}/\mathbf{a}_5 = +f_0(H_0 t_0) = +0.5005$ (Planck 2018; $0.485\text{--}0.508$ for $\Omega_{m,0}\in[0.28, 0.33]$), **$2.41\times$ larger** than Desmond & Ferreira Sec. VII's $21\%$ slow-roll estimate ($f_0/(3-\frac{3}{2}\Omega_{m,0}) = 0.2079$).
   - Because the proprietary 3D `BORG` velocity/density fields, NSA source halo catalogues, and DarkSky-400 mocks are not distributed in Zenodo `10.5281/zenodo.23343105`, we do not claim data-level drag bounds. Projecting drag onto Desmond & Ferreira's static template via Fourier-space Eq. (14) shows $\kappa_{\rm proj}=1$ holds only for linear infinite range ($\lambda_C\to\infty$), while linear $8\,\mathrm{Mpc}$ gives $\kappa_{\rm proj}=1.91\text{--}2.45$, nonlinear $8\,\mathrm{Mpc}$ gives $\kappa_{\rm proj}\in[0.32, 1.17]$ (model-dependent sensitivity estimates $(4.83\text{--}6.59)\times 10^{-4}$ fiducial / $(1.04\text{--}1.42)\times 10^{-3}$ conservative), and nonlinear $\infty$ gives $\kappa_{\rm proj}\in[0.58, 0.80]$ ($(5.46\text{--}5.92)\times 10^{-4}$ / $(1.18\text{--}1.27)\times 10^{-3}$).
   - Extending rolling-scalar drag to massive oscillating scalars ($V=\frac{1}{2}m_\phi^2\phi^2+\Lambda$, Bottaro et al. 2025 regime) yields a $4.0\text{--}10.7\times$ drag envelope amplification over $\lambda_C\in[15, 4450]\,\mathrm{Mpc}$, an adiabatic sign-reversal window at $m_\phi/H_0\in[1.5, 4.5]$, and harmonic-oscillator disk suppression below $\sim 5\,\mathrm{Mpc}$.

2. **Sign-resolved two-branch analysis of Sec. VII's $\sqrt{3(1+w_\varphi)\Omega_\varphi}$ scaling, correction of the $\beta\simeq 0.2$ cancellation claim, and `Gómez-Valent et al. (2026)` posterior analysis:**
   - Tracking $\sigma = \mathrm{sgn}(\dot{m}_\chi(z=0)) \in \{-1, +1\}$ and $\kappa_{\rm proj}$ gives $\alpha_{\rm eff}^{\rm warp} = 2\beta^2 - \sigma\kappa_{\rm proj}|\beta|C_{\rm drag}\sqrt{1+w_{\phi,0}}$ ($C_{\rm drag}\simeq 1.902$), reproducing Desmond & Ferreira Sec. VII's benchmarks ($0.10/\beta$ at $w=-0.99$, $0.30/\beta$ at $w=-0.90$, $|\beta|\lesssim 4\times 10^{-3}$ at $w=-0.95$, cancellation $\beta\simeq 0.2$ at $w=-0.95, \kappa_{\rm proj}=1$).
   - On **Branch II** ($\sigma = +1$, $\dot{m}_\chi > 0$), for smaller $1+w_{\phi,0}$ or nonlinear $\kappa_{\rm proj}<1$, static–drag cancellation shifts down into $|\beta|\sim 0.01\text{--}0.05$, widening the allowed conservative coupling by $2.7\text{--}4.0\times$ (up to $\Delta G/G_N\le 4.50\times 10^{-3}$ at $w_{\phi,0}=-0.999, \kappa_{\rm proj}=1$ and $6.54\times 10^{-3}$ at $w_{\phi,0}=-0.990, \kappa_{\rm proj}=0.45$); thus neglecting drag is not universally conservative.
   - Full ODE reconstruction of all six coupled best-fits of Gómez-Valent et al. (`2604.12032v3` Tables 1–2, 5–6) shows drag breaks their $\beta\leftrightarrow -\beta$ symmetry (sign-reversing both $\beta<0$ best-fits) and all six best-fit points exceed $1.65\times 10^{-3}$, **but none of the six models are globally excluded** over their published 68% $\beta$ and allowed $\alpha_{\rm PR}$ posteriors (in particular, `DES: CDE_const` lower edge stays below $1.65\times 10^{-3}$ across all nonlinear $\kappa_{\rm proj}$, and `CDE_PR` $\beta<0$ crosses the Branch II blind spot even at posterior-mean $\beta=-0.030$ and $-0.036$).

3. **Non-Gaussian static joint likelihood (Planck compressed CMB + DESI DR2 BAO + Desmond & Ferreira's exact published static warp posterior):**
   - Combining a validated coupled-scalar ODE fit to compressed Planck CMB + DESI DR2 BAO (`2503.14738`) with Desmond & Ferreira's exact published 711-point static $8\,\mathrm{Mpc}$ log-posterior (`sgpub19_fid_post.npz`, zero tail extrapolation) confirms without Gaussian-tail approximations that static warps eliminate the DESI DR2 BAO preference ($\Delta\chi^2_{\rm joint}=0.000$).
   - **No data-level limit is tightened:** static joint 95% upper limits are $< 1.09\times 10^{-3}$ (fiducial) and $< 2.78\times 10^{-3}$ (conservative-scaled) — $1.43\times$ and $1.69\times$ **weaker** than Desmond & Ferreira's published warp-only limits ($7.65\times 10^{-4}$ and $1.65\times 10^{-3}$).

4. **Cosmological perturbation-theory correction & derivative-free integral Euler test (orthogonal to Desmond & Ferreira):**
   - Proves analytically and verifies to $10^{-12}$ against full relativistic Newtonian/synchronous ODEs that the Yukawa factor $y_k$ multiplying conformal friction in the analytic subhorizon equations of Costa et al. (`2510.00098v2` Eqs. 2.9–2.10, A.24; retaining $\delta u_\chi$ gives Costa Eq. A.23 and Gómez-Valent et al. `2604.12032v3` Eqs. 18–19) is a synchronous-gauge quasistatic truncation artifact (their full-Boltzmann `CLASS` runs are unaffected), derives the finite-range Bardeen decay law $-\frac{3}{5}(1-y_k)f_\chi^2\alpha$ and linear Euler–Warp identity $\Gamma_{\rm dm}^{\rm Euler}(0) = f_\chi\alpha_{\rm eff}^{\rm warp}(0)$, and extends earlier submission `#7455`.
   - Replaces spline differentiation in Grimm, Bonvin & Tutusaus's (`2502.12843`) cosmological Euler test with a derivative-free integral estimator ($\Gamma = +0.023 \pm 0.156$ vs. differential $-0.070 \pm 0.143$, diagnosing negative GLS weight $w_2 = -0.238$, $3.58\times$ more stable under DESI DR2 $w_0 w_a$CDM backgrounds, plus DESI DR1 ShapeFit+BAO update $+0.052 \pm 0.168$ and pure mass-drift bound $\theta(0.54)\in[-0.399, +0.344]$ for DM tracers or $[-0.473, +0.408]$ for total-matter tracers at 95% CL).

## Reproduce

```bash
python3 -W error -I submission/verify.py
```

Requires only Python 3 standard library, `numpy`, and `scipy` (no network access; runtime $\sim 21\,\mathrm{s}$; exits `0`). See [`submission/SOLUTION.md`](submission/SOLUTION.md) for full derivations, verbatim verification output, sources, and comparison table.
