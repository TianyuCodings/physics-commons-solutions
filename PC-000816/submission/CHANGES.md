# Revision Changes for PC-000816 (Issue #11611, Revision Round 2)

This revision addresses all three Round 2 reviewer requests on Physics Commons Issue #11611 while preserving all Round 1 fixes (position-dependent spatial partition profiles and resolved 10 m multiscale LEM convergence). Every analytical identity, multi-axis grid-convergence check, 1D PDE spatial-partition error map (including the $|R| = 0.255, t/\tau_s = 60, \xi = -0.91$ test case and 30-case extreme positivity check), literature benchmark, and resolved 10 m LEM run is reproduced offline by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only; zero network calls; passed under `python3 -W error` with exit code `0` and zero warnings in **143.61 s** on 16 workers).

---

## Request 1: Validity Range & Regularized Replacement for the Closed-Form Spatial Partition Law (Section 3)

**Reviewer request:**
> "1. The new closed-form spatial partition law (SOLUTION.md, Section 3) is not valid across the whole saturated side as stated: deep behind the edge it gives f_part above its own bound |R|/(1+|R|) and hence negative f_comp. For example, with your 1D solver at |R| = 0.255, t/tau_s = 60 and xi = -0.91 (LWC deficit still about 12%), the formula gives f_comp of about -0.03 while the PDE gives about +0.03. Please state the range where the asymptotic formula holds, with its error there, or replace it, and narrow the related claims."

### What was diagnosed, fixed, and added
1. **Reproduced the exact failure point and diagnosed its mathematical cause (Derivation Sec. 3, Verification Part 3, `verify.py` Part 3b):**
   - At $|R| = 0.255, t/\tau_s = 60, \xi = -0.91$ ($1 - Q = 0.1243$, saturated $S = -6.82\times 10^{-9}$), our grid-refined 1D PDE ($N_x = 1121, N_s = 160, \Delta t = 0.05$) gives $f_{\mathrm{dil}} = 0.79681, f_{\mathrm{comp}} = \mathbf{+0.02653}, f_{\mathrm{part}} = 0.17665$ ($N_x = 561, N_s = 80$ gives $+0.02724$), whereas the unregularized parabolic-cylinder formula yields $u \equiv f_{\mathrm{part}}^{\mathrm{asymp}}/Z_c = 1.147 > 1$, $f_{\mathrm{part}}^{\mathrm{asymp}} = 0.23296 > Z_c = 0.20319$, and $f_{\mathrm{comp}}^{\mathrm{asymp}} = \mathbf{-0.02977}$.
   - Transforming the outer diffusion equation $\partial_t W = K\partial_x^2 W$ into self-similar coordinate $\xi = x/(2\sqrt{Kt})$ and log-time $s = \ln(t/\tau_s)$ for $\theta \equiv f_{\mathrm{part}}/Z_c$ yields the exact autonomous advection–diffusion PDE $4\partial_s\theta = \theta_{\xi\xi} + 2 v(\xi)\theta_\xi$ with inward drift $v(\xi) = \xi + 2e^{-\xi^2}/(\sqrt{\pi}\operatorname{erfc}(-\xi)) \sim +|\xi| > 0$. Deep-interior parcels sample earlier front-emission times $t_{\mathrm{emit}} \sim t/\xi^2$; the unregularized mode $W_f(t)\Psi(\xi)$ assumes the singular boundary value $W_f(t) = C_f(t/\tau_s)^{-1/3}$ held all the way to $t \to 0^+$, violating the physical ceiling $W(x_f^-, t) \le Z_c$ for $t < t_* \equiv (C_f/Z_c)^3 \tau_s$ ($t_*/\tau_s = 6.04 \approx \tau_d/\tau_s = 5.88$ for $|R|=0.255$) and driving $u \propto (t/t_*)^{-1/3}|\xi|^{2/3} > 1$ deep behind the front.
2. **Narrowed the validity claim of the unregularized parabolic-cylinder formula with quantitative max error (`verify.py` Part 3d):**
   - Withdrew every claim that the unregularized formula holds across the whole saturated side.
   - Established its strict **intermediate-asymptotic validity window**: $\xi_f - \xi \ge 2.5\,\delta_{\mathrm{rxn}}/(2\sqrt{Kt})$ (outside the inner sheet) **and** $u(\xi, t) \equiv f_{\mathrm{part}}^{\mathrm{asymp}}(\xi, t)/Z_c \le 0.5$ (away from early-time memory saturation). Across all 21 cases spanning $|R| \in [0.1, 10]$ and $t/\tau_s \in \{60, 200, 600\}$, its maximum error inside this window is **$\le 4.72\%$ of $Z_c$** ($\le 3.9\%$ for $|R| \ge 0.255, t/\tau_s \ge 200$; $\le 2.4\%$ for $|R| \ge 0.5, t/\tau_s \ge 200$; $\le 1.1\%$ for $|R| \ge 1.0, t/\tau_s \ge 200$), while outside ($u \to 1$) it fails and becomes negative for $u > 1$.
3. **Derived and verified a uniformly bounded zero-parameter outer theory across the entire saturated exterior (`verify.py` Parts 3b–3d):**
   - **Regularized outer diffusion PDE (0 free parameters):** Solving $4\partial_s\theta = \theta_{\xi\xi} + 2 v(\xi)\theta_\xi$ (implemented in the complementary deficit $\eta = 1 - \theta = f_{\mathrm{comp}}/Z_c$ to eliminate roundoff overshoot and tail cancellation) on $s > s_* = \ln(t_*/\tau_s)$ with $\theta(\xi, s_*) = 1$ and physically capped boundary $\theta(\xi_f, s) = e^{-(s-s_*)/3}$ guarantees $0 < f_{\mathrm{part}}^{\mathrm{reg}}, f_{\mathrm{comp}}^{\mathrm{reg}} < Z_c$ everywhere on $\xi < \xi_f$ for $t > t_*$ by the maximum principle (verified with 0 violations across 30 extreme pairs $|R| \in [0.05, 10], t/\tau_s \in [10, 600]$ down to $\xi \le -3.5$ and $1-Q = 10^{-4}$), reduces at $|R| = 1$ to an **exact closed-form Duhamel integral** (verified to $9.99\times 10^{-5}$ down to $\xi = -3.0, 1 - Q = 2.3\times 10^{-5}$) proving exponential tail decay $f_{\mathrm{comp}}^{\mathrm{reg}} \to 0^+$, gives $f_{\mathrm{comp}}^{\mathrm{reg}} = \mathbf{+0.03311}$ at the reviewer's test point (error $0.00658 = 3.2\%$ of $Z_c$), and matches full 1D PDEs to **$\le 3.42\%$ of $Z_c$** across the entire saturated exterior ($\xi_f - \xi \ge 2.5\,\delta_{\mathrm{rxn}}/(2\sqrt{Kt}), 1 - Q > 10^{-3}$) for all 21 cases ($|R| \in [0.1, 10], t/\tau_s \in \{60, 200, 600\}$).
   - **Closed-form characteristic-regularized composite approximation (0 free parameters):** $f_{\mathrm{part}}^{\mathrm{comp}} = Z_c u/(1+u^3)^{1/3}$, $f_{\mathrm{comp}}^{\mathrm{comp}} = Z_c[1 - u/(1+u^3)^{1/3}]$ obeys $0 < f_{\mathrm{part}}^{\mathrm{comp}}, f_{\mathrm{comp}}^{\mathrm{comp}} < Z_c$ everywhere, matches $Z_c u$ to $O(u^4)$ in the intermediate window, gives $f_{\mathrm{comp}}^{\mathrm{comp}} = \mathbf{+0.03170}$ at the reviewer's test point (error $0.00517 = 2.5\%$ of $Z_c$), and achieves max error **$\le 4.23\%$ of $Z_c$** across the same saturated exterior ($1 - Q > 10^{-3}$) for all $|R| \in [0.255, 10], t/\tau_s \in \{60, 200, 600\}$ (explicitly noting its algebraic deep-tail behavior giving $7.2\%$ at $|R| = 0.1, t/\tau_s = 600$ vs. $0.9\%$ for `regPDE`).

### Old vs. New Spatial-Partition Law Numbers

| Test Case / Regime | Old Submission (Unregularized `asymp`) | Full 1D PDE (Refined) | New `regPDE` (0-param bounded) | New Closed-Form `comp` $u/(1+u^3)^{1/3}$ |
|---|---:|---:|---:|---:|
| Reviewer point: $\lvert R \rvert=0.255, t/\tau_s=60, \xi=-0.91$ ($1-Q=0.1243$) | $f_{\mathrm{comp}} = -0.0298$ (unphysical; err $27.7\%$ $Z_c$) | **$f_{\mathrm{comp}} = +0.0265$** ($f_{\mathrm{part}} = 0.1767$) | **$f_{\mathrm{comp}} = +0.0331$** (err $3.2\%$ $Z_c$) | **$f_{\mathrm{comp}} = +0.0317$** (err $2.5\%$ $Z_c$) |
| Max error over $1-Q > 10^{-3}$ ($\lvert R \rvert=0.255, t/\tau_s=60$) | $0.1587$ ($78.1\%$ $Z_c$; negative for $\xi < -0.61$) | exact ref. | **$0.0064$ ($3.1\%$ $Z_c$)** | **$0.0065$ ($3.2\%$ $Z_c$)** |
| Max error over $1-Q > 10^{-3}$ (all 21 cases, $\lvert R \rvert\in[0.1,10], T\in[60,600]$) | up to $234.9\%$ $Z_c$; valid **only** in $u \le 0.5$ ($\le 4.72\%$ $Z_c$) | exact ref. | **$\le 3.42\%$ $Z_c$ everywhere** | **$\le 4.23\%$ $Z_c$** ($\lvert R \rvert\ge 0.255$; $7.2\%$ at $\lvert R \rvert=0.1, T=600$) |

---

## Request 2: Citation & Reframing of Classical Saturated Relation (Korolev et al. 2016, Eqs. 5 & 7)

**Reviewer request:**
> "2. The saturated-parcel result f_dil = 1/(1+|R|), with evaporated fraction |R|/(1+|R|) (82.8% for ESCAPE), follows directly from the classical mixing line and critical mixing fraction (Korolev et al. 2016, Atmos. Chem. Phys. 16, 9235, Eqs. 5 and 7). Please cite this, present it as a known relation rather than a new result in the title and Result, and say what your work adds to it."

### What was fixed
1. **Read Korolev, Khain, Pinsky, & French (2016), *Atmos. Chem. Phys.* 16, 9235–9254 (`doi:10.5194/acp-16-9235-2016`)** directly from the published article and verified exact equations and notation ($\mu \equiv Z$, $\delta q^*/q_1 \equiv |R|$, Eq. 5 linear mixing line $q = \mu q_1 - (1-\mu)\delta q^*$, Eq. 7 critical mixing fraction $\mu_{\mathrm{cr}} = \delta q^*/(q_1 + \delta q^*) = |R|/(1+|R|)$, Eq. 18 homogeneous $\tau/\tau_1$, and Sect. 2.7 Eq. 23 degenerate limit).
2. **Removed the classical relation from the Title** of `SOLUTION.md`, `README.md`, and the proposed GitHub Issue Title (see Ready-to-Apply section below), replacing it with our actual new contributions (spatial partitioning of complete vs. partial droplet evaporation via matched-asymptotic reaction-sheet PDE with converged $\nu_c = 3.9541$ and resolved 10 m multiscale LEM).
3. **Reframed explicitly as a known classical thermodynamic equilibrium relation** in `SOLUTION.md` (`## Result` Item 1, `## Which open part`, `## Derivation` Secs. 1–2, `## Verification` Part 1, `## Sources` #1, and `## Comparison with known results`), `README.md`, and `verify.py` Part 1 (which now verifies algebraic equivalence with Korolev et al. 2016, Eqs. 5, 7, and 18).
4. **Explicitly articulated what our work genuinely adds beyond Korolev et al. (2016):**
   - Pointwise extension from Korolev et al.'s 0D final-equilibrium states to arbitrary transient/subsaturated continuum fields ($f_{\mathrm{dil}} \ge (1+|R|)^{-1} = 1 - \mu_{\mathrm{cr}}$, equality iff $S = 0$);
   - Generalization of their homogeneous Eq. 18 / Sect. 2.7 degenerate limit to arbitrary intermediate $\Phi_{\mathrm{comp}} \in [0, 1]$ in the Yeom et al. / Allwayin et al. mixing slope $\gamma_s(Z; |R|, \Phi_{\mathrm{comp}}) = -1 + \frac{2}{3}(1-\Phi_{\mathrm{comp}})\mu_{\mathrm{cr}}/(n/n_0)$;
   - Spatial partitioning of $f_{\mathrm{evap}}$ into $f_{\mathrm{comp}}(x,t)$ vs. $f_{\mathrm{part}}(x,t)$ (left completely unconstrained by 0D equilibrium) via the matched-asymptotic reaction-sheet PDE, moment Theorems A & B, grid-converged $\nu_c$, global $\mathcal{A}(|R|)\mathrm{Da}_s^{-1/3}$ scaling, regularized outer diffusion theory, and resolved 10 m multiscale LEM profiles, interior dry-filament penetration ($28\text{--}55\times$ 1D diffusion), and coarse-grained $\gamma_s(\Delta)$.

---

## Request 3: Grid-Convergence of Critical Gamma Shape Parameter $\nu_c$

**Reviewer request:**
> "3. The quoted critical shape parameter nu_c = 4.080 is not grid-converged: refining N_s in your solver from 240 to 3840 moves it steadily down toward about 3.95. Please report the converged value (with its uncertainty) wherever 4.080 appears, including the table and the issue text, and update the verify.py check, whose window 4.0 < nu_c < 4.2 excludes the converged value."

### What was fixed and verified
1. **Diagnosed both error sources in the old solver (`verify.py` Part 2c):**
   - Reproducing the exact old 1st-order upwind solver (`L = [-7.5, 6], N_z = 271, ppf_q = 0.9995`) over $N_s = 240, 480, 960, 1920, 3840$ yields $\nu_c = 4.07779 \to 4.01040 \to 3.97798 \to 3.96270 \to 3.95547$ (Richardson $3.94825$), confirming the reviewer's observation AND uncovering a second $-0.0058$ bias from the old upper-tail truncation `ppf_q = 0.9995`.
   - Removing the tail truncation (`ppf_q = 0.999999, L = [-10, 8], N_z = 361`), 1st-order upwind over $N_s = 480 \to 3840$ gives $4.08646 \to 4.01748 \to 3.98416 \to 3.96843$, whose Richardson extrapolation is **$3.95435$**.
2. **Upgraded to an exact-tangent 2nd-order L-stable BDF2 solver on a quadratic $\tilde\sigma = s_{\max} u^2$ grid (uniform in radius $r$)** (`verify.py` Part 2b–2c):
   - $N_s = 240, 480, 960, 1920$ (`L = [-12, 10], N_z = 441, ppf_q = 0.9999999`): $\nu_c = 3.960559, 3.955792, 3.954480, 3.954135$ (observed $O(1/N_s^2)$ ratio $3.806 \to 4.0$; Richardson $N_s \to \infty$: $3.954020$; standalone $N_s = 3840$ check gives $3.954046$).
   - Spatial refinement $N_z = 441 \to 881$ ($\Delta\zeta = 0.05 \to 0.025$) at $N_s = 1920$: $3.954135 \to 3.954164$ ($+0.000029$, Richardson $\Delta\zeta \to 0$ shift $+0.000039 \implies \mathbf{3.954059}$).
   - Domain invariance $L = [-12, 10] \to [-15, 12]$ at $N_s = 960$: $3.954480 \to 3.954480$ ($< 10^{-6}$).
   - **Converged continuum value:** **$\nu_c = 3.9541 \pm 0.0005$** (critical relative dispersion $\sigma_r/\bar r = 0.5029 \pm 0.0001$; $f_{\mathrm{dry}} = 0.4921, Q_{\mathrm{in}}(0) = 0.5288, N_{\mathrm{in}}(0) = 0.4853$), cross-checked between 2nd-order BDF2 ($3.95406$) and Richardson-extrapolated untruncated 1st-order upwind ($3.95435$, agreement $0.00029$).
3. **Updated the entire polydisperse Gamma DSD table and verified zero downstream impact on Parts 3–6:**
   - Updated every row ($\nu = 100 \to 2.0$) in `SOLUTION.md` and `verify.py` to converged BDF2 ($N_s = 960$, verified against $N_s = 480$ to $\le 2.0\times 10^{-4}$). Notably, $\nu = 4.0$ is now properly **positive** ($c_N = +0.00832$ vs. unconverged $-0.01429$), $\nu = 4.3$ updates to $c_N = +0.05899$ ($Q_{\mathrm{in}}(0) = 0.5207 > N_{\mathrm{in}}(0) = 0.5069$), $\nu = 25$ updates to $c_N = +0.67045$ ($f_{\mathrm{dry}} = 0.7592$), and $\nu = 2.0$ updates to $c_N = -0.65888$.
   - Confirmed no Parts 3–6 results depend on $\nu_c$ (they use monodisperse $c_N^\infty = 0.812738$ or direct 2000-quantile Gamma-25 lookup tables).
   - Replaced the stale `4.0 < nu_c < 4.2` assertion in `verify.py` with `3.950 < nu_c_inf < 3.958`, `abs(nu_c_inf - 3.9541) < 0.001`, and `abs(up_new_rich - nu_c_inf) < 0.0015`.

### Old vs. New $\nu_c$ and Gamma DSD Table Numbers

| Quantity | Old Submission ($N_s = 240$ upwind, `ppf=0.9995`) | Revised Converged (2nd-order BDF2, `ppf=0.9999999`) |
|---|---:|---:|
| Critical shape parameter $\nu_c$ | $4.080$ (not converged; `4.0 < nu_c < 4.2` check) | **$3.9541 \pm 0.0005$** (`3.950 < nu_c < 3.958` check) |
| Critical relative dispersion $\sigma_r/\bar r$ | $0.495$ | **$0.5029 \pm 0.0001$** |
| Values at $\nu = \nu_c$: $(f_{\mathrm{dry}}, Q_{\mathrm{in}}(0), N_{\mathrm{in}}(0))$ | $(\approx 0.497, \approx 0.531, \approx 0.499)$ | **$(0.4921, 0.5288, 0.4853)$** |
| $\nu = 25$ (ESCAPE): $c_N$, $f_{\mathrm{dry}}$ | $+0.66558$, $0.7561$ | **$+0.67045$, $0.7592$** |
| $\nu = 4.3$ (Pinsky Pt IV): $c_N$, $Q_{\mathrm{in}}(0)$, $N_{\mathrm{in}}(0)$ | $+0.03837$, $0.5263$, $0.5118$ | **$+0.05899$, $0.5207$, $0.5069$** |
| $\nu = 4.0$: $c_N$ | $-0.01429$ (wrong sign due to unconverged grid!) | **$+0.00832$ (positive, since $4.0 > 3.9541$)** |
| $\nu = 2.0$: $c_N$ | $-0.56457$ | **$-0.65888$** |

---

## Ready-to-Apply GitHub Issue & README Updates

A refreshed, fully consistent `README.md` is provided alongside `SOLUTION.md`, `verify.py`, and `CHANGES.md` to replace the stale top-level `PC-000816/README.md`. Below are exact drop-in replacements for the stale GitHub Issue #11611 title and body sections (`Which open part`, `Earlier submissions`, and `Result`), sized strictly within Physics Commons GitHub issue field caps (`Title <= 200`, `Which open part <= 1500`, `Earlier submissions <= 2500`, `Result <= 3500` chars) and 100% consistent with `SOLUTION.md`.

### Updated Issue Title
```text
[PC-816] Solution: Spatial partitioning of cloud-edge complete vs. partial droplet evaporation via matched-asymptotic reaction-sheet PDE (nu_c = 3.9541) and resolved 10 m multiscale LEM
```

### Updated `### Which open part does this address?`
```markdown
PC-000816 asks, across scales and edge-to-interior distances, (a) how evaporation partitions spatially between dilution by humidified air and complete evaporation in dry filaments, and (b) where complete evaporation occurs in warm clouds.

**What this work establishes (building on Korolev et al. 2016, *ACP* 16, 9235, Eqs. 5 & 7):**
- Extends Korolev et al.'s known 0D equilibrium split $f_{\mathrm{dil}}=1-\mu_{\mathrm{cr}}=(1+|R|)^{-1}$, $f_{\mathrm{evap}}=\mu_{\mathrm{cr}}=|R|/(1+|R|)$ to subsaturated fields via $(f_{\mathrm{dil}},f_{\mathrm{comp}},f_{\mathrm{part}})$ and pointwise $f_{\mathrm{dil}}\ge(1+|R|)^{-1}$ (equality iff $S=0$), and generalizes Eq. 18 & Sect. 2.7 to $\gamma_s(Z;|R|,\Phi_{\mathrm{comp}})$ with $\mathscr{R}=\frac{2}{3}|R|$.
- Derives the universal matched-asymptotic reaction-sheet PDE, moment Theorems A & B, grid-converged critical Gamma parameter $\nu_c=3.9541\pm 0.0005$ ($\sigma_r/\bar r=0.5029$), global $\mathcal{A}(|R|)\mathrm{Da}_s^{-1/3}$ leakage law, intermediate window ($u\le 0.5$), and bounded regularized outer PDE (exact $|R|=1$ Duhamel integral) plus composite $Z_c u/(1+u^3)^{1/3}$.
- Maps position-dependent $(f_{\mathrm{dil}},f_{\mathrm{comp}},f_{\mathrm{part}})$, $P(Z<\mu_{\mathrm{cr}})$, $p_{\mathrm{comp}}(x)$, deep-interior penetration ($28\text{--}55\times$ 1D diffusion), and converged $\gamma_s(\Delta)$ ($\Delta\in[0.16,5.0]\text{ m}$) in a resolved 10 m LEM ($l_{\min}<\min(\ell_s,\ell_d)$).
```

### Updated `### Earlier submissions this builds on`
```markdown
None.

- **Prior Physics Commons record:** **0 other solution submissions** to PC-000816. Partly upheld challenge **Issue #9520** fixed attribution of `doi:10.1126/sciadv.aeb6751` to Allwayin et al. (2026) and retained their full-text edge-humidification / dilution finding.
- **Korolev, Khain, Pinsky, & French (2016, Pt 1, ACP 16, 9235):** Established the classical 0D equilibrium mixing line $q = \mu q_1 - (1-\mu)\delta q^*$ (Eq. 5) and critical mixing fraction $\mu_{\mathrm{cr}} = \delta q^*/(q_1 + \delta q^*) = |R|/(1+|R|)$ (Eq. 7)—yielding saturated $f_{\mathrm{dil}} = (1+|R|)^{-1}$ and $f_{\mathrm{evap}} = |R|/(1+|R|)$ ($82.8\%$ ESCAPE, $20.3\%$ Beals RF05)—plus Eq. 18 and Sect. 2.7 (Eq. 23). We extend these to subsaturated continuum fields ($f_{\mathrm{dil}} \ge 1 - \mu_{\mathrm{cr}}$), generalize Eq. 18 to arbitrary $\Phi_{\mathrm{comp}}$ in $\gamma_s$, and resolve the spatial split into $f_{\mathrm{comp}}(x, t)$ vs. $f_{\mathrm{part}}(x, t)$.
- **Fries et al. (2021, 2023):** Parameterized global $P_e^*$ in a closed slab and inferred premixed air in Beals RF05 ($|R|=0.255, \mathscr{R}=0.17$). Using $\mathscr{R} = \frac{2}{3}|R|$ (correcting the $-\frac{3}{2}R$ typo in Sect. 4 prose), our resolved 10 m LEM maps explicit position-dependent $(f_{\mathrm{dil}}, f_{\mathrm{comp}}, f_{\mathrm{part}})$ ($f_{\mathrm{comp}} = 2.7\text{--}4.1\%$ in saturated parcels, peaking at $6.1\%$ unconditionally at $x = +1.75\text{ m}$).
- **Pinsky, Khain & Korolev (2016 Pt 3) & Pinsky & Khain (2018 Pt IV):** Solved the 1D diffusion–evaporation PDE numerically on closed boxes (Pt 3 Fig. 17b; Pt IV $\alpha = 4.3$ wide DSD). We derive its matched-asymptotic theory: universal inner sheet ($\delta_{\mathrm{rxn}} \propto \mathrm{Da}_s^{-1/3} L$), Theorems A & B, front crossing at $\nu = 4.3$ ($Q_{\mathrm{in}}(0) = 0.5207 > N_{\mathrm{in}}(0) = 0.5069$), grid-converged $\nu_c = 3.9541 \pm 0.0005$, $\mathcal{A}(|R|)\mathrm{Da}_s^{-1/3}$ leakage law, and bounded regularized outer spatial-partition theory.
- **Kainz et al. (2026) & Allwayin et al. (2026) / Yeom et al. (2023):** We benchmark our 1D LEM against Kainz et al. (Figs. 4 & 6), audit Allwayin et al.'s 10 m TDE model, and extend both via resolved 10 m LEM ($l_{\min} < \min(\ell_s, \ell_d)$) quantifying deep-interior penetration ($28\text{--}55\times$ 1D diffusion) and converged $\gamma_s(\Delta)$ ($\Delta \in [0.16, 5.0]\text{ m}$).
```

### Updated `### Result`
```markdown
Building on the **known classical equilibrium mixing line and critical mixing fraction of Korolev et al. (2016, *ACP* 16, 9235, Eqs. 5 & 7)**—which fix saturated-parcel $f_{\mathrm{dil}}=1-\mu_{\mathrm{cr}}=(1+|R|)^{-1}$ and $f_{\mathrm{evap}}=\mu_{\mathrm{cr}}=|R|/(1+|R|)$ ($82.8\%$ ESCAPE $|R|=4.802$; $20.3\%$ Beals RF05 $|R|=0.255$)—we resolve how evaporation partitions **spatially** between complete ($f_{\mathrm{comp}}$) and partial ($f_{\mathrm{part}}$) droplet evaporation across scales and edge-to-interior distances:

1. **Nonequilibrium Partition & Mixing Slope:** Embedding $\tilde\Gamma=\tilde S+Q=1-(1+|R|)(1-Z)$ ($\tilde S\le 0$) into $1-Q=(1-Z)+(Z-N)+(N-Q)$ ($f_{\mathrm{dil}}+f_{\mathrm{comp}}+f_{\mathrm{part}}\equiv 1$) proves that Korolev et al.'s $(1+|R|)^{-1}$ is a **pointwise lower bound** ($f_{\mathrm{dil}}\ge(1+|R|)^{-1}$, $f_{\mathrm{evap}}\le\mu_{\mathrm{cr}}$, equality iff $S=0$); dry parcels ($Z\le\mu_{\mathrm{cr}}$) give $f_{\mathrm{dil}}=1-Z, f_{\mathrm{comp}}=Z, f_{\mathrm{part}}=0$. With $\mathscr{R}=\mathrm{Da}_d/\mathrm{Da}_s=\frac{2}{3}|R|$, generalizing Eq. 18 & Sect. 2.7 gives $\gamma_s(Z;|R|,\Phi_{\mathrm{comp}})=-1+\frac{2}{3}(1-\Phi_{\mathrm{comp}})\mu_{\mathrm{cr}}/(n/n_0)$.

2. **Reaction-Sheet PDE, Converged $\nu_c$, $\mathrm{Da}_s^{-1/3}$ Scaling & Bounded Outer Theory:** Matched asymptotics around the moving Stefan front $x_f(t)=2\xi_f\sqrt{Kt}$ yield a parameter-free inner PDE ($\delta_{\mathrm{rxn}}\propto\mathrm{Da}_s^{-1/3}L$) with Theorems A ($\bar\zeta_{\mathrm{mass}}=0$) and B ($\bar\zeta_{\mathrm{comp}}=c_N$; monodisperse $c_N^\infty=0.8127\pm 0.0002$). Multi-axis converged BDF2 solutions (verified by Richardson-extrapolated upwind) give critical Gamma shape **$\nu_c=3.9541\pm 0.0005$** ($\sigma_r/\bar r=0.5029\pm 0.0001$). Matching to the parabolic-cylinder mode gives $1-\Phi_{\mathrm{comp}}^{\mathrm{domain}}=\mathcal{A}(|R|)(t/\tau_s)^{-1/3}$ (explaining Pinsky et al. 2016 Fig. 17b). The unregularized $f_{\mathrm{part}}^{\mathrm{asymp}}=Z_c u$ holds strictly in $\xi_f-\xi\ge 2.5\delta_{\mathrm{rxn}}/(2\sqrt{Kt})$ and $u\le 0.5$ ($\le 4.72\%$ of $Z_c$ for $|R|\in[0.1,10], t/\tau_s\in[60,600]$), failing for $u>1$. Capping $W(x_f^-,t)\le Z_c$ ($t\le t_*$) in the log-time outer PDE yields a **zero-parameter bounded outer theory** ($0<f_{\mathrm{part}},f_{\mathrm{comp}}<Z_c$ for $t>t_*$, exact $|R|=1$ Duhamel integral, $\le 3.42\%$ of $Z_c$ across $1-Q>10^{-3}$), plus closed-form $Z_c u/(1+u^3)^{1/3}$ ($\le 4.23\%$ for $|R|\in[0.255,10]$).

3. **Resolved 10 m LEM ($l_{\min}<\min(\ell_s,\ell_d)$, $3\times 64=192$ runs):** Maps unconditional and saturated-parcel $(f_{\mathrm{dil}},f_{\mathrm{comp}},f_{\mathrm{part}})$ across ESCAPE Gamma-25 ($f_{\mathrm{comp}}(x|\mathrm{sat})=0.442\text{--}0.470$, $f_{\mathrm{part}}=0.357\text{--}0.380$, $\Phi_{\mathrm{sat}}=0.537\text{--}0.568$; uncond. $f_{\mathrm{comp}}$ peak $0.584$) and Beals RF05 ($f_{\mathrm{comp}}(x|\mathrm{sat})=0.027\text{--}0.041$, $\Phi_{\mathrm{sat}}=0.134\text{--}0.204$; domain $\Phi_{\mathrm{comp}}^{\mathrm{domain}}=0.393$). Nonlocal eddies ($\Pi_{\mathrm{pen}}=5.8\text{--}7.4$) drive $5.4\%$ (ESCAPE G25, **$32\times$** PDE; $54.9\pm 6.5\times$ mono) and $11.9\%$ (Beals, **$50\times$** PDE) of complete evaporation into $x<x_f-2\delta_{\mathrm{rxn}}$. Converged $\gamma_s(\Delta)$ ($\Delta\in[0.16,5.0]\text{ m}$) spans $-0.837\to -0.892$ (ESCAPE) and $-0.818\to -0.889$ (Beals).
```
