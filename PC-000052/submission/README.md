# PC-000052: What Sets the Normalized Rate of Fast Magnetic Reconnection? (Revision Round 2)

**Claim:** `partial result` (Issue `#11464`)

This directory contains the Round 2 revised submission for **PC-000052** (*What sets the normalized rate of fast magnetic reconnection?*). It addresses all three Round 2 review requests on Issue `#11464` while preserving all Round 1 corrections (withdrawal of the universal finite-$\Lambda$ continuum upper bound, unified upstream lobe microscale for Huang et al. 2026, and explicit 1-parameter fitted status of fluid Hall-MHD $\alpha_v$).

## Files

- [`submission/SOLUTION.md`](submission/SOLUTION.md) — Complete write-up: two exact theorems, matched asymptotic scaling laws (non-relativistic and arbitrary-$\sigma_0$ relativistic), exact outer-cutoff rescaling law, 2D curved-boundary Cauchy-BIE formulation, unified-microscale Huang et al. (2026) benchmark, direct 2D nonlinear MHD PDE verification, 14 primary sources, and literature comparison.
- [`submission/verify.py`](submission/verify.py) — Standalone verification suite reproducing all 7 checks directly from the governing equations (Python 3 standard library, `numpy`, and `scipy` only; zero network access; exits `0` with zero warnings in `~65 s`).
- [`submission/CHANGES.md`](submission/CHANGES.md) — Point-by-point Round 2 revision log, old vs. revised relativistic numbers, primary-source audit, and ready-to-paste non-truncated replacement blocks for GitHub Issue `#11464`.

## Summary of Main Results (Revision Round 2)

1. **Exact Finite-Angle Oblique Slow-Shock Rankine–Hugoniot Law (Theorem 1):**
   Across a steady 2D oblique slow-mode shock (angle $\chi$, upstream field angle $\alpha_B$, compression ratio $\kappa = \rho_2/\rho_1 \ge 1$, pure $\mathbf{E}\times\mathbf{B}$ inflow, horizontal exhaust):
   $$\sin\!\big(2(\alpha_B-\chi)\big) = \kappa\sin(2\chi), \qquad q \equiv \tan(\alpha_B-\chi), \qquad A_1^2 = \frac{1 - q\tan\chi}{1 - (q/\kappa)\tan\chi}, \qquad E_y = \alpha_v A_1 q B_1 V_{A1},$$
   enforcing $\chi \le \chi_{\max}(\kappa) = \frac{1}{2}\arcsin(1/\kappa)$ ($45.00^\circ$ at $\kappa=1$, $15.00^\circ$ at $\kappa=2$) and small-angle $\kappa(\beta_1,\gamma) = (1+\beta_1)/[(\gamma-1)/\gamma + \beta_1]$ ($\kappa=2.0000$ at Huang et al. 2026's $\beta_\infty=0.2, \gamma=5/3$).
2. **No-Straight-Separatrix Theorem (Theorem 2):**
   In any connected 2D steady current-free upstream domain with inflow-axis symmetry ($B_z(0,z)=0$), no open straight shock segment $\phi = \theta_0 \in (0,\pi/2)$ with constant $\kappa \ge 1$, uniform $\alpha_v > 0$, strictly monotone $B_1 V_{A1}(B_1)$, and uniform $E_y > 0$ exists (proved via Schwarz reflection and holomorphic uniqueness). Hence steady slow shocks must curve concave-downward ($z_s''(x) < 0$), and local 1-point force-balance formulas (Liu et al. 2017) cannot remain scale-independent as $\Lambda \to \infty$.
3. **Envelope-Independent Two-Term Asymptotic Law, Outer-Cutoff Rescaling & Relativistic Extension:**
   - **Non-relativistic barotropic ($p < 4$):** Exact cancellation of $2 - p/2$ yields
     $$\frac{1}{R_{\text{global}}} = \frac{1}{R_m} + \frac{4-p}{\pi\alpha_v}\!\left(1+\frac{1}{\kappa}\right)\ln\Lambda + \frac{2}{\pi\kappa\alpha_v}\ln\!\left(\frac{1}{R_{\text{global}}}\right) + C_0[w_{\text{env}},\text{BC},S_m,\kappa,p,\alpha_v] + o(1),$$
     reducing to Petschek (1964) / Soward & Priest (1977, 1982) $C_1 = 8/\pi$ at $\kappa=1, p=0, \alpha_v=1$, while the curved-boundary coefficient $C_2 = 2/(\pi\kappa\alpha_v)$ vanishes identically in flat-boundary Hilbert models ($C_2^{\text{flat}} = 0$).
   - **Envelope-dependent finite-$\Lambda$ ceilings vs. exact outer-cutoff rescaling:** Finite-$\Lambda$ optimized BIE rates $R_{\text{opt}}(\Lambda; w_{\text{env}})$ depend on $w_{\text{env}}$ (e.g., at $\kappa=1, p=0, \alpha_v=1, S_m=1/\sqrt{2}$: $0.16563$ quartic-root vs. $0.18502$ Lorentzian vs. $0.31045$ smooth boxcar at $\Lambda=1.5$; $0.09200$ vs. $0.10032$ vs. $0.12335$ at $\Lambda=10$), all strictly bounded below $R_m^* = \frac{1}{2}\alpha_v$ and governed asymptotically by $\Delta(1/R) = C_1\Delta I_{\text{out}} + C_2\ln(R_{\text{ref}}/R) + o(1)$ with identical $C_1 = 8/\pi$ to within $0.20\%$.
   - **Arbitrary-$\sigma_0$ cold relativistic closure ($p=0$, constant effective $\kappa$):**
     $$\frac{1+\sigma_0 - \sqrt{(1+\sigma_0)(1+\sigma_0 B_{xm}^2)}}{\sigma_0} = \frac{2}{\pi\alpha_v}\!\left(1+\frac{1}{\kappa}\right) R_{\text{global}}\ln\Lambda$$
     reduces identically to **Lyubarsky (2005, *MNRAS* 358, 113–119, `arXiv:astro-ph/0501392`, Sect. 4, Eq. (24))** $B_x(0,0) = B_0(1 - \frac{2 v_{\rm in}}{\pi}\ln(L/l))$ as $\sigma_0,\kappa \to \infty, \alpha_v=1$, adding exact nonlinear $\sigma_0$-interpolation, finite-$(1+1/\kappa)$ and $\alpha_v$ factors, and self-consistent diffusion-region coupling without an ad hoc $B_{xm} = 0.5 B_0$ cutoff. As $B_{xm} \to 0$ at fixed $\sigma_0 > 0$, the exact asymptotic slope is $C_1^{\text{eff}}(\sigma_0) = C_1^{\text{rel}}(1 + 1/\sqrt{1+\sigma_0})$ (e.g., $0.82093$ at $\kappa=4, \alpha_v=1, \sigma_0=1000$, NOT the non-relativistic $1.59155$), because the flux-bending integral remains dominated by the magnetized outer inflow ($B \gg \sigma_0^{-1/2}$).
4. **Unified-Microscale Benchmark vs. Huang et al. (2026) & Direct 2D MHD PDE Verification:**
   Applying a single unified upstream lobe microscale $L_m = \sqrt{5}\,d_i/S_m$ consistently to both PIC and Hall MHD (with full peak-scale sensitivity reported in `SOLUTION.md` and `verify.py`), $\alpha_v$-independent BIE scaling captures the relative rate drop within $7.3\%$ (PIC: $2.37\times$ vs. $2.56\times$) and $10.4\%$ (Hall MHD: $3.09\times$ vs. $3.45\times$), reproduces flattening apparent log-log slopes and narrowing opening angles, and reports transparently both uncalibrated $\alpha_v = 1$ (MRE $134.3\%$ Hall MHD / $225.6\%$ PIC), literature PIC $\alpha_v$ from Li & Liu (2021) (MRE $28.6\%\text{--}38.9\%$ lobe / $11.1\%\text{--}16.0\%$ peak), and explicitly fitted 1-parameter $\alpha_v$ ($0.4225 \to 5.3\%$ MRE Hall MHD; $0.2972 \to 7.7\%$ MRE PIC). Direct 2D localized-resistivity MHD PDE runs confirm invariant $R_{\text{loc}} = R/B_{xm}^2$ with global rate decline driven by upstream field depression.

## Reproducing the Verification

```bash
cd /tmp && python3 -W error -I /path/to/submission/verify.py
```

Exits with status `0` and zero warnings (Python 3 stdlib, `numpy`, and `scipy` only; no network access).
