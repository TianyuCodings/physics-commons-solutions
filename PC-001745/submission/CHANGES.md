# Revision Summary (`CHANGES.md`) for PC-001745 (Issue #11898)

This revision addresses every one of the three numbered reviewer requests on issue #11898, plus one additional audit fix uncovered while re-checking `arXiv:2602.24185` directly. All revised numbers are computed directly in `/workspace/submission/PC-001745/verify.py` (runtime `50.70 s`, exit code `0`, `-W error::RuntimeWarning`).

---

## Response to Reviewer Request 1
> *Revise the headline escape fraction of 0.156% and its range (which rested on a single-event 28 deg cone from arXiv:2602.24185 — which also reports 40 deg under a different distance scaling — and on the largest 2.5 h transport factor 2.31, while 0.04–0.5% was not computed in `verify.py` and did not cover 45 deg or fitted 59.2 deg); compute the range in code over the cone widths and over transport factors matched to the energies and event-duration integration of Wang et al. (2021); and state that the ratio is relative to electrons inferred from hard X-rays rather than a measured accelerated number.*

### Exact Changes Made
1. **Withdrew the single-point `0.156%` headline and uncomputed `0.04%–0.5%` range.** Replaced them with a code-computed, Wang et al. (2021)-matched matrix in `verify.py` (`Pillar 2B`).
2. **Matched transport factors to Wang et al. (2021)'s actual energies and event-duration integration:**
   - Replaced the previous single-point $120\,\text{keV}$, $2.5\,\text{h}$ post-injection factor (`2.31x`) with energy-independent Strang-split $S^2$ path-length MC (`N = 8,000`, `r_out = 30 AU`, `tau_cut = 70 AU`) + exact PDE (`T_dur = inf`), evaluating **post-onset** event durations $T_{\rm dur} \in \{1.0, 2.5, 4.0, 6.0, 12.0, \infty\}\,\text{h}$ across $\lambda_\parallel \in \{0.12, 0.20, 0.30, 0.50, 1.00\}\,\text{AU}$.
   - Computed **per-event spectrum-weighted transport bias** $\mathcal{B}_{{\rm anti}, i}(1\,\text{AU}; T_{\rm dur}, \lambda_\parallel)$ via 12-point Gauss–Legendre integration over each of Wang et al. (2021)'s 13 disk events' exact power-law spectra above $E_{b,i} \in [46, 108]\,\text{keV}$ (median $62\,\text{keV}$, number-weighted median energy $E_{50} = 72.6\,\text{keV}$) AND over Wang et al. (2021)'s directly tabulated $>50\,\text{keV}$ band.
   - Across the core Wang et al. (2021) impulsive event-duration regime ($T_{\rm dur} \in [2.5, 6.0]\,\text{h}$, $\lambda_\parallel \in [0.20, 1.00]\,\text{AU}$, capturing $\text{Net} = 62\%\text{--}99\%$ of net escaping electrons), the spectrum-weighted bias is $\mathcal{B}_{\rm anti}(>E_b, 1\,\text{AU}) = 1.81\text{--}3.89\times$ ($1.42\text{--}13.77\times$ over the full physically-complete $\text{Net}\ge 0.60$ envelope spanning $1\,\text{h}$ weak-scattering bursts at $\lambda_\parallel \ge 0.50\,\text{AU}$ through asymptotic full decay $T_{\rm dur}\to\infty$ at $\lambda_\parallel \in [0.12, 1.00]\,\text{AU}$).
3. **Computed the complete cone-width $\times$ transport-factor envelope directly in `verify.py` (10 cone parameterizations, including exact spherical Gaussian solid angles and dynamically using Pillar 3's fitted `FWHM_2D = 59.2 deg`):**
   - **Wang et al. (2021) native $45^\circ$ spherical cap ($\Omega = 0.4783\,\text{sr}$)**: disk median $N_{\rm first}(>E_b, 2.5\,R_\odot)/N_{\rm HPE}(>E_b) = \mathbf{0.165\%\text{--}0.353\%}$ (core $2.5\text{--}6\,\text{h}, 0.20\text{--}1.00\,\text{AU}$; reference $\lambda_\parallel=0.30\,\text{AU}, 4\,\text{h}$: median $0.221\%$, geom. mean $0.286\%$, event-to-event IQR $[0.116\%, 0.923\%]$); full envelope $\mathbf{0.046\%\text{--}0.453\%}$.
   - **Selected wider and narrower cones computed in `verify.py`**:
     - $28^\circ$ cap (`arXiv:2602.24185` $d^{-2}$ as cap): $0.064\%\text{--}0.138\%$ (core) / $0.018\%\text{--}0.177\%$ (full)
     - $30^\circ$ cap (Krucker+07 / Dresing+21): $0.074\%\text{--}0.158\%$ (core) / $0.021\%\text{--}0.203\%$ (full)
     - $26^\circ\times 29^\circ$ 2D Gaussian (Warmuth+25 CoSEE-Cat): $0.088\%\text{--}0.189\%$ (core) / $0.025\%\text{--}0.243\%$ (full)
     - $28^\circ$ 2D Gaussian (`arXiv:2602.24185` $d^{-2}$): $0.092\%\text{--}0.197\%$ (core) / $0.026\%\text{--}0.252\%$ (full)
     - $40^\circ$ cap / $40^\circ$ 2D Gaussian (`arXiv:2602.24185` $d^{-3}$, Wang+25): $0.130\%\text{--}0.280\%$ / $0.185\%\text{--}0.396\%$ (core); $0.037\%\text{--}0.359\%$ / $0.052\%\text{--}0.508\%$ (full)
     - $45^\circ$ 2D Gaussian: $0.232\%\text{--}0.497\%$ (core) / $0.065\%\text{--}0.638\%$ (full)
     - $59.2^\circ$ cap / $59.2^\circ$ 2D Gaussian (CoSEE-Cat multivariate fit): $0.282\%\text{--}0.604\%$ / $0.390\%\text{--}0.836\%$ (core); $0.079\%\text{--}0.775\%$ / $0.110\%\text{--}1.073\%$ (full)
   - **Overall code-computed systematic envelope across ALL cones ($28^\circ$ cap to $59.2^\circ$ 2D Gaussian)**:
     - Above-break $>E_b$: **$\mathbf{0.064\%\text{--}0.836\%}$** (core; $0.088\%\text{--}0.836\%$ Gaussian cones) and **$\mathbf{0.018\%\text{--}1.073\%}$** (full $\text{Net}\ge 0.60$; $0.025\%\text{--}1.073\%$ Gaussian cones), explicitly asserted in `verify.py` to cover $45^\circ$ cap, $45^\circ$ Gaussian, and fitted $59.2^\circ$ Gaussian.
     - Directly tabulated $>50\,\text{keV}$ disk band (raw median $0.394\%$): **$\mathbf{0.041\%\text{--}0.523\%}$** (core) and **$\mathbf{0.011\%\text{--}0.690\%}$** (full).
4. **Explicitly reframed the denominator as thick-target HXR-inferred interacting electrons ($N_{\rm HPE}$), NOT measured total accelerated electrons ($N_{\rm acc}$):** Changed notation throughout `SOLUTION.md` and `verify.py` from $f_{\rm esc}^{\rm first}$ to $N_{\rm first}(>E_b, 2.5\,R_\odot)/N_{\rm HPE}(>E_b)$, and stated prominently in `Result`, `Which open part`, `Derivation`, and `Comparison with known results` that empirical catalog ratios are relative to thick-target HXR-inferred $N_{\rm HPE}$ rather than a directly measured coronal $N_{\rm acc}$.
5. **Additional primary-source audit fix for Wang et al. (2026, `arXiv:2602.24185`):** Corrected a stale string in the previous `verify.py`/`SOLUTION.md` that referenced `"text 0.68e32"` and `"Fig 6a"`/`"C6.5"`. Re-checking `arXiv:2602.24185` PDF directly confirmed Table 1 reports $N^{\rm SEE}(>120\,\text{keV}) = 1.0 \pm 0.3 \times 10^{32}$ ($0.97\%$ of $N^{\rm HXR}$, flare C6.6 in text / C6.5 in CoSEE-Cat, Fig. 12a/b), and `verify.py` now reproduces $0.97\times 10^{32}$ under $d^{-2}$ + $28^\circ$ Gaussian and $1.19\times 10^{32}$ under $d^{-3}$ + $40^\circ$ Gaussian — both directly matching their published $1.0 \pm 0.3 \times 10^{32}$.

---

## Response to Reviewer Request 2
> *Withdraw or restrict the statement that early anisotropy is non-decreasing with radius, and the agreement with CoSEE-Cat drawn from it, because your own table gives 2.08, 1.79, 1.76 at $\lambda_\parallel = 1.0\,\text{AU}$ and 1.39, 1.33, 1.42 at $0.50\,\text{AU}$ for $0.35, 0.637, 1.0\,\text{AU}$.*

### Exact Changes Made
1. **Completely withdrew both claims** across `Result`, `Derivation`, `Verification`, and `Comparison with known results`:
   - Withdrew the statement that early anisotropy is non-decreasing with radius.
   - Withdrew the claim that this FTE result agrees with or explains CoSEE-Cat DR1's radial rank invariance ($\rho = -0.002, p = 0.984$).
2. **Replaced with exact regime- and window-dependent FTE diagnostics in `verify.py` (`Pillar 1d`) and `SOLUTION.md`:**
   - Evaluated $A_{1,\rm early}(r)$ at $r = (0.35, 0.637, 1.0)\,\text{AU}$ ($N=8{,}000$) for both $E = 44\,\text{keV}$ (CoSEE-Cat EPT default channel) and $E = 50\,\text{keV}$ in both a fixed $20\,\text{min}$ post-onset window and a transit-time-scaled $[t_0, 1.5\,t_0]$ window:
     - Fixed $20\,\text{min}$: rises with $r$ only for $\lambda_\parallel \le 0.30\,\text{AU}$ (fixed-clock filtering relative to shorter $t_0(0.35\,\text{AU})$), is **non-monotonic** at $\lambda_\parallel = 0.50\,\text{AU}$ ($1.40, 1.33, 1.59$ at $44\,\text{keV}$; $1.38, 1.30, 1.56$ at $50\,\text{keV}$), and **decreases** from $0.35\,\text{AU}$ outward at $\lambda_\parallel = 1.00\,\text{AU}$ ($2.09, 1.70, 1.75$ at $44\,\text{keV}$; $2.08, 1.68, 1.73$ at $50\,\text{keV}$).
     - Transit-time-scaled $[t_0, 1.5\,t_0]$: monotonically decreases at $\lambda_\parallel = 1.00\,\text{AU}$ ($2.31 \to 2.03 \to 1.96$).
   - Added explicit assertions in `verify.py` verifying the radial decrease at $\lambda_\parallel = 1.00\,\text{AU}$ and non-monotonicity at $\lambda_\parallel = 0.50\,\text{AU}$.
3. **Restricted the CoSEE-Cat DR1 anisotropy result (`Pillar 3b`) to a purely empirical catalog statistic:** Reported the 3-tier categorical (`small/medium/large`, Warmuth et al. 2025) radial bin breakdown (`large` fraction $72.0\%$ at $<0.5\,\text{AU}$, $43.8\%$ at $0.5\text{--}0.75\,\text{AU}$, $62.3\%$ at $\ge 0.75\,\text{AU}$; Spearman $\rho = -0.002, p = 0.984, N=167$) without claiming validation of a non-decreasing FTE law.

---

## Response to Reviewer Request 3
> *Cite Chollet, Giacalone and Mewaldt (2010, `doi:10.1029/2009JA014877`), which already accounted for multiple crossings of 1 AU when inferring source content (for ions), and narrow the description of this correction as previously uncorrected to what is new in your electron calculation.*

### Exact Changes Made
1. **Added full citation and discussion of Chollet, Giacalone & Mewaldt (2010, JGR Space Physics 115, A06101, `doi:10.1029/2009JA014877`)** (together with Emslie et al. 2012, ApJ 759, 71, `doi:10.1088/0004-637X/759/1/71`, which adopts their ion crossing + adiabatic-cooling corrections, plus earlier ion references Emslie et al. 2004; Mewaldt et al. 2008b) in `Result`, `Which open part`, `Derivation`, `Sources`, and `Comparison with known results`.
2. **Removed the broad "previously uncorrected" claim** for multiple crossings in general SEP transport.
3. **Explicitly narrowed and quantified what is new for focused-transport flare electrons (`Pillar 1f` in `verify.py` and Sec. 1 of `SOLUTION.md`):**
   - Quantified the electron vs. ion adiabatic cooling contrast at $1\,\text{AU}$ ($\lambda_\parallel = 0.20\,\text{AU}$): for $30\text{--}120\,\text{keV}$ electrons, $V_{\rm sw}/v = 2.27\text{--}4.06\times 10^{-3}$ gives $|\Delta E/E| = 0.32\%\text{--}0.61\%$ (ballistic) and $\sim 4.4\%\text{--}8.5\%$ (diffusive), whereas $0.1\text{--}10\,\text{MeV}$ protons have $V_{\rm sw}/v = 0.92\text{--}9.14\times 10^{-2}$ and diffusive $|\Delta E/E| \sim 19.7\%\text{--}196.3\%$. Consequently, the multiple-crossing/adiabatic-cooling compensation demonstrated by Chollet et al. (2010) for ions does **not** occur for $30\text{--}120\,\text{keV}$ flare electrons.
   - Precisely delineated the new electron-specific elements: (a) exact Liouville-conservative time-integrated FTE operator with Parker-spiral obliquity $\cos\psi(r)$ across $0.35\text{--}1.0\,\text{AU}$; (b) explicit coronal return-loss bounds $P_{\rm loss}(2.5\,R_\odot, \lambda_\parallel, R_m)$ connecting directly to the first-crossing numerator $N_{\rm first}(2.5\,R_\odot)$; (c) post-onset finite impulsive event-duration factors ($1\text{--}12\,\text{h}$) spectrum-weighted to Wang et al. (2021); and (d) application to the HXR–SEE electron escape-fraction catalogs, where multiple-crossing and $\cos\psi$ corrections had not previously been applied.
