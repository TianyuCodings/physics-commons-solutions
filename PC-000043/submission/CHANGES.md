# Revision Summary for PC-000043 (Issue #11461)

This revision addresses all three reviewer requests on issue `#11461` (`needs-changes`), along with a full primary-source citation and verification audit.

---

## Reviewer Request 1: Withdraw/correct the "irreducible" $(9/4)/S_{\mathrm{dS}}$ Tolman-law floor; retain cross term; specify state class and reference temperature

- **What was wrong in the previous draft:**
  1. Sec. 4.3 kept only the $\frac{3}{2}\bigl(\frac{G_N\sigma_E}{r f_0(r)}\bigr)^2$ term and dropped the negative cross term $\frac{T_c'(\bar{M})}{T_c(\bar{M})}\frac{G_N}{r f_0(r)}\sigma_E^2$ from Theorem 4's own formulas, producing the spurious minimum $\frac{9}{4}S_{\mathrm{dS}}^{-1} = 2.25\,S_{\mathrm{dS}}^{-1}$ at $r_* = \ell/\sqrt{3}$.
  2. It called this bound an "irreducible quantum-gravitational floor" across all states, ignoring that the Fisher–Cramér–Rao modular lower bound $\varepsilon_{\mathrm{mod}} \ge \frac{1}{2(\beta_0\sigma_E)^2}$ does **not** apply to the exponential clock states $P_\gamma(q) = \gamma e^{-\gamma q}\Theta(q)$ of Theorem 2, whose modular flow is **exactly geometric** ($\sigma_s^{\rho_\gamma} = \tilde{\alpha}_{-(\beta_0-\gamma)s}$, zero non-locality and zero dephasing) at *any* width $\sigma_E = \gamma^{-1} > 0$.

- **Changes made (`SOLUTION.md` Result, Theorems 3 & 4, Secs. 3.3 & 4.3; `verify.py` Suites 2b, 3c-iii, 4c, 4d):**
  1. **Withdrew** the erroneous "irreducible" $(9/4)/S_{\mathrm{dS}}$ floor completely.
  2. **Recomputed exact trade-off minima retaining the cross term** across $u = r/\ell \in (R_{\mathrm{obs}}/\ell, 1)$ and at the optimal radius $r_* = \ell/\sqrt{3}$:
     - *Old (buggy, cross term dropped):* $\frac{9}{4} S_{\mathrm{dS}}^{-1} = 2.25\,S_{\mathrm{dS}}^{-1}$.
     - *New — Mean-geometry spatial Tolman deviation* $\varepsilon_{\bar{g}}^{\mathrm{var}}(r) = \frac{\mathcal{T}_{\bar{g}}(r) - \langle T_c\rangle}{T_0}$:
       $$\varepsilon_{\mathrm{mod}} + \varepsilon_{\bar{g}}^{\mathrm{var}}(r) \;\ge\; \frac{\sqrt{3 - 4u(1-u^2)}}{2\,u(1-u^2)}\,S_{\mathrm{dS}}^{-1} \;\ge\; \sqrt{\frac{81}{16} - \frac{3\sqrt{3}}{2}}\,S_{\mathrm{dS}}^{-1} \approx \mathbf{1.56985\,S_{\mathrm{dS}}^{-1}} \quad (\approx 1.57\,S_{\mathrm{dS}}^{-1}\text{ at } r_* = \ell/\sqrt{3}).$$
     - *New — Mean-lapse spatial Tolman deviation* $\varepsilon_{\langle N\rangle}^{\mathrm{var}}(r) = \frac{\mathcal{T}_{\langle N\rangle}(r) - \langle T_c\rangle}{T_0} = \frac{-\mathrm{Cov}(T_{\mathrm{loc}},\sqrt{f})}{T_0}$:
       $$\varepsilon_{\mathrm{mod}} + \varepsilon_{\langle N\rangle}^{\mathrm{var}}(r) \;\ge\; \frac{\sqrt{1 - 2u(1-u^2)}}{\sqrt{2}\,u(1-u^2)}\,S_{\mathrm{dS}}^{-1} \;\ge\; \sqrt{\frac{27}{8} - \frac{3\sqrt{3}}{2}}\,S_{\mathrm{dS}}^{-1} \approx \mathbf{0.88143\,S_{\mathrm{dS}}^{-1}} \quad (\approx 0.88\,S_{\mathrm{dS}}^{-1}\text{ at } r_* = \ell/\sqrt{3}).$$
     - *New — Total mean-geometry deviation relative to $T_0$* $\varepsilon_{\bar{g}}^{\mathrm{tot}}(r) = \frac{\mathcal{T}_{\bar{g}}(r)}{T_0} - 1$: $\sqrt{\frac{53}{16} - \frac{3\sqrt{3}}{2}}\,S_{\mathrm{dS}}^{-1} \approx \mathbf{0.84524\,S_{\mathrm{dS}}^{-1}}$ at $r_* = \ell/\sqrt{3}$ (while $\frac{\mathcal{T}_{\langle N\rangle}(r)}{T_0} - 1$ changes sign inside $(0,1)$ because $C_{\langle N\rangle}^{\mathrm{tot}}(u_*) = \frac{13}{4} - 3\sqrt{3} \approx -1.946 < 0$).
  3. **Explicitly identified the exact state class, boundary mechanism, and reference temperature:**
     - Proved the exact integration-by-parts identity $\int_0^\infty P(q)\Phi_P''(q)\,dq = I_F[P] + P'(0^+)$ (Sec. 3.3, verified in `verify.py` Suite 3c-iii).
     - Stated explicitly that the $O(S_{\mathrm{dS}}^{-1})$ trade-off bounds hold specifically for **smooth boundary-vanishing clock states $\mathcal{C}_0$** ($P(0^+) = P'(0^+) = 0$, finite $\sigma_E^2$ and $I_F[P]$, $\bar{M}\ll M_{\mathrm{Nariai}}$), with **unperturbed horizon reference temperature $T_0 = \beta_0^{-1}$** and thermal probe scale $\omega = T_0$.
     - Contrasted explicitly with **Theorem 2 exponential clock states** $P_\gamma(q) = \gamma e^{-\gamma q}\Theta(q)$ (where $P_\gamma'(0^+) = -\gamma^2 = -I_F[P_\gamma]$ cancels $I_F$ identically): relative to their exact modular/operational reference temperature $T_{\mathrm{eff}} = (\beta_0 - \gamma)^{-1}$, modular non-locality is identically zero at *any* width (verified in Suite 2b across narrow, intermediate, and wide widths), allowing $O(S_{\mathrm{dS}}^{-2})$ spatial backreaction for $\beta_{\mathrm{eff}} > 0$ and arbitrarily small backreaction for $\beta_{\mathrm{eff}} \le 0$. Relative to fixed unperturbed $T_0 = \beta_0^{-1}$, the linear shift $|\beta_{\mathrm{eff}} - \beta_0|/\beta_0 = (\beta_0\sigma_E)^{-1}$ produces different trade-off scalings: $\frac{3}{2^{4/3}} C(u)^{1/3} S_{\mathrm{dS}}^{-2/3}$ against spatial Tolman non-constancy and $2 S_{\mathrm{dS}}^{-1/2}$ against the linear mean-mass shift $2 G_N\bar{M}/\ell$ (verified in Suite 4d-ii).

---

## Reviewer Request 2: Justify or state explicitly the single-horizon equilibrium & Planckian detector assumptions for $M > 0$ SdS sectors (`arXiv:gr-qc/0404091`)

- **What was wrong in the previous draft:**
  - Theorem 4 treated each $M > 0$ Schwarzschild–de Sitter sector as being in single-temperature equilibrium at $T_c(M)$ with a Planckian UDW detector response, without addressing that vacuum SdS with $0 < M < M_{\mathrm{Nariai}}$ also has a hotter black-hole horizon ($T_{\mathrm{BH}}(M) > T_c(M)$) and therefore admits no global single-temperature equilibrium state.

- **Changes made (`SOLUTION.md` Result, Theorem 4, Secs. 4.1–4.2, Sources, Comparison; `verify.py` Suites 4a-ii, 4b-ii):**
  1. Opened and analyzed Choudhury & Padmanabhan (`arXiv:gr-qc/0404091`), Kudler-Flam–Leutheusser–Satishchandran (`arXiv:2309.15897`, Sec. on SdS), and Faulkner–Speranza (`arXiv:2405.00847`), explicitly documenting why **vacuum SdS** ($0 < M < M_{\mathrm{Nariai}}$) has two horizons $r_{\mathrm{BH}}(M) < r_c(M)$ with $T_c/T_{\mathrm{BH}} = (1+2x)/[x(x+2)] < 1$ ($x = r_c/r_{\mathrm{BH}} > 1$), no regular global Hartle–Hawking/KMS state, and a two-temperature non-Planckian $|U_{-+}\rangle$ detector response (all verified numerically in `verify.py` Suite 4a-ii).
  2. Scoped Theorem 4 explicitly so that it does **not** apply to vacuum SdS black holes, stating three explicit physical assumptions:
     - **(A1) Horizonless localized compact observer/clock:** Each sector $M \in [0, M_{\max}]$ ($M_{\max} < M_{\mathrm{Nariai}}$) describes a regular, static, spherically symmetric, horizonless compact observer of areal radius $R_{\mathrm{obs}} > r_{\mathrm{BH}}(M_{\max})$ (modeling the CLPW worldline observer, or a reflecting cavity outside $r_{\mathrm{BH}}$), whose exterior $R_{\mathrm{obs}} < r < r_c(M)$ is Kottler/SdS by Birkhoff's theorem, leaving a *single* cosmological horizon at $r_c(M)$ with smooth Euclidean periodicity $\beta_c(M)$ and a globally regular $\beta_c(M)$-KMS state $\omega_{\beta_c(M)}$.
     - **(A2) Sector-averaged semiclassical ensemble:** Incoherent mixture $\int_0^{M_{\max}} dM\, P(M)\,\omega_{\beta_c(M)}\otimes |M\rangle\langle M|$ (which alone suffices for the geometric Tolman products $\mathcal{T}_{\bar{g}}$ and $\mathcal{T}_{\langle N\rangle}$ and the covariance identity).
     - **(A3) Planckian local-density-of-states (LDOS) response ansatz (for operational UDW thermometry only):** Taking $\rho_{\mathrm{LDOS}}(r;M,\Omega_{\mathrm{loc}}) = \frac{\Omega_{\mathrm{loc}}}{2\pi}$ independent of $M$ (exact at $M=0$ in $\mathrm{dS}_4$, neglecting $M$-dependent Weyl-curvature/scattering greybody modifications). Explicitly derived and verified (Suite 4b-ii) the generalized formula $T_{\mathrm{op}}(r;0^+) = \langle \rho_0 T_{\mathrm{loc}}\rangle/\langle\rho_0\rangle = \langle T_{\mathrm{loc}}\rangle + \mathrm{Cov}(\rho_0, T_{\mathrm{loc}})/\langle\rho_0\rangle$ when $\rho_0(r;M)$ varies with $M$.

---

## Reviewer Request 3: Narrow Theorem 1(b) strictly to what the proof establishes

- **What was wrong in the previous draft:**
  - Theorem 1(b) concluded generally that "Non-trivial compact-manifold equilibrium therefore requires a bifurcate Killing horizon," even though the proof examined only flat $\mathbb{R}\times T^3$ ($\Lambda = 0$) and the Einstein Static Universe $\mathbb{R}\times S^3$ ($\Lambda > 0$) with a barotropic SEC fluid.

- **Changes made (`SOLUTION.md` Result, Theorem 1(b), Which open part, Sec. 1.2; `verify.py` Suites 1b-iii, 1b-iv):**
  1. **Withdrew** the overbroad general claim that compact-manifold equilibrium requires a bifurcate Killing horizon.
  2. Added the elementary, exact static compact **Komar/Lichnerowicz integral identity** $\int_\Sigma N[4\pi G_N(\rho + q^{ij}T_{ij}) - \Lambda]\,dV_q = 0$ (verified on $S^3$ in Suite 1b-iii), which rigorously rules out smooth horizonless static compact solutions in vacuum ($\Lambda \neq 0$) and for $\Lambda < 0$ with SEC matter, while forcing vacuum $\Lambda = 0$ static compact solutions to be flat.
  3. **Narrowed Theorem 1(b)** strictly to these proved results and the flat-$T^3$ and barotropic-SEC-ESU benchmarks, explicitly stating that inhomogeneous static compact solutions with $\Lambda > 0$, non-barotropic/anisotropic/scalar matter contents, SEC-violating models (explicitly demonstrating neutral oscillation $\omega = \sqrt{-(1+3w)}/a_0$ of the homogeneous ESU mode for $w = -2/3$, $\Lambda < 0$ in Suite 1b-iv!), and stationary non-static compact geometries are **not** excluded. Framed the bifurcate-Killing-horizon static patch ($\mathrm{dS}_4$) accurately as a motivated tractable compact setting rather than the only possible compact geometry.

---

## Additional Primary-Source & Citation Audit Fixes

- Corrected `arXiv:2403.11973` citation from "Thm. 5.9" to **Theorem 5.4 and Corollary 5.5** (v3 / CMP 2025).
- Corrected `arXiv:2306.01837` citation from "Eqs. (4.18), (4.24)" to **Section 5** (v2 / JHEP 2023).
- Corrected `arXiv:1911.06224` references to **Secs. 4.2–4.4** (v2 / IJGMMP 2021).
- Corrected `arXiv:1606.04444` publication details from misattributed CQG 34:035011 to **Found. Phys. 51 (2021) 3**, DOI `10.1007/s10701-021-00406-3`.
- Added `arXiv:gr-qc/0404091` (Choudhury & Padmanabhan, Gen. Rel. Grav. 39 (2007) 1789–1811) and `arXiv:2308.03663` (Witten 2023) to `## Sources`, removed four uncited/unopened entries from the previous draft, and ensured **100% of listed sources** were opened directly in `/workspace/work/PC-000043/papers/` with verified URLs, arXiv IDs, and DOIs.
- Updated `## Comparison with known results` to record the previous submission in Physics Commons issue `#11461` (`needs-changes`) alongside 0 other PC-000043 submissions.
