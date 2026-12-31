# Revision Log for PC-007000 (Issue #15065)

This revision addresses all three numbered reviewer requests on issue #15065 thoroughly, updating `SOLUTION.md` and `verify.py` (all numbers below are reproduced directly by `verify.py` with exit code 0).

---

## Response to Reviewer Point 1
> *"1. Please also report the parameter recovery (Result, section 2.3) against the true beta and epsilon, not only relative to the rs control: verify_output.txt gives 'corrected' beta = 0.356 and 0.324 against true 0.429 and 0.421, and the rs control itself is beta = 0.120 for VIDE-ALL. Please also state that all 'corrected' fits, including the 'zero-free-parameter' one, take the real-space monopole measured in the mock, or replace it with a prediction from redshift-space data and the finder."*

### Changes Made
1. **Explicit reporting against BOTH true $(\beta_{\rm true}, \epsilon_{\rm true}=1.0000)$ AND the `rs` control across all six void samples:**
   - Added complete recovery vs. true $(\beta_{\rm true}, 1.0000)$ percentages and shifts relative to `rs` in `SOLUTION.md` Result (Section 2.3) and Verification Table 5C, using a consistent joint $(\xi_0, \xi_2)$ streaming loss across all fits (`rs`, uncorrected `ss`, oracle-monopole corrected, and redshift-space-only).
   - Fixed a bug in the previous `verify.py` where `VIDE-ALL` passed `vide_ALL_sr["xi0"]` instead of `vide_ALL_rr["xi0"]` for the `rs` control and fit $\xi_2$ only (which gave $\beta_{\rm rs} = 0.120$); using the true `vide_ALL_rr` monopole and consistent joint $(\xi_0, \xi_2)$ fit gives $\beta_{\rm rs} = 0.168$ ($-60.1\%$ vs. true $0.421$).
2. **Physical diagnosis of why `rs` controls and oracle-corrected fits deviate from $\beta_{\rm true}$:**
   - Measured the true 2LPT dark-matter density profile $\bar\delta_m(r)$ and real-space radial outflow $v_r^{\rm true}(r)$ directly in the mocks (`verify.py` Blocks 3–5):
     - **Nonlinear void-interior galaxy bias** ($b_{\rm eff}/b_{\rm lin} = 1.06\text{–}1.20$ for large voids, reproducing Nadathur & Percival 2019 `1712.07575`): replacing galaxy $\bar\xi_g$ with true dark-matter $b\bar\delta_m$ in the streaming model moves the `rs` control from $0.387$ ($-9.7\%$) $\to$ **$0.413$ ($-3.7\%$)** for `Voxel-L lowFoG` and from $0.366$ ($-13.1\%$) $\to$ **$0.403$ ($-4.4\%$)** for `REVOLVER-L`.
     - **Off-centring contamination of $\mathbf{v}_2^{\rm sel}$:** For `REVOLVER-L`, sourcing $\mathbf{v}_2^{\rm sel}$ from total off-centred $\xi_2^{\rm sr}$ gave $\beta = 0.324$ ($-23.0\%$ vs. true, $-0.042$ vs. `rs`); sourcing $\mathbf{v}_2^{\rm sel}$ solely from intrinsic $\xi_2^{\rm rr,sel}$ recovers $\beta = 0.354$ ($-15.9\%$ vs. true, $-0.012$ vs. `rs`), $\epsilon = 0.9836$.
     - **Small-void / Poisson-basin breakdown in `VIDE-ALL`:** Keeping all Voronoi basins down below the mean interparticle separation $\bar{n}^{-1/3} = 14.2\,h^{-1}\mathrm{Mpc}$ yields $b_{\rm eff}/b_{\rm lin} = 1.26$ and true radial outflow $v_r^{\rm true}/v_r^{\rm lin} = 0.55$ (due to overcompensated walls and Poisson basins), so even the zero-selection `rs` control with true dark-matter $\bar\delta_m$ recovers only $\beta_{\rm rs} = 0.200$ ($-52.5\%$ vs. true). Correcting orientation selection shifts `ss` from $0.613 \to 0.184$ (matching `rs = 0.168` to $+0.016$, $\epsilon = 0.996$), cleanly separating orientation selection from baseline small-void modeling error.
3. **Explicit disclosure of oracle real-space monopole usage AND replacement by a purely redshift-space-only pipeline:**
   - Clearly labeled all fits using mock-measured $\xi_0^{\rm sr}$ as **Oracle $\xi_0^{\rm sr}$** fits.
   - Derived and implemented a **purely redshift-space-only, zero-free-parameter pipeline** (`Z-SPACE ONLY 0p Abel`) taking **only** $(\xi_0^{\rm ss}, \xi_2^{\rm ss})$ and sample parameters $(P_m(k), b, \bar{n}, \sigma_{\rm FoG}, R_{\rm sm})$ via inverse Abel deprojection, AP scaling $\xi_{\rm deproj}^{\rm true}(r) = \epsilon^{-1}\xi_{\rm deproj}(\epsilon^{-1/3}r)$, and the Fourier Abel theorem $\mathcal{M}(k) = [1 - \frac{1}{2}C_2(k)/C_0(k)]^{-1}$.

### Old vs. New Numbers (Streaming Recovery vs. True $\beta_{\rm true}, \epsilon_{\rm true}=1.0000$)

| Void Sample ($\beta_{\rm true}$) | Old `rs` Ctrl | New `rs` Ctrl (gal / DM) | Old Corr. (Oracle $\xi_0^{\rm sr}+\xi_2^{\rm sr}$) | New Oracle $\xi_0^{\rm sr}$ + 0-param $C_2/C_0$ | **New Pure $z$-Space ONLY (Abel + 0-param $C_2/C_0$)** |
|---|---|---|---|---|---|
| `Voxel-L` low-FoG ($0.429$) | $(0.398, 0.980)$ | $(0.387, 0.984)$ / $(0.413, 0.984)$ | $(0.356, 0.982)$ [$-17.0\%$] | $(0.409, 0.944)$ [$-4.8\%$] | **$(0.421, 0.942)$** [$-2.0\%$ $\beta$, $-5.8\%$ $\epsilon$] |
| `Voxel-L` high-FoG ($0.429$) | $(0.343, 1.013)$ | $(0.347, 1.012)$ / $(0.371, 1.012)$ | — (new: $0.442, 0.930$) | $(0.426, 1.010)$ [$-0.8\%$] | **$(0.474, 0.979)$** [$+10.4\%$ $\beta$, $-2.1\%$ $\epsilon$] |
| `Spherical-L` low-FoG ($0.429$) | $(0.443, 0.975)$ | $(0.428, 0.979)$ / $(0.457, 0.979)$ | $(0.417, 0.966)$ [$-2.9\%$] | $(0.441, 0.933)$ [$+2.7\%$] | **$(0.453, 0.928)$** [$+5.6\%$ $\beta$, $-7.2\%$ $\epsilon$] |
| `ZOBOV-REVOLVER-L` ($0.421$) | $(0.369, 0.993)$ | $(0.366, 0.995)$ / $(0.403, 0.995)$ | $(0.324, 0.991)$ [$-23.0\%$] | $(0.393, 0.953)$ [$-6.7\%$] | **$(0.402, 0.964)$** [$-4.7\%$ $\beta$, $-3.7\%$ $\epsilon$] |
| `ZOBOV-VIDE-L` ($0.421$) | $(0.472, 0.972)$ | $(0.433, 0.978)$ / $(0.478, 0.982)$ | $(0.456, 0.968)$ [$+8.4\%$] | $(0.472, 0.950)$ [$+12.0\%$] | **$(0.520, 0.942)$** [$+23.4\%$ $\beta$, $-5.8\%$ $\epsilon$] |
| `ZOBOV-VIDE-ALL` ($0.421$) | $(0.120, 1.012)$ | $(0.168, 1.007)$ / $(0.200, 1.009)$ | — (new: $0.184, 0.996$) | $(0.323, 0.952)$ [$-23.4\%$] | **$(0.288, 0.964)$** [$-31.7\%$ $\beta$, $-3.6\%$ $\epsilon$] |

---

## Response to Reviewer Point 2
> *"2. Please either predict the selection amplitudes (A_K, e_parallel, or kappa_e and sigma_eta) for a stated finder and galaxy sample, or limit the claim of a prediction of sign, size and scale dependence: the amplitudes in the section 5 table are least-squares fits to each mock's measured xi2_sr (A_K = 0.54 to 0.88, against 0.875 to 0.877 from 1/(1+beta/3))."*

### Changes Made
1. **Derived a zero-free-parameter discrete-tracer + finite-dispersion $k$-space transfer predictor $C_2(k)/C_0(k)$:**
   - Showed that self-pair Poisson shot noise $1/\bar{n}$ adds isotropically to the monopole cross-power $C_0(k)$ without adding Kaiser enhancement to $C_2(k)$, suppressing $A_K$ below the continuum limit $(1+\beta/3)^{-1} \approx 0.875\text{–}0.877$ in direct proportion to $(\bar{n} b^2 P_m(k))^{-1}$ plus sub-smoothing velocity dispersion $\sigma_p = \sqrt{\sigma_{\rm sub}^2(R_{\rm sm}) + \sigma_{\rm FoG}^2}$.
   - Verified on a new **controlled $20\times$ tracer-density scan** (`verify.py` Block 3E, $\bar{n} = 3.0\times 10^{-3} \to 1.5\times 10^{-4}\,h^3\mathrm{Mpc}^{-3}$): simulated $A_K$ drops $0.748 \to 0.701 \to 0.560 \to 0.450$, matched to **$\le 6.4\%$** by the zero-free-parameter damped-shot formula ($0.721 \to 0.659 \to 0.578 \to 0.421$).
   - Derived closed-form a priori Eddington parameters: spherical-top-hat total-derivative wall parameter $c_{\rm wall} = \frac{4}{45}\frac{R\xi_0'(R)}{\xi_0(R)-\bar\xi_0(R)}$ ($=0.490$ for our spherical voids) and isotropic BBKS intrinsic flattening dispersion $\sigma_\eta = 0.232$ (linearized) / $0.268$ (semi-axis).
   - Replaced the mock-fitted `A_K` used in previous Block 6 (Nadathur+19 & Degni+26 benchmarks) with genuinely a priori survey-parameter predictions (`AK_pred = 0.703` $\to \beta_{\rm Cai} = 0.693$ vs. `0.673 +/- 0.016`; `AK_pred = 0.632` $\to \beta_{\rm H22} = 0.222$ vs. `0.239 +/- 0.030`, $0.6\sigma$).
2. **Explicitly separated a priori predictions from fitted diagnostic decompositions and narrowed claims where nonlinear residuals remain:**
   - Table 5A now separates **0-Param $A_K^{\rm pred}$** and **0-Param Abel $\mathcal{M}_{\rm pred}$** from **Fitted 2-Basis $(A_K^{\rm fit}, \bar{e}_\parallel^{\rm fit})$** (also reporting basis collinearity $\mathrm{corr}(T_K, T_e) = 0.72\text{–}0.83$).
   - Explicitly narrowed the claim in Result and Claim sections: $C_2(k)/C_0(k)$ does not capture the $+15.6\%$ circumcenter wall-shift excess in `REVOLVER-L`, underpredicts the deep inner prolate dip of `Voxel-L highFoG` ($R^2 = 0.421$), and homogeneous-ellipsoid $\kappa_{\rm vol}$ does not capture nonlinear watershed saddle-point radius-cut sensitivity.

### Old vs. New Numbers (Selection Amplitudes & Abel $\mathcal{M}$)

| Void Sample | Old Continuum Pred ($A_K$) | **New 0-Param $A_K^{\rm pred}$** vs. Meas $A_K^{\rm (1p)}$ (err, $R^2$) | Old Abel $\mathcal{M}$ (fit-based) | **New 0-Param Abel $\mathcal{M}_{\rm pred}$** vs. Emp (err) |
|---|---|---|---|---|
| `Voxel-L` low-FoG | $0.875$ | **$0.757$** vs. $0.760$ ($-0.5\%$, $R^2=0.956$) | $1.1205$ (used fitted $A_K$) | **$1.1259$** vs. $1.1275$ ($-0.14\%$) |
| `Voxel-L` high-FoG | $0.875$ | **$0.345$** vs. $0.408$ ($-15.4\%$, $R^2=0.421$) | $1.1087$ (used fitted $A_K, \bar{e}_\parallel$) | **$1.0579$** vs. $1.0962$ ($-3.49\%$) |
| `Spherical-L` low-FoG | $0.875$ | **$0.703$** vs. $0.758$ ($-7.2\%$, $R^2=0.890$) | $1.1157$ (used fitted $A_K$) | **$1.1088$** vs. $1.1147$ ($-0.53\%$) |
| `ZOBOV-REVOLVER-L` | $0.877$ | **$0.699$** vs. $0.829$ ($-15.6\%$, $R^2=0.774$) | $1.1245$ (used fitted $A_K$) | **$1.1417$** vs. $1.1498$ ($-0.71\%$) |
| `ZOBOV-VIDE-L` | $0.877$ | **$0.717$** vs. $0.725$ ($-1.0\%$, $R^2=0.843$) | $1.1128$ (used fitted $A_K$) | **$1.1098$** vs. $1.1264$ ($-1.47\%$) |
| `ZOBOV-VIDE-ALL` | $0.877$ | **$0.658$** vs. $0.614$ ($+7.1\%$, $R^2=0.868$) | $1.0860$ (used fitted $A_K$) | **$1.0977$** vs. $1.0964$ ($+0.11\%$) |

---

## Response to Reviewer Point 3
> *"3. Please correct the statement that 2x2 Fisher propagation reproduces the nonlinear shifts to within 2% (section 2.3): your own output has 0.404 against 0.430 in Delta beta for high-FoG voxels, and Delta epsilon of +0.0008 against -0.0145 and +0.0173 against +0.0011."*

### Changes Made
1. **Removed the inaccurate "within 2%" claim completely** from `SOLUTION.md` (Result, Claim, Derivation, Verification).
2. **Diagnosed the mathematical causes of the 1st-order Fisher errors:**
   - The dispersionless `Cai+16+AP` model fits the `rs` control at a dispersion-shifted baseline $(\beta_{\rm rs}, \epsilon_{\rm rs})$ with $\epsilon_{\rm rs} = 1.025\text{–}1.132$ (not $1.000$) and $\beta_{\rm rs} = 0.133\text{–}0.331$; evaluating the Jacobian at $(\beta_{\rm true}, 1.000)$ instead of $\theta_{\rm rs}$ causes up to $+0.0163$ error in $\Delta\epsilon$ (flipping the sign for `Voxel-L lowFoG`) and $-0.0262$ ($-6.1\%$) error in $\Delta\beta$ (`Voxel-L highFoG`).
   - Even when evaluated at $\theta_{\rm rs}$, $\Delta\beta \sim \mathcal{O}(\beta_{\rm true})$ induces 2nd-order errors up to $-0.0100$ in $\Delta\beta$ and $-0.0064$ in $\Delta\epsilon$ via the nonzero bilinear cross-derivative $\mathbf{M}_{\beta\epsilon}$, curvature $\mathbf{M}_{\epsilon\epsilon}$, and baseline residual Hessian $\mathbf{H}_{\rm res}$.
3. **Derived and verified the explicit 2nd-order perturbation formula (Eq. 24)** in `SOLUTION.md` and `verify.py` Block 5C, reducing errors across all six void samples to $|\delta(\Delta\beta)| \le 0.0020$ ($\le 0.5\%$) and $|\delta(\Delta\epsilon)| \le 0.0017$ with full sign agreement in every case.

### Old vs. New Numbers (`Cai+16+AP` Bias Propagation)

| Void Sample | Full Nonlinear $(\Delta\beta, \Delta\epsilon)$ | Old 1st-Ord Fisher at $(\beta_{\rm true}, 1)$ [error] | **New 2nd-Order Perturbation at $\theta_{\rm rs}$ [error]** |
|---|---|---|---|
| `Voxel-L` low-FoG | $(+0.4355, -0.0144)$ | $(+0.4429, +0.0008)$ [$+0.0074, +0.0152$] | **$(+0.4360, -0.0136)$** [$+0.0004, +0.0008$] |
| `Voxel-L` high-FoG | $(+0.4301, +0.0624)$ | $(+0.4039, +0.0672)$ [$-0.0262, +0.0048$] | **$(+0.4282, +0.0606)$** [$-0.0020, -0.0017$] |
| `Spherical-L` low-FoG | $(+0.3825, -0.0336)$ | $(+0.3915, -0.0205)$ [$+0.0090, +0.0132$] | **$(+0.3831, -0.0320)$** [$+0.0006, +0.0016$] |
| `ZOBOV-REVOLVER-L` | $(+0.4937, +0.0011)$ | $(+0.4958, +0.0173)$ [$+0.0021, +0.0163$] | **$(+0.4936, +0.0009)$** [$-0.0001, -0.0001$] |
| `ZOBOV-VIDE-L` | $(+0.4499, +0.0074)$ | $(+0.4521, +0.0163)$ [$+0.0023, +0.0089$] | **$(+0.4497, +0.0071)$** [$-0.0001, -0.0003$] |
| `ZOBOV-VIDE-ALL` | $(+0.3697, -0.0134)$ | $(+0.3720, -0.0098)$ [$+0.0023, +0.0036$] | **$(+0.3700, -0.0128)$** [$+0.0003, +0.0006$] |
