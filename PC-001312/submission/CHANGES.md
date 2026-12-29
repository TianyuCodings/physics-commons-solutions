# Changes Addressing Reviewer Requests on Issue #11657 (PC-001312)

This revision addresses all three numbered reviewer requests on [Issue #11657](https://github.com/OpenRSI-Foundation/physics-commons/issues/11657) in full, updating both `SOLUTION.md` and `verify.py`. All numbers below were reproduced verbatim by `cd /tmp && python3 -W error /workspace/submission/PC-001312/verify.py` (exit code `0`, zero warnings, runtime `94.1 s`).

---

## 1. Correction of the Kinematic Infrared Shielding Formula and Table

**Reviewer request:**
> Please correct the shielding formula $I_m/I_m^{(0)} = Z(\chi) + \alpha c_m$ and its table: the column labelled $Z(\chi)-1$ is only the leading logarithm $(2\alpha/9\pi)\ln\chi$, and with your own definition of $Z$ and your own routines it is $0.813\%$ rather than $0.951\%$ at $\chi = 10^8$, so neither value plus $\alpha c_1$ ($0.234\%$) gives the computed $1.014\%$; averaging $Z(q\chi)$ over the bare $q^m$ recoil spectrum and then adding $\alpha c_m$ does reproduce your full results for $m = 1, 2, 3$.

**What changed:**
- **Corrected the formula in `## Result`, `## Derivation` §4, and `## Verification` §3:** Replaced $I_m/I_m^{(0)} = Z(\chi) + \alpha c_m^{(\rm bc)}$ with the exact recoil-spectrum-averaged shielding theorem derived by factoring $Z(q\chi) \equiv [1 - \mathrm{Re}\,\widehat{\Pi}(0, q\chi)]^{-1}$ out of $\rho_{1,2}(l^2, q\chi)$ and $\rho_0(l^2, q\chi)$ at the actual photon parameter $\chi_l = q\chi$:
  $$\frac{I_m^{\rm b\text{-}c}(\chi)}{I_m^{(0)}(\chi)} = \langle Z(q\chi)\rangle_m + \alpha\,c_m^{(\rm bc)} + \mathcal{O}\!\left(\alpha^{(3m+1)/2},\,\alpha^2\ln\chi,\,\chi^{-1/3}\right),$$
  and showed further that accounting for the exact running-coupling rescaling $\alpha \to \alpha_{\rm eff}(q\chi) = Z(q\chi)\alpha$ inside the subtracted spectral integral removes the leading $\mathcal{O}(\alpha^2\ln\chi)$ residual:
  $$\frac{I_m^{\rm b\text{-}c}(\chi)}{I_m^{(0)}(\chi)} = \langle Z(q\chi)\rangle_m + \langle Z(q\chi)\rangle_m^2\,\alpha\,c_m^{(\rm bc)} + \mathcal{O}\!\left(\alpha^{(3m+1)/2},\,\alpha^2,\,\chi^{-1/3}\right).$$
- **Derived exact closed-form asymptotics of $Z(\chi)$ and $\langle Z(q\chi)\rangle_m$:** Proved analytically and verified numerically (`verify.py` §3B) that
  $$\mathrm{Re}\,\widehat{\Pi}(0,\chi_l) = \frac{2\alpha}{9\pi}\left(\ln\frac{\chi_l}{\sqrt{3}} - \gamma_E - \frac{5}{3}\right) + \mathcal{O}(\alpha\chi_l^{-2/3}), \qquad C_Z \equiv \frac{5}{3} + \gamma_E + \frac{1}{2}\ln 3 = 2.79318848,$$
  and $\langle Z(q\chi)\rangle_m = Z(\chi) + \frac{2\alpha}{9\pi}\langle\ln q\rangle_m + \mathcal{O}(\alpha^2\ln\chi,\chi^{-2/3})$ with exact closed-form bare log-averages $\langle\ln q\rangle_1 = -0.685026$, $\langle\ln q\rangle_2 = -0.354253$, $\langle\ln q\rangle_3 = -0.233264$.
- **Fixed `verify.py` §3 and `SOLUTION.md` tables (and also fixed `<y>_Z` in Benchmark 4B to use exact $Z(\chi_l)$ instead of the leading logarithm):**
  - Old `Z(10^8) - 1` column (leading-log only): `+0.951%`.
  - New exact `Z(10^8) - 1 = [1 - Re Pi_hat(0, 10^8)]^{-1} - 1`: **`+0.813%`** (`+0.008132`, matching asymptotic to `7.48e-9`).
  - Old decomposition at $\chi = 10^8$: failed to add up (`0.951% + 0.234% = 1.185%` vs `1.014%`, or `0.813% + 0.234% = 1.047%` vs `1.014%`).
  - New recoil-averaged decomposition at $\chi = 10^8$ (with exact $Z_0$-subtracted $c_m^{(\rm bc)} = +0.3206, +0.1039, +0.0865$; frozen-$\mathrm{Re}\,\Pi_0$ $c_m^{(\rm fz)} = +0.3201, +0.1037, +0.0864$ also reported):
    - $m = 1$: $\langle Z(q\chi)\rangle_1 - 1 = +0.7773\%$ + $\alpha c_1^{(\rm bc)} = +0.2340\%$ $= +1.0113\%$ vs exact $+1.0143\%$ (additive err `-3.05e-5`; RG-improved `+1.0149%`, err `+6.04e-6`).
    - $m = 2$: $\langle Z(q\chi)\rangle_2 - 1 = +0.7946\%$ + $\alpha c_2^{(\rm bc)} = +0.0758\%$ $= +0.8704\%$ vs exact $+0.8716\%$ (additive err `-1.18e-5`; RG-improved `+0.8716%`, err `+3.23e-7`).
    - $m = 3$: $\langle Z(q\chi)\rangle_3 - 1 = +0.8010\%$ + $\alpha c_3^{(\rm bc)} = +0.0631\%$ $= +0.8641\%$ vs exact $+0.8651\%$ (additive err `-1.01e-5`; RG-improved `+0.8651%`, err `+3.35e-8`).
  - In `verify.py` §3C, asserted `|err_add| < 4e-5` and `|err_RG| < 1.5e-5` across all $\chi \in [1, 10^8]$ and all $m = 1, 2, 3$.

---

## 2. Rigorous Derivation of Theorem 3 (Complex-$l^2$-Plane Analyticity, Landau Ghost Subtlety, and All-Order Cut Telescoping) & Narrowed Claim Regarding `arXiv:2605.12479` §VIII

**Reviewer request:**
> Please either derive the all-order cutting formula (Theorem 3), including why the dressed propagators have no singularities in the upper half $l^2$ plane (negativity of $\mathrm{Im}\,\Sigma$ on the real axis alone does not show this without analyticity and growth bounds there) and how the cut contributions follow to all orders, or narrow the claim that the open problem of `arXiv:2605.12479`, Section VIII, is resolved to what is actually shown for the single dressed-photon mass-operator diagram.

**What changed (addressed both parts rigorously):**
- **Narrowed the claim on `arXiv:2605.12479` §VIII everywhere (`## Result`, `## Claim`, `## Which open part`, `## Derivation` §2, `## Comparison with known results`):** Explicitly restricted the claim to the **single dressed-photon (all-order bubble-chain) electron mass-operator diagram** $\mathcal{M}^{\rm b\text{-}c}$ (generalizing $\mathcal{M}^{(4),\rm pol}$ of `2605.12479` §V to all bubble orders $r \ge 0$), explicitly stating that Veltman unstable-particle cutting rules and higher-order renormalization for arbitrary multi-loop topologies with multiple dressed photon lines, dressed fermion lines, or general external-leg renormalization remain open.
- **Provided a complete, rigorous 3-step proof of Theorem 3 in `## Derivation` §2 and added direct numerical checks in `verify.py` §1C–1D:**
  1. *Complex $\mathbb{C}_+$ holomorphicity & UV growth bounds:* Proved from the proper-time Ritus integrals that $\Pi_{1,2}(z,\chi_l)$ and $\widehat{\Pi}(z,\chi_l)$ are holomorphic throughout $\mathbb{C}_+ = \{\mathrm{Im}\,z > 0\}$ and continuous up to $\mathbb{R}$, with $\Pi_{1,2}(z,\chi_l) = \mathcal{O}(|z|^{-1/2})$ (unsubtracted Cauchy dispersion verified to `2.71e-4`) and $\widehat{\Pi}(z,\chi_l) = \frac{\alpha}{3\pi}(\ln(-z/m^2) - \frac{5}{3}) + o(1)$ (Poisson–Herglotz and once-subtracted Cauchy dispersion verified to `1.10e-5` and `2.33e-5`).
  2. *Exact singularity count in $\overline{\mathbb{C}_+}$ via Poisson–Herglotz and the Argument Principle:*
     - Proved $D_L(z) = i/(1-\widehat{\Pi}(z))$ has **0** singularities in $\overline{\mathbb{C}_+}$ ($\mathrm{Im}[1-\widehat{\Pi}(z)] > 0$ throughout $\mathbb{C}_+$) and decays as $\mathcal{O}(1/\ln|z|)$ on $C_R^+$.
     - Corrected the over-simplified old claim for $D_{1,2}^{\rm tr}(z) = -i/(z - \Sigma_{1,2}(z))$: by the Argument Principle on $\partial\mathbb{C}_+$, in **unregulated 1-loop QED** $z - \Sigma_i(z)$ has winding number $N_{\rm zeros}(\mathbb{C}_+) = \frac{\pi+\pi}{2\pi} = 1$—**zero** physical-scale singularities and **exactly one** unphysical negative-residue **QED Landau ghost pole** $z_{*,i} \in \mathbb{C}_+$ at $Q_L^2 = m^2\exp(3\pi/\alpha + 5/3) \approx 10^{561.63}\,m^2$ (explicitly located at test coupling $\alpha = 2, \chi_l = 1000$: $z_{*,1} = -547.6578 + 32.5222i$, $R_{*,1} = -5.1571 - 1.0002i$, $|{\rm res}| = 5.74\times 10^{-11}$). Under any physical UV regulation below $Q_L$ ($1 - \widehat{\Pi}_\Lambda(\infty) > 0$), the real-axis winding flips to $-\pi$ giving $N_{\rm zeros}(\mathbb{C}_+) = 0$ identically; equivalently, in unregulated 1-loop QED, the Landau-ghost residue in $J_i^{(\rm Landau)}$ and the unphysical Landau spike $+\frac{3\pi}{\alpha}\delta(l^2+Q_L^2)$ in $\rho_i(l^2)$ cancel identically, and subtracting $R_{*,i}/(z - z_{*,i})$ restores zero-freeness in $\overline{\mathbb{C}_+}$ while changing $\rho_i(l^2)$ at all physical virtualities $|l^2| \ll Q_L^2$ by only $\mathcal{O}(\exp(-10^{840}))$.
  3. *Derivation of both sides of the cutting equation to all bubble orders $r$:* Proved $J_L = J_{i,\Lambda} = J_i^{\rm phys} = 0$ rigorously via Jordan's lemma (yielding the LHS spectral integral, while also fixing the sign typo in the old prose from `-2 Re D_L` to `+2 Re D_L = 2\pi\rho_0` and `-2 Re D_i^{\rm tr} = 2\pi\rho_i`), and proved on the RHS via the orthogonal projector basis $\{P^{(1)}, P^{(2)}, P^{(L)}\}$ and exact $r$-bubble cut telescoping identity (verified to `1.57e-16` for $r = 0\dots 10$) plus non-perturbative identity $-[D_i^{\rm tr} + (D_i^{\rm tr})^*] = |D_i^{\rm tr}|^2(2\varepsilon - 2\,\mathrm{Im}\,\Sigma_i)$ that all photon-line cuts and $\pm 2\pi^2\delta^2(l^2)$ pinch singularities vanish identically as $\varepsilon \to 0^+$ (`2.23e-13` at $\varepsilon = 10^{-12}$), leaving the all-order sum of bubble cuts equal to $2\pi\rho_i$ and $2\pi\rho_0$.

---

## 3. Fixes to the Two Finite-Pulse Claims

**Reviewer request:**
> Please fix two finite-pulse claims: the check $|\text{bc} - \text{bare}| = 0$ at $\chi_0 = 0.01$ is true by construction because `verify.py` sets the dressing ratio to $1$ for $\chi < 0.05$, so it does not demonstrate the reduction to the LCFA description (please test it with the dressing left on); and the results at $g_0 = 73$ ($\chi_0 = 10^6$) are called controlled although you also state that the truncation is controlled only up to $g$ of order $10$ ($\chi$ up to about $10^5$), so they should be labelled as outside that range or the range justified.

**What changed:**
- **3A. Removed the artificial `chi < 0.05` bypass and tested LCFA reduction with dressing genuinely ON:**
  - Replaced `if chi < 0.05: return np.ones_like(u)` in `verify.py` (`make_bc_ratio_fn`) with the exact narrow-width Euler–Heisenberg bubble-chain dressing `bc_ratio_EH_exact(chi, u)` using $l_{0,1}^2 = -\frac{4}{45\pi}\alpha m^2\chi_l^2$, $l_{0,2}^2 = -\frac{7}{45\pi}\alpha m^2\chi_l^2$, $\partial_{l^2}\mathrm{Re}\,\Sigma_1(0,\chi_l) = -\frac{2}{45\pi}\alpha\chi_l^2$, $\partial_{l^2}\mathrm{Re}\,\Sigma_2(0,\chi_l) = -\frac{23}{315\pi}\alpha\chi_l^2$ (verified directly against `dW_bc_du_exact` across $\chi \in \{0.001, 0.01, 0.05\}$ to max relative error `9.76e-5` on `ratio - 1`).
  - Old claim at $\chi_0 = 0.01, \rho = 1.0$: `|bc - bare| = 0.00` (tautological due to cutoff).
  - New genuine result with dressing ON (`verify.py` §4A): $\langle y\rangle_{\rm bc} - \langle y\rangle_{\rm bare} = \mathbf{-3.0305\times 10^{-9}}$ (relative shift `-6.9772e-9`), independently cross-checked via a low-$\chi$ spline built directly from `dW_bc_du_exact` (`-3.0297e-9`, rel diff `2.86e-4`).
  - Added explicit scaling sweep across $\chi_0 \in \{0.005, 0.01, 0.02\}$ ($\rho = 1.0, N=200$, dressing ON): $\Delta\langle y\rangle = -7.5537\times 10^{-10}, -3.0222\times 10^{-9}, -1.2107\times 10^{-8}$, confirming $\Delta\langle y\rangle/\chi_0^2 \simeq -3.02\times 10^{-5} \propto -\alpha$ and genuine asymptotic reduction to bare LCFA as $\alpha\chi^{2/3} \to 0$.
- **3B. Explicitly separated the controlled $N_f = 1$ regime ($\chi_0 \le 10^5, g_0 \le 15.72$) from $\chi_0 = 10^6$ ($g_0 = 72.97$) as outside the formally controlled range:**
  - Old claim (`SOLUTION.md` `## Result` item 4): called $\chi_0 \in [10, 10^6]$ ($g_0 \in [0.03, 72.97]$) "controlled Ritus–Narozhny predictions" while simultaneously stating in `## Derivation` §5 that the truncation is controlled only up to $g \sim \mathcal{O}(10)$ ($\chi \lesssim 10^5$).
  - New treatment:
    - Added $\chi_0 = 10^5$ ($g_0 = 15.72$, $\alpha g_0 = 0.115$, $\sqrt{\alpha}g_0^{1/2} = 0.34$) explicitly to Benchmark 4B and the discretization convergence check 4C ($P_{\rm surv}: 0.15150 \to 0.11686$ [$-22.87\%$], soft shoulder $0.01856 \to 0.03013$ [$1.62\times$], $\langle y\rangle: 0.60572 \to 0.60389$ [$-0.303\%$], exact-`Z` $\langle y\rangle_Z = 0.60459$; grid convergence `8.82e-4` in $P_{\rm surv}$ and `9.17e-7` in $\langle y\rangle$), establishing the observable scale-separated dichotomy cleanly **within** the formally controlled $N_f = 1$ regime $\chi_0 \le 10^5$.
    - Explicitly labelled $\chi_0 = 10^6$ ($g_0 = 72.97$, $\alpha g_0 = 0.533$, $\sqrt{\alpha}g_0^{1/2} = 0.730$) in `## Result`, `## Derivation` §5, `## Verification` §4B, `## Comparison with known results`, and `verify.py` stdout—and likewise $\chi = 10^6, 10^8$ in the CCF moment table §3C—as **outside the formally controlled $N_f = 1$ truncation regime** (exact in large-$N_f$ external-field QED; presented strictly as an asymptotic / large-$N_f$ extrapolation benchmark for $N_f = 1$).
    - Also corrected `<y>_Z` in Benchmark 4B to use the exact `Z(chi_l) = [1 - Re Pi_hat(0, chi_l)]^{-1}` (updating e.g. $\chi_0 = 10: 0.75991 \to 0.76001$, $\chi_0 = 1600: 0.61755 \to 0.61797$, $\chi_0 = 10^6: 0.60285 \to 0.60331$), eliminating the previous leading-log overshoot at low $\chi_0$.
