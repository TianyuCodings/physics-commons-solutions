# Changes Made in Response to Reviewer Feedback on Issue #12615 (PC-000540)

This revision addresses all three numbered reviewer requests on Issue `#12615` completely and quantitatively across `SOLUTION.md` and `verify.py`.

---

## Request 1: Correct the analytic DMA crossover statement in Theorem 4 (and summary and `verify.py`)

> *Reviewer request:* "Please correct the analytic DMA statement in Theorem 4 (and the summary and verify.py output): with a much faster surface layer the arithmetic step model itself reaches $\tau_{\rm film}/\tau_0 = e^{-1}$ at $h = 3.164\,h_t$ (not $2h_t$), while your parallel-laminate formula becomes surface-dominated only once the surface fraction reaches $e^{-1}$ (not $1 - e^{-1}$), that is at $h \approx 5.44\,h_t$, so please state which crossover you compare and recompute the quoted $1.582\times$ bias."

### Root cause in the previous submission
The previous submission made two algebraic conflations in Theorem 4 (and in `Result` item 4 and `verify.py` line 516):
1. It compared the **surface-domination kink** ($f_s = 1 \iff h = 2h_t^{\rm nano}$) of the arithmetic step model against the wrong intermediate-plateau threshold $f_s = 1 - e^{-1}$ ($h = 3.164\,h_t^{\rm nano}$) for the parallel-laminate formula, quoting $3.164 / 2 = 1.582\times$.
2. On the intermediate plateau $1/\tau_0 \ll \dot\gamma \ll 1/\tau_{\rm surf}$ of $E_{\rm film}(\dot\gamma)/E_{\max} = 1 - R_{\rm film}(\dot\gamma)$ with $R_{\rm film}(\dot\gamma) = f_s e^{-(\dot\gamma\tau_{\rm surf})^{\beta_0}} + (1-f_s)e^{-(\dot\gamma\tau_0)^{\beta_0}}$, the residual fraction is $R_{\rm film} \approx f_s$ (not $1 - f_s$). Therefore $R_{\rm film} = e^{-1}$ enters the surface-dominated regime at $f_s = e^{-1} = 0.3679$ ($h = 2e\,h_t^{\rm nano} = 5.437\,h_t^{\rm nano}$), while the arithmetic step model $\tau_{\rm film}^{\rm arith}/\tau_0 = 1 - f_s$ itself reaches $\tau_{\rm film}/\tau_0 = e^{-1}$ at $f_s = 1 - e^{-1} = 0.6321$ ($h = \frac{2}{1-e^{-1}}h_t^{\rm nano} = 3.164\,h_t^{\rm nano}$).

### Exact changes made (`SOLUTION.md` Result #4, Derivation §5 Part 4A, Verification §4; `verify.py` Section `[5]`)
- **Removed** the erroneous $1.582\times$ figure and $f_s = 1 - e^{-1}$ parallel-laminate claim everywhere across `SOLUTION.md` and `verify.py`.
- **Derived and verified all three like-for-like matched-crossover comparisons** ($r_{s0} \equiv \tau_{\rm surf}/\tau_0 \to 0$, and also closed-form finite-$r_{s0}$ formulas):

| Crossover Definition | Old (Erroneous) | New Arithmetic Step ($h/h_t^{\rm nano}$) | New Parallel Laminate ($h/h_t^{\rm nano}$) | New Bias Ratio ($h^{\rm lam}/h^{\rm arith}$) |
|---|---:|---:|---:|---:|
| Surface-domination kink ($\tau_{\rm film}/\tau_0 \to 0$, any $\beta_0>0$) | $2.000$ vs. $3.164$ ($1.582\times$) | $2.000$ ($f_s = 1$) | $5.437$ ($f_s = e^{-1}$) | **$2.718\times$** ($= e$) |
| Matched equal-$e^{-1}$ crossover ($\tau_{\rm film}/\tau_0 = e^{-1}$, $\beta_0=1.0$) | — | $3.164$ ($f_s = 1-e^{-1}$) | $6.188$ ($f_s = 0.3232$) | **$1.956\times$** |
| Matched equal-$e^{-1}$ crossover ($\tau_{\rm film}/\tau_0 = e^{-1}$, $\beta_0=0.7$) | — | $3.164$ ($f_s = 1-e^{-1}$) | $7.394$ ($f_s = 0.2705$) | **$2.337\times$** |
| Thick-film asymptotic slope ($f_s \to 0$, $\beta_0=1.0$ / $0.7$) | — | $1 - f_s$ | $1 - \frac{e-1}{\beta_0}f_s$ | **$1.718\times$ / $2.455\times$** |

- **Finite-$r_{s0}$ reconciliation with Zenodo `Fig. 1a` and `Fig. 1b` fits:** Using the exact finite-$r_{s0}$ equal-$e^{-1}$ formula $f_s^{\rm lam}(\beta_0, r_{s0}) = \frac{e^{-1} - e^{-e^{\beta_0}}}{e^{-(e r_{s0})^{\beta_0}} - e^{-e^{\beta_0}}}$ vs. $f_s^{\rm arith} = \frac{1-e^{-1}}{1-r_{s0}}$, the analytic bias ratios match the full nonlinear `Fig. 1b` parallel-laminate fits across both $\beta_0=1.0$ and $\beta_0=0.7$:
  - PS+4%DOP ($r_{s0}=0.0145$): fit $1.99\times$ vs. analytic $1.90\times$ ($\beta_0=1.0$); fit $2.11\times$ vs. analytic $2.10\times$ ($\beta_0=0.7$).
  - PC ($r_{s0}=0.0278$): fit $1.91\times$ vs. analytic $1.85\times$ ($\beta_0=1.0$); fit $1.98\times$ vs. analytic $1.98\times$ ($\beta_0=0.7$).
  - PVC ($r_{s0}=0.0604$): fit $1.69\times$ vs. analytic $1.74\times$ ($\beta_0=1.0$); fit $1.71\times$ vs. analytic $1.78\times$ ($\beta_0=0.7$).
  - Global `Fig. 1a` PVC fit ($N=33$, $h_t^{\rm nano}=19.65\pm 2.91\text{ nm}, \beta_0=1.18\pm 0.31, r_{s0}=0.0666$): empirical ratio $29.8/19.65 = 1.52\times$ is cleanly bracketed by the large-$h$ slope ratio $(e-1)/1.18 = 1.46\times$ and the finite-$r_{s0}$ equal-$e^{-1}$ ratio $1.72\times$.

---

## Request 2: Address Nie *et al.* Supplementary Fig. 8g control before claiming to "refute" Fig. 6b

> *Reviewer request:* "Before claiming to refute the shear-excitation reading of Nie et al. Fig. 6b, please address their reported control (Supplementary Fig. 8g: $L_x$ and $L_y$ doubled and $L_z$ halved gave consistent results): your formula predicts that $\sigma_{\rm COM}$ at the free surface should then fall to about 0.35 of its original value at the same temperature and lag time, so show quantitatively that their control agrees with this, or else weaken 'refutes' to a proposed alternative explanation."

### Direct inspection of primary sources (`nie2026_MOESM1.pdf` p. 12 and `nie2026_MOESM2.pdf` p. 11)
We downloaded and directly inspected both Nie *et al.*'s Supplementary Information (`41467_2026_76344_MOESM1_ESM.pdf`, p. 12, Supplementary Fig. 8g) and Peer Review File (`41467_2026_76344_MOESM2_ESM.pdf`, p. 11, Reviewer #2 Comment 2.4 & Response 2.4 / Fig. R5):
- In response to Reviewer #2's concern about the extreme aspect ratio of the slender column ($9\times 9\times 250\text{ nm}^3$, $L_z/L_x = 27.8$), Nie *et al.* simulated a wider, shorter column ($18\times 18\times 125\text{ nm}^3$, $L_z/L_x = 6.94$).
- However, Supplementary Fig. 8g reports **only a single-trajectory uncalibrated side-view atomic-position snapshot at $t = 16\text{ ns}$** (analogous to Fig. 6a, with no scale bar, no reference box, no ensemble average, and no published numerical $\sigma_{\rm COM}(z, 2.4\text{ ns})$ profile in either the SI or Zenodo workbook).

### Exact changes made (`SOLUTION.md` Result #4, Which open part, Derivation §5 Part 4B, Verification §4, Sources #2, Comparison; `verify.py` Section `[5]`)
- **Weakened "refutes" everywhere** to a **proposed equilibrium-FDT alternative explanation** for `Fig. 6b/6c` (zero occurrences of "refute/refutes/refuted" remain in `SOLUTION.md` or `verify.py`).
- **Derived and verified the Supplementary Fig. 8g scaling predictions** in Theorem 4B and `verify.py` (showing from first principles that lateral COM averaging projects strictly onto $\mathbf{q}_\perp = \mathbf{0}$, clamped-free modes $k_n = (2n-1)\pi/(2L_z)$ sum analytically to $L_z - z$, and finite slab thickness $\Delta z$ contributes $< 0.2\%$):
  - Overdamped viscoelastic limit: $\sigma_{\rm COM}(0, 2.4\text{ ns}) \propto \sqrt{L_z/A}$ scales by $1/(2\sqrt{2}) = \mathbf{0.3536}$ (predicting $2.16 \to 0.76\text{ nm}$ for PMMA, $2.74 \to 0.97\text{ nm}$ for PS, and $3.49 \to 1.24\text{ nm}$ for PVC; retaining finite inertia for a purely viscous melt at $\eta_{\rm eff}=18.7\text{--}59.7\text{ mPa}\cdot\text{s}$ moderates this slightly to $0.380\text{--}0.444\times$, still $>2\times$ reduction);
  - $\sigma_{\rm COM}(0)/L_x$ scales by $1/(4\sqrt{2}) = \mathbf{0.1768}$;
  - visual column shear tilt angle $\gamma_{\rm tilt} \equiv \sigma_{\rm COM}(0)/L_z \propto (A L_z)^{-1/2}$ scales by only $1/\sqrt{2} = \mathbf{0.7071}$.
- **Explicitly explained** why an uncalibrated single-trajectory snapshot cannot test the $0.354\times$ FDT scaling (a $0.707\times$ change in average tilt angle lies within $\mathcal{O}(1)$ single-trajectory thermal variance while preserving the ordering $\text{PMMA} < \text{PS} < \text{PVC}$), and framed ensemble-averaged $\sigma_{\rm COM}(z, 2.4\text{ ns})$ vs. cross-sectional area $A$ as a clean falsifiable test discriminating the two hypotheses.

---

## Request 3: Complete missing mechanical DMA & true neutron-scattering timescale calculations in `verify.py`, and narrow the part (A) claim

> *Reviewer request:* "Please narrow the claim that part (A) is resolved, or complete the missing calculations: verify.py applies no mechanical (DMA) probe to your ECNLE film profile, and the 'neutron-scattering' $T_g$ is evaluated at a 100 s relaxation time rather than at neutron-scattering time scales."

### We did BOTH: completed both missing calculations rigorously in `verify.py` AND narrowed the part (A) claim honestly

1. **Mechanical (DMA) probe applied directly to supported-film ECNLE PS $\tau_\alpha(z, T)$ (`verify.py` Sections `[2]`, `[3]`, `[6]`; `SOLUTION.md` Theorem 2C, Verification §2):**
   - Implemented `probe_dma(T_asc, lt_mat, omega_dma=2*pi, rho_E, beta_m)` evaluating parallel-laminate complex modulus $E_{\rm film}^*(\omega, T)/E_g = \langle \rho_E + (1-\rho_E)\frac{(i\omega\tau)^{\beta_m}}{1+(i\omega\tau)^{\beta_m}}\rangle_H$ at $f = 1\text{ Hz}$ ($\omega_{\rm DMA} = 2\pi\text{ rad/s}$) to obtain the **loss modulus peak** $T_{E''}$, the **loss tangent peak** $T_{\tan\delta}$ (for both entangled linear melts $\rho_E = 10^{-3}$ and densely crosslinked networks $\rho_E = 10^{-1}$), and the **Nie-type strain-rate modulus crossover** $T_{\rm Nie}$ at $\dot\gamma = 2\pi\text{ s}^{-1}$.
   - Proved **Theorem 2C**: in an equal-modulus, equal-shape, temperature-independent two-phase parallel-laminate (Voigt) viscoelastic film with any shared causal relaxation shape function $\psi$ (Debye, Cole–Cole, Havriliak–Negami, or KWW), $E''$ switches to a slow substrate layer at $\phi_{E''}^* = 1/2$, whereas $\tan\delta = E''/E'$ switches discontinuously at the **shape-invariant threshold** $\phi_{\tan\delta}^* = \frac{\sqrt{\rho_E}}{1+\sqrt{\rho_E}}$ ($0.0307$ at $\rho_E=10^{-3}$ vs. $0.2403$ at $\rho_E=10^{-1}$) across both isothermal frequency sweeps and fixed-frequency temperature sweeps with arbitrary distinct activation energies ($m_s \neq m_b$). Verified peak-height equality ($1.00000$ for Cole–Cole $\beta_m\in\{1.0, 0.7\}$; $0.99963\text{--}0.99977$ for Havriliak–Negami $\alpha_{\rm HN}=0.7, \gamma_{\rm HN}=0.5$) and explicitly quantified hypothesis-breaking sensitivities (entropic $E_r(T)\propto T$: $0.0348$; unequal broadening $\beta_s=0.5, \beta_b=1.0$: $0.2221$; stiffer adsorbed layer $E_{g,s}/E_{g,b}=2$: $0.0154$).
   - Direct ECNLE PS result ($H = 12d, \kappa = 1.0$, $h_{\rm ads}=0$): $\Delta T_{E''}(1\text{ Hz}) = -8.06\text{ K}$ and $\Delta T_{\rm Nie}(1\text{ Hz}) = -13.61\text{ K}$ remain negative, whereas linear-melt $\Delta T_{\tan\delta}(1\text{ Hz}, \rho_E=10^{-3})$ jumps to **$+86.03\text{ K}$** (already $+17.83\text{ K}$ at $\kappa=0.60$), and raising the rubbery-modulus floor to crosslinked $\rho_E = 10^{-1}$ flips $\Delta T_{\tan\delta}(1\text{ Hz})$ back to **$-8.28\text{ K}$** on the same $\tau_\alpha(z, T)$ profile.

2. **True neutron-scattering timescales ($10\text{ ns}$ NSE, $1\text{ ns}$ backscattering QENS, $100\text{ ps}$ ToF-QENS) applied directly to supported-film ECNLE PS (`verify.py` Sections `[1]`, `[2]`, `[6]`; `SOLUTION.md` Theorem 3, Verification §1–2):**
   - Extended the unified PS temperature grid to $330.58\text{--}690.58\text{ K}$ (avoiding any upper-boundary clipping up to $100\text{ ps}$ QENS and substrate-pinned $\tan\delta$ peaks).
   - Quantified timescale contrast compression in bulk/film ECNLE PS: moving from $100\text{ s}$ ($T_{\rm bulk}=425.58\text{ K}$) to $10\text{ ns}$ ($493.98\text{ K}$), $1\text{ ns}$ ($509.02\text{ K}$), and $100\text{ ps}$ ($529.07\text{ K}$) drops $F_e/(F_B+F_e)$ from $0.62 \to 0.38 \to 0.33 \to 0.27$ and compresses free-surface contrast from $11.98 \to 3.73 \to 2.82 \to 1.89\text{ decades}$.
   - Direct ECNLE PS result ($H = 12d, \kappa = 1.0, h_{\rm ads}=0$): slow $F_s(100\text{ s})$ remains negative (**$-3.19\text{ K}$**), whereas **true neutron-scattering probes flip positive**: **$+0.19\text{ K}$** ($10\text{ ns}$ NSE), **$+1.01\text{ K}$** ($1\text{ ns}$ QENS), and **$+2.20\text{ K}$** ($100\text{ ps}$ ToF-QENS)—directly connecting to Soles *et al.* (2002) and Inoue *et al.* (2009) cited in Zhang–Douglas–Starr (2018).
   - Extended the irreversible-adsorption calculation ($H = 16d, \kappa = 0.42, h_{\rm ads} = 0 \to 9d$) to all five probe classes simultaneously and proved **Theorem 5** ($\phi_{\tan\delta}^* < \phi_{\rm BDS}^* < e^{-1} < \phi_{E''}^* < \phi_{\rm Nie}^* = 1-e^{-1} < 1$), revealing a **4-stage switching cascade** while windowed ellipsometry and dead-dipole BDS stay negative throughout.

3. **Narrowed the claim on part (A) (`SOLUTION.md` `## Which open part`):**
   - Replaced *"resolves part (A) at the level of probe-operator physics and force-level ECNLE + TNM modeling"* with *"addresses part (A) at the level of linear-response probe-operator physics coupled to coarse-grained Percus–Yevick supported-film ECNLE + TNM modeling across all five probe classes"*.
   - Explicitly enumerated remaining open gaps within part (A): atomistic MD validation, explicit chain connectivity and branched/star/crosslinked conformational physics beyond $G_x$ and $\rho_E$, finite-$q$ dependence of incoherent scattering beyond a single $\tau_\alpha(z, T)$, and direct multi-probe experiments spanning all five modalities on identical films.

4. **Additional technical & cleanliness fixes caught during internal audit:**
   - Fixed the ECNLE jump-distance coupling scaling in `SOLUTION.md` §1 and `verify.py` from $\lambda^2$ to $\lambda^4$ ($\Delta r \to \lambda\Delta r \implies \Delta r_{\rm eff}\propto \lambda^2 \implies F_e \propto \lambda^4$ per Phan & Schweizer `arXiv:1906.07665` pp. 2–4), bringing bulk calibration into close agreement with their published values (PIB $T_g = 216.81\text{ K}, m = 52.0$; PS $T_g = 425.58\text{ K}, m = 108.1$; PC $T_g = 423.94\text{ K}, m = 140.3$).
   - Replaced the 3-point quadratic barrier-curvature stencil in `extract_cage_params` with a smooth 5-point quartic fit + Newton refinement, eliminating a $3.4\%$ $K_B$ grid-hopping jump and reducing bulk-grid interpolation discrepancies to $< 10^{-4}\text{ K}$ across all timescales.
   - Fixed the cooling-direction sign in the written TNM ODE of Theorem 1 ($\frac{dT_f}{dT} = \frac{T_f - T}{q\tau_\alpha} > 0$, matching `verify.py`), normalized Theorem 3 consistently for general $\theta\in(0,1)$ (verified at $\theta=0.20$ as well as $e^{-1}$), restored missing `Theorem 5` in `## Derivation`, made Step (ii) of the Theorem 6 inversion use recovered $\phi_{\rm rec}$ sequentially, and added missing 5th author H. Miyaji to Source #9 (`cond-mat/0105179`).
   - Removed 5 downloaded-but-uncited entries from `## Sources` (`salez2015`, `karimi2023`, `ma2026`, `zhai2024`, `hsu2023`), added direct URLs to Nie *et al.*'s Supplementary Information (`MOESM1`) and Peer Review File (`MOESM2`), and added single-thread BLAS/OMP defaults plus 3-point parabolic peak refinement in `verify.py`.

---

## Round 3 Scientific Strengthenings (`verify.py` & `SOLUTION.md`)

Additive quantitative strengthenings executed without altering any previously verified assertions or narrowing commitments:

1. **Multi-Polymer Fragility × Five-Probe Divergence Sweep (`verify.py` Section `[2B]`; `SOLUTION.md` Result #5, §6, Verification §2B, Comparison):**
   - Extended the full five-probe evaluation (clamped/wide ellipsometry, calorimetry, live/dead series BDS, 1 Hz DMA $E''$, $\tan\delta$ at $\rho_E=10^{-3}, 10^{-1}$, Nie strain-rate $E(\dot\gamma)$, slow $F_s(100\text{ s})$, and true neutron-scattering $10\text{ ns}$ NSE / $1\text{ ns}$ QENS / $100\text{ ps}$ ToF-QENS) from PS alone to all three Phan–Schweizer (2019) chemistries—**PIB** ($m=52.0, F_e/(F_B+F_e)=0.23$), **PS** ($m=108.1, 0.62$), and **PC** ($m=140.3, 0.75$)—at matched $H=12d$ and $\kappa \in \{0.00, 0.42, 1.00\}$.
   - Verified both monotonic fragility amplifications at $\kappa=1.0$ (interfacial dynamic span $24.28 < 40.24 < 58.90\text{ dec}$; strongly slowed substrate fraction $\phi(\tau>10^2\tau_{\rm bulk}) = 0.219 < 0.250 < 0.281$; substrate kinetic cloaking $W_{\rm sub} = 0.598 > 0.272 > 0.208$; linear-melt $\Delta T_{\tan\delta}(10^{-3}) = +56.68 < +86.03 < +91.07\text{ K}$; total five-probe spread $64.53 < 99.84 < 104.22\text{ K}$, and monotonic across PIB $<$ PS $<$ PC at all three $\kappa$), **fragility-triggered positive bifurcation** of both live BDS ($+86.70\text{ K}$ vs. dead $-7.13\text{ K}$) and crosslinked $\tan\delta(\rho_E=10^{-1})$ ($+91.24\text{ K}$) in fragile PC at $h_{\rm ads}=0$, AND **fragility-compensation counter-trends** ($\Delta T_g/T_g\approx \Delta\log_{10}\tau/m$ keeping $\Delta T_g^{\rm ellip}/T_{g,\rm bulk} \in [-3.62\%, -2.98\%]$ and yielding larger positive $1\text{ ns}$ QENS shifts in strong PIB $+3.16\text{ K}$ [$F_e/(F_B+F_e)=0.05$] than fragile PC $+0.20\text{ K}$ [$0.52$]).
   - Verified Theorem 3 pointwise relaxation-time sandwich ($\tau_{\rm harm}\le \tau_{\rm app}^{F_s}\le \tau_{\rm arith}$) at both $T_{g,\rm bulk}$ and $T_{\rm QENS}(1\text{ ns})$ across PIB, PS, and PC.

2. **Three-Decade Cooling-Rate Kinetic Cloaking Scan at $\kappa=1.0$ (`verify.py` Section `[2]`; `SOLUTION.md` Result #1, §2, Verification §2):**
   - Added a 3-decade cooling-rate sweep ($q \in \{0.005, 0.05, 0.5, 5.0\}\text{ K/s}$) on supported ECNLE PS ($H=12d, \kappa=1.0$, standard $[T_g-80, +45]\text{ K}$ vs. wide $+105\text{ K}$ window), proving directly that faster cooling collapses $W_{\rm sub}(z\le 2d)$ by $9.4\times$ ($0.386\to 0.041$), deepens $\Delta T_g^{\rm ellip}$ ($-12.96\to -15.16\text{ K}$) and $\Delta T_f^{\rm cal}$ ($-11.03\to -15.09\text{ K}$), and shrinks $|T_g^{\rm ellip}-T_f^{\rm cal}|$ ($1.93\to 0.07\text{ K}$, always $\le$ Cauchy–Schwarz ceiling $3.84\to 1.23\text{ K}$), whereas widening to $+105\text{ K}$ restores $W_{\rm sub}(\text{wide})=1.000\to 0.918$.

3. **Goodness-of-Fit ($R^2$, RMSE, $\text{AIC}_c$) Audit on Nie *et al.* (2026) `Fig. 1a` PVC & `Fig. 1b` (`verify.py` Section `[5]`; `SOLUTION.md` Result #4, §5 Part 4A, Verification §4, Comparison):**
   - Added exact $R^2$ reporting on `Fig. 1b` (parallel-laminate $R^2 = 0.9747\text{--}0.9967$ matching arithmetic-step $0.9834\text{--}0.9986$, slightly outperforming on PS+4%DOP at $\beta_0=0.7$ with $R^2=0.9843$ vs. $0.9834$).
   - Added a 4-model RSS/$R^2$/RMSE/$\text{AIC}_c$ comparison on all $N=33$ raw `Fig. 1a` PVC curves: sharp 2-zone step parallel laminate ($k=4, h_t^{\rm nano}=19.65\text{ nm}, R^2=0.8922, \text{AIC}_c=-158.62$), continuous exponential-barrier parallel laminate ($k=4, \xi=19.75\text{ nm}, R^2=0.9384, \text{AIC}_c=-177.08$, $42.9\%$ lower RSS), global monomodal arithmetic-step KWW ($k=4, R^2=0.9780, \text{AIC}_c=-211.08$), and Nie *et al.*'s per-thickness variable-$\beta(h)$ KWW ($k=10, R^2=0.9835, \text{AIC}_c=-198.16$)—sharpening the interpretation of the $1.5\text{--}2.1\times$ parallel-laminate reduction as an upper-bound systematic bias under uncoupled Voigt stress averaging alongside genuine intermediate-$h$ heterogeneity ($\beta(h): 1.18\to 0.73\to 0.87$).
