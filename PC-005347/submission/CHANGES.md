# Response to Reviewers' Requests (Issue #12928 — PC-005347)

Each of the three reviewer requests on GitHub issue `#12928` has been verified directly against the primary LaTeX/PDF sources and addressed across `SOLUTION.md` and `verify.py`.

---

## Request 1: Correct the status of $s_2$ (weakly determined, not completely unconstrained) and revise blind-spot numbers and conclusions

### What changed
- **Removed all statements treating $s_2$ as completely unconstrained or elastic-$Nd$-blind** across `## Result`, `## Which open part`, `## Derivation` (Secs. 1–4), `## Verification`, `## Comparison with known results`, and `verify.py` (Secs. 1, 4, 5).
- **Explicitly documented the primary-source distinction from `arXiv:2607.26958`**:
  - The **$T = 3/2$ couplings $(s_{12}, s_{13})$** vanish identically in $A = 3$ ($T = 1/2$) bound states ($^3\mathrm{H}/^3\mathrm{He}$) and elastic $Nd$ scattering in the isospin limit (`arXiv:2607.26958` Table I: $\langle V_{S_{12}}\rangle_{^3\mathrm{H}} = \langle V_{S_{13}}\rangle_{^3\mathrm{H}} = 0$; Table II). The stronger "completely unconstrained" statement is now reserved strictly for $(s_{12}, s_{13})$.
  - The **$T = 1/2, J^P = 1/2^+$ coupling $s_2$** has a **nonzero** triton expectation value $\langle V_{S_2}\rangle_{^3\mathrm{H}} = +0.187\,\mathrm{MeV}$ (`arXiv:2607.26958` Table I, second largest among all 13 spectroscopic operators), and is described accurately as **weakly determined / collinearly redundant** in elastic $Nd$ scattering and largely absorbable into a redefinition of $c_E$ and $s_3$ (`arXiv:2607.26958` Eq. (5) & Sec. III.C: varying $s_2 = \pm 2$ at fixed $E_{^3\mathrm{H}}$ changes $\chi^2/\mathrm{datum}$ by $0.8\%$ while shifting $c_E, s_1, s_3$).
- **Recomputed all primary blind-spot uncertainties and nonlinear saturation spans strictly from the unconstrained $T=3/2$ subspace $(s_{12}, s_{13}) \stackrel{\mathrm{i.i.d.}}{\sim} \mathcal{N}(0, 1^2)$ alone** (`verify.py` Sec. 5a, `SOLUTION.md` `## Result` item 4 & `## Derivation` Sec. 4).
- **Added a separate quantitative analysis of the weakly determined $s_2$ coupling** (`verify.py` Secs. 2 & 5b, `SOLUTION.md` `## Result` item 4 & `## Derivation` Sec. 4):
  - Directly derived the leading N$^2$LO contact $E_{\mathrm{ANM}}^{(c_E)}/A = -\frac{c_E k_f^6}{12\pi^4 F_\pi^4 \Lambda_\chi}(1-\alpha^2) = -5.5536\,c_E (1-\alpha^2)\,\mathrm{MeV}$ at $\rho_0 = 0.16\,\mathrm{fm}^{-3}$ from the 64-dimensional Hartree–Fock trace ($\operatorname{Tr}_{ppp}=\operatorname{Tr}_{nnn}=0$, $\operatorname{Tr}_{ppn}=\operatorname{Tr}_{pnn}=-12$).
  - Quantified both bare fixed-$c_E$ shifts per $\Delta s_2 = +1$ and the first-order triton-constrained $(s_2, c_E)$ collinear mode ($\Delta c_E/\Delta s_2 = +0.187/1.4294 = +0.1308$ using $\langle V_E\rangle_{^3\mathrm{H}} = -1.4294\,\mathrm{MeV}$ on the identical SMS N$^4$LO$^+$ $\Lambda=450\,\mathrm{MeV}$ $^3\mathrm{H}$ wave function in `arXiv:2203.08499` Table I, holding $c_D, s_1, s_3, s_4$ fixed), showing strong $\rho^2\text{--}\rho^{8/3}$ cancellation.

### Old vs. New Numbers (at $\rho_0 = 0.16\,\mathrm{fm}^{-3}$)

| Quantity | Previous (`s_2, s_12, s_13` free) | Revised: Strict $T=3/2$ `(s_12, s_13)` ONLY | Separate $s_2$ (bare fixed-$c_E$ / triton-constrained $(s_2,c_E)$ per $\Delta s_2=+1$) | Combined $1\sigma$ ($T=3/2$ + triton-constrained $s_2\sim\mathcal{N}(0,1)$) |
|---|---|---|---|---|
| $\sigma(E_{\mathrm{SNM}}/A)$ | $\pm 1.480\,\mathrm{MeV}$ | **$\pm 1.403\,\mathrm{MeV}$** | $+0.4705$ / $-0.2560\,\mathrm{MeV}$ ($|\Delta|=0.512\,\mathrm{MeV}$ at $s_2=\pm 2$) | $\pm 1.426\,\mathrm{MeV}$ ($+1.65\%$) |
| $\sigma(K_\infty)$ | $\pm 59.2\,\mathrm{MeV}$ | **$\pm 56.1\,\mathrm{MeV}$** | $+18.82$ / $+5.74\,\mathrm{MeV}$ | — |
| $\sigma(E_{\mathrm{PNM}}/N)$ | $\pm 4.454\,\mathrm{MeV}$ | **$\pm 4.454\,\mathrm{MeV}$** (unchanged, 100% $T=3/2$) | $0$ / $0$ | $\pm 4.454\,\mathrm{MeV}$ |
| $\sigma(E_{\mathrm{sym},2})$ | $\pm 2.875\,\mathrm{MeV}$ | **$\pm 2.806\,\mathrm{MeV}$** | $-0.6274$ / $+0.0992\,\mathrm{MeV}$ ($|\Delta|=0.198\,\mathrm{MeV}$ at $s_2=\pm 2$) | $\pm 2.807\,\mathrm{MeV}$ ($+0.06\%$) |
| $\sigma(L)$ | $\pm 23.00\,\mathrm{MeV}$ | **$\pm 22.45\,\mathrm{MeV}$** | $-5.02$ / $-0.66\,\mathrm{MeV}$ ($|\Delta|=1.32\,\mathrm{MeV}$ at $s_2=\pm 2$) | $\pm 22.45\,\mathrm{MeV}$ |
| $\sigma(K_{\mathrm{sym}})$ | $\pm 115.0\,\mathrm{MeV}$ | **$\pm 112.2\,\mathrm{MeV}$** | $-25.09$ / $-12.02\,\mathrm{MeV}$ | — |
| $\sigma(W_{\mathrm{2N}}^{\mathrm{eff}})$ (SNM / PNM) | $\pm 13.87$ / $\pm 20.80\,\mathrm{MeV}\cdot\mathrm{fm}^5$ | **$\pm 13.87$ / $\pm 20.80\,\mathrm{MeV}\cdot\mathrm{fm}^5$** (unchanged; $S_2$ coeff $\equiv 0$) | $0$ / $0$ | $\pm 13.87$ / $\pm 20.80\,\mathrm{MeV}\cdot\mathrm{fm}^5$ |
| EMN 450 $\pm 1\sigma$ $n_0$ span (width) | $[0.1504, 0.2024]$ ($0.0520 = 2.60\times$ emp) | **$[0.1513, 0.2003]$ ($0.0490\,\mathrm{fm}^{-3} = 2.45\times$ emp)** | — | — |
| EMN 450 $\pm 1\sigma$ $E_0$ span (width) | $[-16.910, -13.227]$ ($3.684 = 4.61\times$ emp) | **$[-16.769, -13.293]$ ($3.476\,\mathrm{MeV} = 4.35\times$ emp)** | — | — |
| EMN 500 $\pm 1\sigma$ $n_0$ span (width) | $[0.1458, 0.2046]$ ($0.0588 = 2.94\times$ emp) | **$[0.1467, 0.2018]$ ($0.0552\,\mathrm{fm}^{-3} = 2.76\times$ emp)** | — | — |
| EMN 500 $\pm 1\sigma$ $E_0$ span (width) | $[-16.290, -12.742]$ ($3.548 = 4.44\times$ emp) | **$[-16.145, -12.803]$ ($3.342\,\mathrm{MeV} = 4.18\times$ emp)** | — | — |

---

## Request 2: State the saturation no-go strictly as conditional on the fixed EMN N$^3$LO 450 and 500 curves

### What changed
- **Explicitly scoped the Coester-slope no-go bound throughout `## Result`, `## Which open part`, `## Derivation` (Sec. 4), `## Verification`, `## Comparison with known results`, and `verify.py` (Sec. 5c)** as **strictly conditional on adding a first-order $\rho^{8/3}$ N$^4$LO contact term on top of the fixed N$^3$LO EMN 450 and 500 SNM curves of `arXiv:2004.07805` (Appendix B Tables III–IV) while keeping the NN interaction, N$^3$LO loops, and $(c_D, c_E)$ unchanged**.
- **Explicitly cited Table I of `arXiv:2004.07805`** confirming that those curves already have $(c_D, c_E)$ fixed to $(0.00, -1.32)$ (N$^3$LO EMN 450) and $(-3.00, -2.22)$ (N$^3$LO EMN 500), calibrated to $^3\mathrm{H}$ and empirical SNM saturation in `arXiv:1710.08220`.
- **Explicitly stated that this conditional bound does not prove that a jointly refitted or complete N$^4$LO Hamiltonian cannot reach empirical saturation**, and **verified this directly in `verify.py` Sec. 5c** by solving the relaxed two-parameter $(\Delta c_E, \epsilon_{\mathrm{N}^4\mathrm{LO}})$ system $\Delta E(n) = \delta_2(n/\rho_0)^2 + \epsilon(n/\rho_0)^{8/3}$ to hit the exact empirical saturation center $(0.1570\,\mathrm{fm}^{-3}, -15.970\,\mathrm{MeV})$:
  - **EMN 450 (fixed-curve conditional no-go vs. relaxed reachability)**: fixed-curve $\min D^2 = 25.54, p \le 0.00235$ (GP-B $p \le 0.00247$) vs. relaxed $\delta_2 = -9.406\,\mathrm{MeV}$ ($\Delta c_E = +1.694$), $\epsilon = +8.090\,\mathrm{MeV}$ $\implies$ exact minimum $(0.1570\,\mathrm{fm}^{-3}, -15.970\,\mathrm{MeV})$, $K_\infty = 382.2\,\mathrm{MeV}$.
  - **EMN 500 (fixed-curve conditional no-go vs. relaxed reachability)**: fixed-curve $\min D^2 = 39.42, p \le 0.00051$ (GP-B $p \le 0.00024$) vs. relaxed $\delta_2 = -10.414\,\mathrm{MeV}$ ($\Delta c_E = +1.875$), $\epsilon = +8.552\,\mathrm{MeV}$ $\implies$ exact minimum $(0.1570\,\mathrm{fm}^{-3}, -15.970\,\mathrm{MeV})$, $K_\infty = 360.2\,\mathrm{MeV}$.

---

## Request 3: Correct the Kaiser reference for the 13-term first-order energies and sign convention

### What changed
- **Replaced every erroneous citation of `arXiv:1810.09412` for the 13-term first-order energies and sign convention** across `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Sources`, `## Comparison with known results`) and `verify.py` (docstring, Secs. 2–4) with **`arXiv:2101.10311`** (N. Kaiser, *Energy per particle of nuclear and neutron matter from subleading chiral three-nucleon interactions*, *Phys. Rev. C* **103**, 054002 (2021), DOI `10.1103/PhysRevC.103.054002`, Sec. 8 & Appendix).
- **Added and directly verified `arXiv:2010.02739`** (N. Kaiser, *Density-dependent nn-potential from subleading chiral three-neutron forces: Long-range terms*, 2020, Sec. 7 Eqs. (60)–(62)), which gives the corrected 13-parameter in-medium potentials $V_{\mathrm{med}}$ in PNM and SNM. In `verify.py` Sec. 4, we expanded our check from the spin-orbit terms alone to a **full $16\times 16$ spin-isospin matrix verification across all 13 operators** against `arXiv:2010.02739` Eq. (62) ($\max\text{ err} = 1.78\times 10^{-15}$) plus exact PNM partial-wave and spin-orbit checks against Eqs. (60)–(61) ($<10^{-12}$).
- **Retained `arXiv:1810.09412`** (N. Kaiser & V. Niessner, *Phys. Rev. C* **98**, 054002 (2018), DOI `10.1103/PhysRevC.98.054002`) strictly in its accurate historical role as the earlier 10-parameter contact $V_{\mathrm{med}}$ paper (Eq. (49), superseded by `arXiv:2010.02739` Sec. 7).

---

## Additional Primary-Source Corrections & Verification Upgrades

During direct inspection of all cited primary LaTeX/PDF sources, we also fixed five secondary inaccuracies from the previous submission:

1. **Subleading $D$-like LECs (`arXiv:2602.12879`)**: Removed the misleading parenthetical grouping of the 6 $T=3/2$ linear combinations of $F_{1,\dots,16}$ alongside unconstrained $A\le 3$ contacts. Direct inspection of `arXiv:2602.12879` shows that all 16 $F_i$ contribute to $T=1/2$ (none is purely $T=3/2$) and can in principle be determined from $Nd$ scattering—making $(S_{12}, S_{13})$ uniquely pure-$T=3/2$ among N$^4$LO contacts.
2. **`arXiv:2607.26958` equation numbering & full Fig. 16 correlation matrix**: Corrected equation numbers from `(2.1)/(2.11)/(2.13)` to `Eq. (1)`, `Eq. (3)`, `Eq. (5)`, `Appendix A Eq. (A.24)`, `Appendix C Eq. (C.1)`, and `Table I`/`Table V`. Added exact propagation of the published $10\times 10$ correlation matrix from Fig. 16 ($\lambda_{\min}=0.0645$) in `verify.py` Secs. 3–4 alongside diagonal quadrature:
   - $E_{\mathrm{SNM}}/A(\rho_0) = +0.1829 \pm 0.5125\,\mathrm{MeV}$ (diag) / $\pm 0.6374\,\mathrm{MeV}$ (Fig. 16 corr);
   - $E_{\mathrm{sym},2}(\rho_0) = -0.4359 \pm 0.3950\,\mathrm{MeV}$ (diag) / $\pm 0.4835\,\mathrm{MeV}$ (Fig. 16 corr) [$L = -3.49 \pm 3.16$ / $\pm 3.87\,\mathrm{MeV}$];
   - $W_{\mathrm{2N}}^{\mathrm{eff,SNM}}(\rho_0) = +18.21 \pm 4.71\,\mathrm{MeV}\cdot\mathrm{fm}^5$ (diag, $3.87\sigma$) / $\pm 3.49\,\mathrm{MeV}\cdot\mathrm{fm}^5$ (Fig. 16 corr, $5.21\sigma$ attractive).
3. **`arXiv:2004.07805` table numbering**: Corrected "Tables 1–2" to `Table I` (for the $(c_D, c_E)$ calibration) and `Appendix B Tables III–IV` (for the tabulated SNM/PNM EOS).
4. **Bibliography hygiene (`## Sources`)**: Removed 5 uncited entries from the previous `## Sources` list (`2606.26926`, `2512.14117`, `2510.08362`, `2401.06675`, `2607.14458`), added `2101.10311` and `2010.02739`, and verified all 30 arXiv titles, journal references, and publisher DOIs directly against arXiv metadata (fixing approximate titles on `2509.24671`, `2512.20454`, `2601.08199`, `2602.22030` and adding exact APS DOIs for 2026 publications).
5. **Deterministic execution (`verify.py`)**: Set `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS`, `MKL_NUM_THREADS`, and `NUMEXPR_NUM_THREADS` to `"1"` before importing `numpy`/`scipy`; verified from `/tmp` under `python3 -I -B -W error verify.py` with zero warnings and exit code `0`.
