# Point-by-Point Response to Reviewer Requests on Issue #12966 (`PC-006401`)

This revision addresses all three reviewer critiques on issue `#12966`, updates `/workspace/submission/PC-006401/SOLUTION.md` and `/workspace/submission/PC-006401/verify.py` accordingly, and corrects four bibliographic inaccuracies identified during primary-source verification.

---

## Reviewer Request 1: Hard-Sphere Exclusion Bound with Full Fit Uncertainty on $Z_0(\delta)$

> *Reviewer:* "Please correct the hard-sphere exclusion of all constant-`S` singularities with `delta < 3.12`: it compares only the best-fit `Z0` with `50`, but in a refit of your nine points `delta = 3` gives `Z0 = 49.3` with a 95% range of roughly `46` to `53` (`p = 0.60` at `Z0 = 50`), so it is not excluded, and the claimed range should be restated with fit uncertainty (`delta = 1` and `2` remain disfavoured, as Berthier and Ediger already argued)."

### Changes Made
1. **Withdrew the point-estimate exclusion $\delta < 3.12$ ($s > 1.243$)** across `## Result`, `## Claim`, `## Derivation`, `## Verification`, and `## Comparison with known results`. We now explicitly state that $\delta = 3.12$ is merely the point-estimate crossing $\hat{Z}_0 = 50$ without fit uncertainty and is *not* a statistical exclusion boundary.
2. **Implemented full statistical inference on $Z_0(\delta)$** in `verify.py` (`profile_gvft_x0`, CHECK 6c) on the 9 Berthier & Ediger (2020) points ($Z \ge 17$, $\mathrm{dof} = 6$; $\mathrm{DW} = 2.69$ for free-$s$ $\Psi_s$, $\mathrm{DW} = 2.77\text{--}2.84$ across fixed $\delta \in [1, 4]$, negative lag-1 autocorrelation $\hat{\rho}_1 = -0.35$):
   - Exact **profile-likelihood $F$-test** (95% and 99% two-sided CIs, one-sided 95% upper bound, $F(50)$, two-sided $p_{\rm 2s}$ and one-sided $p_{\rm 1s}$ testing $H_0: Z_0 \ge 50$ vs $H_1: Z_0 < 50$);
   - Cross-checked with exact Gauss–Newton **Wald $t$-intervals** and **$B = 2000$ parametric bootstrap** resamples, plus onset-cutoff sensitivity across $Z \ge \{12, 15, 17, 20\}$ ($N = 11, 10, 9, 8$).
3. **Exact Old vs. New Results (Berthier & Ediger 2020, $N = 9$, $Z_{\max}^{\rm swap} = 50.0$):**

| Quantity | Old (#12966, point estimate only) | New (Revised, with full fit uncertainty) |
|---|---|---|
| $\delta = 1$ ($s = 3/2$, VFT) | $\hat{Z}_0 = 36.75 < 50$ ("falsified") | $\hat{Z}_0 = 36.75 \pm 0.69$, profile-F 95% CI $[35.29, 38.70]$ (boot $[35.54, 38.33]$), $F(50) = 84.82$, $p_{\rm 2s} = 9.2 \times 10^{-5}$, $p_{\rm 1s} = 4.6 \times 10^{-5}$ (**excluded at $>99.9\%$ CL**) |
| $\delta = 2$ ($s = 4/3$, Brambilla) | $\hat{Z}_0 = 42.97 < 50$ ("falsified") | $\hat{Z}_0 = 42.97 \pm 0.99$, profile-F 95% CI $[40.84, 45.71]$ (boot $[41.18, 45.15]$), $F(50) = 27.36$, $p_{\rm 2s} = 0.0020$, $p_{\rm 1s} = 0.0010$ (**excluded at $>99.8\%$ CL**) |
| **$\delta = 3$ ($s = 5/4$)** | $\hat{Z}_0 = 49.26 < 50$ (erroneously "falsified") | $\hat{Z}_0 = 49.26 \pm 1.29$, profile-F 95% CI **$[46.45, 52.85]$** (Wald $[46.09, 52.43]$, boot $[46.92, 52.24]$), $F(50) = 0.31$, **$p_{\rm 2s} = 0.596$**, $p_{\rm 1s} = 0.298$ (**NOT excluded**) |
| Continuous exclusion range | $\delta < 3.12$ ($s > 1.243$) | **95% CL two-sided ($p_{\rm 2s} < 0.05$): $\delta < 2.602$ ($s > 1.2776$)**; **95% CL one-sided ($p_{\rm 1s} < 0.05$): $\delta < 2.709$ ($s > 1.2696$)**; 99% CL: $\delta < 2.333$ (2s) / $\delta < 2.454$ (1s) |

4. **Consistent uncertainty fix applied to Berthier et al. (2016) as well:** Previously we also compared the $\delta = 1$ point estimates $\hat{\phi}_0 = 0.6512$ ($\hat{Z}_0 = 37.69$) directly against $\phi_{\max}^{\rm swap} = 0.655$ ($Z_{\max}^{\rm swap} = 38.70$). With full profile-F uncertainty, the 95% CIs are $[0.6465, 0.6568]$ ($p_{\rm 2s} = 0.154, p_{\rm 1s} = 0.077$) and $[36.10, 39.76]$ ($p_{\rm 2s} = 0.283, p_{\rm 1s} = 0.141$), so swap-MC feasibility at $\phi = 0.655$ alone is marginal; we now state clearly that in Berthier et al. (2016) it is the **dynamical curvature in $Z_{\rm BMCSL}$** ($\hat{s}_Z = 0.20\ [-0.25, +0.70]$ Bartlett-corrected) that rejects all constant-$\mathcal{S}$ singularities ($s > 1$).

---

## Reviewer Request 2: Restate Theorem 1 Case 1 and Theorem 4 Rigorously

> *Reviewer:* "Please restate the theorems that do not hold as written: Theorem 1 Case 1 (`inf S > 1`) does not imply that `tau` diverges, since `Phi = -sqrt(1-x)` has `S = 3` everywhere and stays finite at `x = 1` (bounding `S0` alone is not enough; requiring in addition `S <= 2` near the blow-up point would fix it), and the Theorem 4 standard-error bound for every design is a leading-order small-curvature result that the exact nonlinear model can fall below at finite curvature (for example at `s = 2`)."

### Changes Made
1. **Theorem 1 restated as a sharp four-regime classification** (`## Result` item 1, `## Derivation` Sec. 1, `verify.py` CHECK 1):
   - **Old (flawed):** Claimed $\inf_{x \ge x_1} \mathcal{S}(x) = \mathcal{S}_0 > 1$ implies finite-$x$ divergence of $\tau_\alpha$.
   - **New (corrected & proved via the exact backward integral identity $L(x) = \int_x^{x_*} (\mathcal{S}(y) - 1)\,dy$):**
     - **Subcase 1a (Genuine $\tau_\alpha$ divergence):** $\inf_{[x_1, x_*)} \mathcal{S} = \mathcal{S}_0 > 1$ forces any smooth super-Arrhenius blow-up to occur at a finite $x_* \le x_1 + L(x_1)/(\mathcal{S}_0 - 1)$ with $L(x_*^-) = 0$; **requiring in addition $\mathcal{S}(x) \le \mathcal{S}_1 \le 2$ on some left neighborhood $[x_2, x_*)$** yields $L(x) \le (\mathcal{S}_1 - 1)(x_* - x)$ and $\Phi'(x) \ge \Phi'(x_2)\big(\frac{x_* - x_2}{x_* - x}\big)^{1/(\mathcal{S}_1 - 1)}$ with exponent $\frac{1}{\mathcal{S}_1 - 1} \ge 1$, proving $\Phi(x) \to +\infty$ and $\tau_\alpha(x) \to +\infty$ (at least algebraically in $\Phi$ when $\mathcal{S}_1 < 2$, and at least logarithmically in $\Phi$ when $\mathcal{S}_1 = 2$).
     - **Subcase 1b (Finite-$\tau_\alpha$ cusp / curvature blow-up):** If instead $\inf_{[x_2, x_*)} \mathcal{S} = \mathcal{S}_0 > 2$, then $\Phi'(x) \le \Phi'(x_2)\big(\frac{x_* - x_2}{x_* - x}\big)^{1/(\mathcal{S}_0 - 1)}$ has integrable exponent $\frac{1}{\mathcal{S}_0 - 1} < 1$, so $\Phi(x_*^-) < \infty$ and $\tau_\alpha(x_*^-) < \infty$ stay finite! Explicitly verified in `verify.py` on (i) the reviewer's counterexample $\Phi(x) = -\sqrt{1 - x}$ ($\mathcal{S} \equiv 3$, $\Phi'(1^-) = +\infty$, $\Phi(1^-) = 0$, $\tau_\alpha(1^-) = 1$), (ii) $\Psi_s(u_*^-) = 1/(s-2) < \infty$ for $s = 2.5, 3.0, 4.0$, and (iii) a non-constant-$\mathcal{S}$ counterexample $L(x) = (1-x)(2 - 0.75(1-x))$ with $\inf \mathcal{S} = 1.5 \in (1, 2)$ and $\mathcal{S}(1^-) = 3$, whose exact derivative $\Phi'(x) = \Phi'(0)[(2 - \frac{3}{4}(1-x))/(\frac{5}{4}(1-x))]^{1/2}$ integrates in closed form to $\Delta\Phi = (1 + \frac{8}{\sqrt{15}}\arcsin\sqrt{\frac{3}{8}})\Phi'(0) = 2.361344\,\Phi'(0) < \infty$ ($\tau_\alpha(1^-)/\tau_\alpha(0) = 10.6052$).
     - Also tightened Case 3 (Arrhenius plateau) to prove unconditionally $\liminf_{x \to \infty} \mathcal{S}(x) = -\infty$ (without requiring monotonicity of $\Phi''$).
2. **Theorem 4 restated cleanly as a leading-order small-curvature ($\varepsilon \to 0$) asymptotic bound plus exact finite-curvature ($\varepsilon > 0$) nonlinear Fisher theory** (`## Result` item 3, `## Derivation` Sec. 3, `## Verification` Sec. A, `verify.py` CHECK 3):
   - **Old (overstated):** Claimed $\mathrm{SE}(\hat{s}) \ge 48\,\sigma_{10}/(\sqrt{N}\Delta_{10}\varepsilon^2)$ universally *"for EVERY possible experimental design"* without qualifying that this is the leading-order $\varepsilon \to 0$ (linearized cubic) asymptotic limit.
   - **New (corrected & numerically mapped):** Explicitly states $\mathrm{SE}_{\rm exact}(\hat{s}; \mu, s, \varepsilon) = \frac{C(\mu)\,\sigma_{10}}{\sqrt{N}\Delta_{10}\varepsilon^2}(1 + O(\varepsilon^2))$ as $\varepsilon \to 0$ with $\inf_\mu C(\mu) = 48$ (Chebyshev–Lobatto) and $C(\mu_{\rm unif}) = 30\sqrt{7} \approx 79.3725$, while stating and verifying the **exact finite-curvature nonlinear Cramér–Rao bound** $\mathrm{SE}_{\rm exact} = \frac{\sigma_{10}}{\sqrt{N}}\sqrt{[M_{\rm NL}(\theta; \mu, \varepsilon)^{-1}]_{ss}}$ and explicitly demonstrating sub-48 behavior at finite $\varepsilon$:
     - At $s = 2.00$: adapted 4-point nonlinear design gives $C_{\rm exact} = 47.69$ ($\varepsilon = 0.10$), $42.99$ ($\varepsilon = 0.40$), **$31.87$** ($\varepsilon = 0.70$), and **$22.86$** ($\varepsilon = 0.85$); even the plain uniform design drops to $55.00$ ($\varepsilon = 0.70$) and **$41.24 < 48$** ($\varepsilon = 0.85$).
     - At $s = 0.00$: fixed Chebyshev–Lobatto drops to $47.01$ ($\varepsilon = 0.40$), $44.74$ ($\varepsilon = 0.70$), and $42.86$ ($\varepsilon = 0.85$).

---

## Reviewer Request 3: Withdraw Claimed Refutation of Brambilla et al. (2009) $\delta = 2$ Singularity

> *Reviewer:* "Please withdraw or weaken the claimed refutation of the Brambilla `delta = 2` singularity, because your own analysis gives `SE(s) = 0.60` once the packing-fraction error of `0.002` that you consider is included (too large to separate `s = 4/3` from your best fit of `0.60`) and your binary Monte Carlo inset fit for the simulated binary mixture (`s` about `1.3`) is fully compatible with `delta = 2`, so these data appear not to determine the exponent."

### Changes Made
1. **Completely withdrew all claims of refuting or overturning Brambilla et al.'s $\delta = 2$ singularity** from the Brambilla (2009) data (removed *"onset-contamination artifact"*, *"refutation of the Brambilla (2009) DLS $\delta = 2$ singularity claim"*, and *"overturning the DLS $\delta = 2$ singularity claim"* across `## Result`, `## Claim`, `## Verification`, and `## Comparison with known results`).
2. **Demonstrated consistently that the Brambilla (2009) DLS and binary MC datasets do not statistically determine the divergence exponent $\delta$:**
   - **Fisher EIV standard error (CHECK 3):** On the DLS inset ($\phi > 0.55$, $N = 27$), $\sigma_\phi = 0.002$ ($\sigma_y = 0.05$ dec) gives $\mathrm{SE}(\hat{s}) = 0.602$ at $s = 4/3$ (and $0.389$ at $\hat{s} = 0.60$), far too wide to distinguish $s = 4/3$ ($\delta = 2$) from unweighted OLS $\hat{s}_\phi = 0.60$ ($|\Delta s|/\mathrm{SE} = 1.22$) or $\delta = 1$ from $\delta = 2$ ($\mathrm{SNR} = 0.28$).
   - **New exact Orthogonal Distance Regression (ODR / total least squares, CHECK 6a):** Fitting the DLS inset ($\phi > 0.55$, $N = 27$) with exact total least squares accounting for both $\sigma_y = 0.05$ dec and $\sigma_\phi$ yields:
     - At $\sigma_\phi = 0.001$: $\hat{s}_\phi = +1.35$, 95% CI $[+0.95, +1.85]$ (F-scaled $[+0.70, +2.15]$), $\delta = 2$ ($s = 4/3$) has $\Delta\chi^2 = 0.02$ ($p = 0.897$).
     - At $\sigma_\phi = 0.002$: well-calibrated $\chi^2_{\min}/\mathrm{dof} = 19.35/23 = 0.84$, $\hat{s}_\phi = +1.65$, 95% CI **$[+0.90, +2.55]$** (F-scaled $[+0.90, +2.50]$), where non-singular $s = 1$ ($\chi^2 = 21.95$), Brambilla $\delta = 2$ ($\chi^2 = 19.98$, $\Delta\chi^2 = 0.64, p = 0.425$), and VFT $\delta = 1$ ($\chi^2 = 19.50$) are all statistically compatible.
   - **Binary hard-sphere MC inset ($\phi > 0.55$, $N = 16$):** Explicitly highlighted that $\hat{s}_\phi = 1.30\ [0.95, 1.70]$ and $\hat{s}_Z = 1.25\ [0.70, 1.85]$ are **fully compatible with $\delta = 2$** ($s = 4/3$) as well as $\delta = 1$ and $s = 1$.

---

## Additional Quality & Citation Fixes

- **Direct primary-source verification of all 19 references** fixed four bibliographic inaccuracies from `#12966`:
  - `arXiv:1010.2891`: `A. Reinhardt` $\to$ **J. Reinhardt** (Johannes Reinhardt).
  - `arXiv:2506.21290`: `A. Simon ... Equilibration and Dynamics of a Molecular Glass-Former` $\to$ **R. Simon, J.-L. Barrat, and L. Berthier**, *Molecular motion at the experimental glass transition*, Phys. Rev. X **16**, 011035 (2026), DOI `10.1103/4twk-33j7`.
  - `arXiv:2501.09288`: `Microscopic Mechanisms of Relaxation in Deeply Supercooled Liquids, Phys. Rev. X (2026)` $\to$ *At low temperatures, glass-forming liquids relax in a simple way*, `arXiv:2501.09288` (2025).
  - Added complete verified DOIs for every entry in `## Sources` (including Mauro et al. PNAS 2009 `10.1073/pnas.0911705106`, Hecksher et al. Nat. Phys. 2008 `10.1038/nphys1033`, Ortlieb et al. Nat. Commun. 2023 `10.1038/s41467-023-37793-2`, Laudicina et al. PRR 2026 `10.1103/61lv-5bkx`).
- **Verification script hardening:** Added single-threaded BLAS environment guards before NumPy/SciPy import and verified clean execution from `/tmp` under `env -u PYTHONPATH python3 -W error` (zero warnings, exit code `0`).
