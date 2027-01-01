# Revision Summary (`CHANGES.md`) — PC-2481 (Issue #12767)

This document summarizes every change made in response to the three reviewer requests on GitHub Issue #12767, with before/after numbers verified by `verify.py` (exit `0`, runtime `48.28 s`, stdlib + `numpy` + `scipy` only, zero network calls).

---

## Request 1: Correct missing $1/(4\pi)$ in $S_{\mathrm{core}}$ and recompute/withdraw Benchmark B3 with core electrons included

> *"1. Please correct S_core, which is missing a factor 1/(4π) (the core-electron potential drop at the origin is m_e Σ⟨β/r⟩/(4πM), about 3.0e10 eV² for Sr and 7.0e10 eV² for Yb+, not 3.75e11 and 8.80e11), and then recompute benchmark B3 with the core electrons included or withdraw its values such as 4.17e-19, because your own Check 3 at the same parameters shows the core changes the Yb+ differential screening radius by a factor of 6.8."*

### What was fixed
1. **Corrected $S_{\mathrm{core}}(Z)$ formula and values (`SOLUTION.md` Sec. 1 & 5, `verify.py` CHECK 3):**
   - Corrected $S_{\mathrm{core}}(Z) = \frac{m_e}{4\pi}\sum_{c\in\mathrm{core}}\langle\beta_{\mathrm{D}}/r\rangle_c$ (adding the missing $1/(4\pi)$ from the 3D radial density $\rho_{\mathrm{core}}(r) = m_e n_{\mathrm{scalar,core}}(r)/(4\pi r^2)$ in $\Delta\phi_{\mathrm{core}}(0) = M^{-1}\int_0^\infty r\,\rho_{\mathrm{core}}(r)\,dr$).
   - Verified that `solve_chameleon_with_core` already had the exact $4\pi$ cancellation in $\tilde\rho_{\mathrm{core}} = \rho_{\mathrm{core}}/\bar\rho_N$, upgraded it to use 2-point Gauss–Legendre cell-averaged core density with smooth $r\to 0$ limit and physical $\kappa_{\mathrm{bg}}^2$, and added an automated **linearized core-only BVP identity test** (`CHECK 3`): $1 - y_{\mathrm{core}}(0) = 2.8771\times 10^{-6}$ vs $S_{\mathrm{core}}/(M\phi_{\mathrm{bg}}) = 2.8740\times 10^{-6}$ (relative error $+1.11\times 10^{-3}$).
   - With the corrected $S_{\mathrm{core}}(Z)$, the threshold $M\phi_1 = 4.86\times 10^{10}\,\mathrm{eV}^2$ at B3 ($M/M_{\mathrm{Pl}}=10^{-12}$) now matches Check 3's species-by-species screening onset quantitatively ($^{87}\mathrm{Sr}$ below threshold $\to +1.6\%$; $^{133}\mathrm{Cs}$ right at threshold $\to +9.2\%$; $^{171}\mathrm{Yb}^+$ above threshold $\to 6.86\times$ K-shell screening!).
2. **Withdrew the nucleus-only B3 value $+4.17\times 10^{-19}$ as a physical prediction and recomputed both B2b and B3 self-consistently WITH core electrons (`SOLUTION.md` Sec. 6, `verify.py` CHECK 4):**
   - Fed the spatially varying differential profile $s(r;\phi_2) - s(r;\phi_1)$ from the coupled nonlinear nucleus+core BVP directly into the relativistic DKS Hamiltonian for every optical and hyperfine clock transition at both B2b and B3.
   - Confirmed clean Regime II core-independence at **B2b** ($M/M_{\mathrm{Pl}}=10^{-11}$, core shifts every pair by $<0.2\%$), retaining B2b as our flagship core-independent prediction.
   - At **B3** ($M/M_{\mathrm{Pl}}=10^{-12}$), explicitly withdrew the probe-electron value $+4.17\times 10^{-19}$ for $^{171}\mathrm{Yb}^+$ E3–E2 (keeping it only as an italicized invalid reference row) and reported the full self-consistent mean-field nucleus+core B3 shifts, flagging B3 explicitly as a semiclassical mean-field Regime II/III transition benchmark pending a quantum electron-backreaction study.

### Before / After numbers (Request 1)

| Quantity | Previous (Rev. 1) | Revised (Rev. 2) |
| :--- | :---: | :---: |
| $S_{\mathrm{core}}(^{87}\mathrm{Rb})$ | *(not listed)* | **$2.879\times 10^{10}\,\mathrm{eV}^2$** |
| $S_{\mathrm{core}}(^{87}\mathrm{Sr})$ | $3.750\times 10^{11}\,\mathrm{eV}^2$ *(missing $1/4\pi$)* | **$2.984\times 10^{10}\,\mathrm{eV}^2$** |
| $S_{\mathrm{core}}(^{133}\mathrm{Cs})$ | $6.251\times 10^{11}\,\mathrm{eV}^2$ *(missing $1/4\pi$)* | **$4.975\times 10^{10}\,\mathrm{eV}^2$** |
| $S_{\mathrm{core}}(^{171}\mathrm{Yb}^+)$ | $8.795\times 10^{11}\,\mathrm{eV}^2$ *(missing $1/4\pi$)* | **$6.999\times 10^{10}\,\mathrm{eV}^2$** |
| B2b ($^{171}\mathrm{Yb}^+$ E3–E2, $M/M_{\mathrm{Pl}}=10^{-11}$) | $+1.248\times 10^{-19}$ (no core) | **$+1.248\times 10^{-19}$** (no core) / **$+1.250\times 10^{-19}$** (+core, $+0.18\%$) |
| B3 ($^{133}\mathrm{Cs}$ HF–$^{87}\mathrm{Sr}$ opt, $M/M_{\mathrm{Pl}}=10^{-12}$) | $+5.08\times 10^{-20}$ (probe-$e$) | **$+5.91\times 10^{-20}$** (+core, $K_{\mathrm{diff}}=+2.648$; $+16.5\%$) |
| B3 ($^{171}\mathrm{Yb}^+$ HF–E2) | $+1.26\times 10^{-19}$ (probe-$e$) | **$+7.40\times 10^{-19}$** (+core, $K_{\mathrm{diff}}=+33.18$; $5.86\times$) |
| B3 ($^{171}\mathrm{Yb}^+$ HF–E3) | $-2.90\times 10^{-19}$ (probe-$e$) | **$-2.16\times 10^{-18}$** (+core, $K_{\mathrm{diff}}=-96.76$; $7.44\times$) |
| B3 ($^{171}\mathrm{Yb}^+$ E3–E2) | $+4.17\times 10^{-19}$ *(withdrawn)* | **$+2.90\times 10^{-18}$** (+core, $K_{\mathrm{diff}}=+129.94$; $6.96\times$, mean-field Regime II/III) |

---

## Request 2: Withdraw/reword the "$>700\times$ refutation" of `arXiv:2410.17292` App. D.1

> *"2. Please withdraw or reword the statement that App. D.1 of arXiv:2410.17292 is refuted by more than 700×, since it divides a clock sensitivity K by a bound on the field ratio φ_nuc/φ_bg − 1 (your own Benchmark 2 profiles stay within that 2e-3 bound); what your K values can challenge is the paper's inference that optical transitions are unaffected."*

### What was fixed
- **Completely withdrew** the "$>700\times$ refutation" phrasing everywhere in `SOLUTION.md` (Result item 2, Which open part, Derivation Sec. 4, Comparison table).
- **Explicitly verified and stated** (`verify.py` CHECK 3 & CHECK 4) that in clean Regime II (Benchmark B2b), the nuclear field perturbation at $1\,\text{\AA}$ **stays well within** `arXiv:2410.17292`'s $2\times 10^{-3}$ bound: $|1-\theta_{\mathrm{nuc}}(1\,\text{\AA})| = (1.08\text{--}1.36)\times 10^{-4} \ll 2\times 10^{-3}$ (and $|1-\theta_2(1\,\text{\AA})| = (0.69\text{--}1.20)\times 10^{-3} < 2\times 10^{-3}$ even with core electrons included).
- **Stated precisely what our $K_{\mathrm{opt}}$ values challenge:** the qualitative **inference** in `arXiv:2410.17292` Sec. V.A.4 and Appendix D.1 that a small field perturbation $|1-\theta(1\,\text{\AA})|\ll 1$ implies negligible nuclear-screening impact on optical transitions. Because $\delta\hat{\mathcal{H}}_\phi = \beta_{\mathrm{D}} m_e s(r)$ scales with the electron rest mass $m_e = 511\,\mathrm{keV}$ rather than the optical transition energy $E_{\mathrm{opt}} \sim 1.8\text{--}2.8\,\mathrm{eV}$, the leverage ratio $m_e/E_{\mathrm{opt}} \sim (2\text{--}3)\times 10^5$ (equivalently $\alpha^{-2} \approx 1.88\times 10^4$) turns $|1-\theta(a_0)|\sim 10^{-4}$ into $\mathcal{O}(1)\text{--}\mathcal{O}(16)$ fractional clock sensitivities $K_{\mathrm{opt}}$, so the intra-atomic optical shift $K_{\mathrm{opt}}\Delta\eta$ is comparable to or larger than the universal metric redshift $\Delta\eta$ itself.
- **Kept distinct** the separate Regime III breakdown ($M/M_{\mathrm{Pl}}\le 10^{-13}$), where mean-field core-electron self-screening violates the $2\times 10^{-3}$ field-ratio bound itself ($|1-\theta_2(1\,\text{\AA})| = 0.430\text{--}0.521$), and cited upheld PC-2481 challenge #14516 regarding the internal $1\,\mathrm{fm}$ vs $1\,\text{\AA}$ caption and $0.631\,\mathrm{u}$ sphere defects of `2410.17292` Fig. 4.

---

## Request 3: Replace unsupported 5–15% heavy-atom accuracy claim with independent E2 & E3 cross-checks and a supported uncertainty budget

> *"3. Please replace the claimed 5–15% accuracy of the heavy-atom coefficients with an uncertainty you can support, because your only independent Yb+ E2 check differs substantially (−2.14 eV against −1.37 eV) and the E3 value, which drives the largest predicted signal, has no independent check."*

### What was fixed
1. **Withdrew** the unsupported uniform `5–15%` heavy-atom accuracy claim.
2. **Implemented three independent relativistic all-electron atomic-structure solvers directly inside `verify.py` (`CHECK 2f`):**
   - True all-electron relativistic **Dirac–Hartree–Fock (DHF)** (nonlocal Slater–Fock exchange via spectral multipole kernels $M^{(k)}$ and Roothaan open-shell coupling; variational consistency checked via Hellmann–Feynman vs finite-difference $dE/dZ$ on $^{171}\mathrm{Yb}^+$ E3 to $6.3\times 10^{-5}\,\mathrm{eV}$),
   - **DHF + Perdew–Zunger correlation (`DHF+PZ`)**, and
   - **DKS-$X\alpha$-Latter** ($\alpha_x = 2/3, 1.0$).
3. **Resolved the $^{171}\mathrm{Yb}^+$ E2 $-2.14\,\mathrm{eV}$ vs $-1.37\,\mathrm{eV}$ discrepancy completely:**
   - Diagnosed that $-2.1391\,\mathrm{eV}$ is the finite-difference **secant** $E_{\mathrm{E2}}(\mathrm{Lu\,III}) - E_{\mathrm{E2}}(\mathrm{Yb\,II})$ across $Z=70\to 71$, which includes strong negative curvature $d^2E_{\mathrm{E2}}/dZ^2 \approx -1.12\,\mathrm{eV}$ from $5d$-orbital collapse (not the $Z=70$ tangent slope).
   - Comparing **secant-to-secant** ($Z=70\to 71$): relativistic DHF gives **$-2.1386\,\mathrm{eV}$** (**$-0.02\%$** from NIST $-2.1391\,\mathrm{eV}$) and DKS-LDA gives **$-1.9941\,\mathrm{eV}$** (**$-6.8\%$** from NIST).
   - Comparing the **$Z=70$ tangent slope** $dE_{\mathrm{E2}}/dZ_{\mathrm{vec}}$ against four published relativistic many-body King-plot $D_\beta(m_\phi\to 0)$ calculations confirms tight agreement: DKS-LDA $-1.373\,\mathrm{eV}$, DHF $-1.412\,\mathrm{eV}$, Hur et al. (`2201.03578`) GRASP2018 $-1.461\,\mathrm{eV}$, Hur et al. / Door et al. (`2403.07792`) AMBiT $-1.468\,\mathrm{eV}$, Figueroa et al. (`2111.01429`, Dzuba–Flambaum) BO+RPA $-1.473\,\mathrm{eV}$, Kawasaki et al. (`2402.13541`) AMBiT $-1.501\,\mathrm{eV}$, and DHF+PZ $-1.635\,\mathrm{eV}$.
4. **Added independent cross-checks for $^{171}\mathrm{Yb}^+$ E3 (both our own DHF / DHF+PZ / DKS-$X\alpha$-Latter AND published relativistic CI+MBPT literature!):**
   - Converted published King-plot $D_\gamma(m_\phi=1\,\mathrm{eV})$ factors for $^{171}\mathrm{Yb}^+$ E3 ($4f^{14}6s\to 4f^{13}6s^2$) to $dE_{\mathrm{E3}}/dZ_{\mathrm{vec}}$: Kawasaki et al. (`2402.13541`, expanded AMBiT CI+MBPT) gives **$+8.905\,\mathrm{eV}$**, and Hur et al. (`2201.03578`) / Door et al. (`2403.07792`, finite-field AMBiT CI) gives **$+10.635\,\mathrm{eV}$** (noting up to $\sim 20\%$ core-polarization uncertainty).
   - Our independent solvers give: DKS-LDA $+8.512\,\mathrm{eV}$, DKS-$X\alpha(2/3)$+Lat $+8.235\,\mathrm{eV}$, Relativistic DHF $+9.772\,\mathrm{eV}$, DHF+PZ $+9.834\,\mathrm{eV}$, and DKS-$X\alpha(1.0)$+Lat $+10.306\,\mathrm{eV}$.
   - Diagnosed Hur et al.'s fixed-core GRASP2018 outlier ($+22.04\,\mathrm{eV}$) quantitatively: bare frozen-orbital $\langle 1/r\rangle_{4f_{7/2}} - \langle 1/r\rangle_{6s} = +36.98\,\mathrm{eV}$ is reduced by $\sim 75\%$ upon full self-consistent relaxation of the remaining 13 $4f$ electrons and $5s/5p$ shells.
5. **Replaced the unsupported `5–15%` claim with a species-specific, quantitatively supported uncertainty budget propagated through all flagship B2b differential shifts:**

### Before / After uncertainty budget (Request 3)

| Species / Transition | Previous Claim | Multi-Method & Published Literature Spread ($K_A$ unif / $dE/dZ$) | New Supported Uncertainty |
| :--- | :---: | :--- | :---: |
| $^{87}\mathrm{Sr}$ optical | $\sim 5\text{--}15\%$ | DKS-LDA $+1.480$, DHF $+1.308$, DHF+PZ $+1.279$, $X\alpha$L $+1.376\text{--}1.523$; NIST $dE/dZ=+1.233\,\mathrm{eV}$ vs DKS $+1.361\,\mathrm{eV}$ | **$\pm 15\%$** |
| $^{171}\mathrm{Yb}^+$ E2 | $\sim 5\text{--}15\%$ | DKS-LDA $-1.373\,\mathrm{eV}$, DHF $-1.412\,\mathrm{eV}$, DHF+PZ $-1.635\,\mathrm{eV}$, GRASP/AMBiT/BO+RPA $-1.461\text{--}-1.501\,\mathrm{eV}$ (secant $70\to 71$: DHF $-2.139$ vs NIST $-2.139\,\mathrm{eV}$) | **$\pm 20\%$** |
| $^{171}\mathrm{Yb}^+$ E3 | $\sim 5\text{--}15\%$ *(no check)* | DKS-LDA $+8.512\,\mathrm{eV}$, $X\alpha$L $+8.235\text{--}10.306\,\mathrm{eV}$, DHF $+9.772\,\mathrm{eV}$, DHF+PZ $+9.834\,\mathrm{eV}$, Kawasaki AMBiT $+8.905\,\mathrm{eV}$, Hur/Door AMBiT $+10.635\,\mathrm{eV}$ (+$\sim 20\%$ core-pol) | **$\pm 30\%$** |
| $^{87}\mathrm{Rb}$ / $^{133}\mathrm{Cs}$ HF | $\sim 5\text{--}15\%$ | $^{87}\mathrm{Rb}$: DKS-LDA $+3.066$, DHF+PZ $+3.315$, DHF $+3.618$; $^{133}\mathrm{Cs}$: DKS-LDA $+3.158$, DHF+PZ $+3.449$, DHF $+3.811$ | **$\pm 25\%$** |
| $^{171}\mathrm{Yb}^+$ $6s$ HF | $\sim 5\text{--}15\%$ | DKS-LDA $+2.062$, DHF+PZ $+2.290$, DHF $+2.375$ | **$\pm 20\%$** |
| B2b $^{171}\mathrm{Yb}^+$ E3–E2 shift | $+1.25\times 10^{-19}$ *(no bar)* | Propagated $\sqrt{(\sigma_{\mathrm{E3}})^2 + (\sigma_{\mathrm{E2}})^2}$: $K_{\mathrm{diff}} = +16.42 \pm 4.30$ | **$(+1.25 \pm 0.33)\times 10^{-19}$** |
| B2b $^{133}\mathrm{Cs}$ HF–$^{87}\mathrm{Sr}$ opt | $+1.63\times 10^{-20}$ *(no bar)* | Propagated cancellation uncertainty: $K_{\mathrm{diff}} = +2.14 \pm 1.34$ | **$(+1.63 \pm 1.01)\times 10^{-20}$** |

---

## Additional Scholarly Improvements
- Updated our characterization of accepted GitHub submission #11957 to reflect its accepted Dec. 29, 2026 revision (which added the Pauli spin-gradient curl term $\nabla(m_e(r)^{-1})\times\mathbf{A}$ and bounded the combined electronic magnetic-moment term loosely in $[0,\eta]$ while keeping its nonrelativistic hydrogen upper bound $1.07\times 10^{-27}$).
- Verified every citation in `## Sources` directly from primary arXiv LaTeX sources / metadata, GitHub API records, or live NIST ASD queries.
