# Revision Summary for PC-000475 (PC-475, Issue #11567)

This revision addresses all three reviewer requests on Issue #11567 in both `SOLUTION.md` and `verify.py`. All new numbers below are reproduced programmatically by `verify.py` (Python 3, `numpy`/`scipy` only, no network access, exit code `0`, runtime `~35 s`).

---

## Reviewer Request 1: Fix `l_min` Lower Limit in Theorem 2 of `verify.py` and Update All Dependent Numbers, Assertions, and Conclusions

### Root cause and code fix
- In the previous `verify.py`, `two_band_C_over_T` started the 3D Landau-level sum at `l_min = max(0, int(np.floor((E_F - u_span)/hwc)) - 2)`. That skipped occupied Landau levels $0 \le l < l_{\min}$ whose $k_z$-dispersing subbands $(l+\tfrac{1}{2})\hbar\omega_c + \frac{\hbar^2 k_z^2}{2m^*} - E_F = 0$ still cross the Fermi energy at large $k_z$, causing both a systematic underestimate of mean $C_{\rm el}/T$ and spurious step-discontinuity oscillations whenever $l_{\min}(B)$ jumped with $B$ (most severely at $T = 1.5\text{ K}$, where the artifact inflated the apparent amplitude by $\sim 37\times$ at $\Delta_I = 2.0\text{ meV}$ and $\sim 20\times$ at $\Delta_I = 1.0\text{ meV}$).
- **Fix in `verify.py`:** The sum now starts strictly at **`l = 0`** up to `l_max = int(np.ceil((E_F + u_span)/hwc)) + 5`, with $k_z$ integration over the full support where $|\xi_l(k_z)| \le \sqrt{E_{\rm cut}^2 - \Delta_{\rm half}^2}$ ($E_{\rm cut} = \max(40\,k_B T, \Delta_{\rm half} + 30\,k_B T)$).
- **Convergence and analytical cross-check:**
  - Doubling the cutoff (`E_cut = 80 k_B T`, `l_pad = 30`) changes $C_{\rm el}/T$ at $B = 40\text{ T}$ by $<2.0\times 10^{-13}$ across all $\Delta_I \in \{0.0, 0.4, 1.0, 2.0\}\text{ meV}$ and $T \in \{0.8, 1.5\}\text{ K}$.
  - We derived the exact Matsubara / Bessel–Poisson identity for the gapped Lifshitz–Kosevich thermal factor $R_T^{\rm gap}(z, d)$ (verified to $5.2\times 10^{-12}$, and $-\partial_z^2 R_T^{\rm gap}$ vs. Fourier integral to $1.1\times 10^{-14}$). The fixed $l = 0$ direct 3D Landau-sum oscillations match this closed-form analytical gapped LK expression to 4–6 significant digits (`dir/LK = 0.9996–1.0000`) across all tested $(\Delta_I, T)$.
  - All numbers are reported on both the previous 26-point $B \in [38.9, 41.4]\text{ T}$ grid (confirming every reviewer check value) and a converged 101-point grid (eliminating $\sim 1.5\%$ peak-sampling error).

### Old vs. new numbers (Theorem 2, 3D symmetric two-band model, $F = 670\text{ T}, m^* = 6.6\,m_e, B \in [38.9, 41.4]\text{ T}$)

| Quantity ($\text{mJ mol}^{-1}\text{K}^{-2}$ unless noted) | Previous (`l_min` bug, 26-pt) | Revised (`l = 0`, 26-pt) | Revised (`l = 0`, 101-pt) |
|---|---:|---:|---:|
| **$\Delta_I = 2.0\text{ meV}$:** mean $C_{\rm el}/T$ ($0.8\text{ K}$) | $1.314\times 10^{-3}$ | $2.077\times 10^{-3}$ | $2.077\times 10^{-3}$ |
| $\Delta_I = 2.0\text{ meV}$: p2p $\Delta C/T$ ($0.8\text{ K}$) | $3.541\times 10^{-5}$ | $3.505\times 10^{-5}$ | $3.559\times 10^{-5}$ |
| $\Delta_I = 2.0\text{ meV}$: p2p $\Delta C/T$ ($1.2\text{ K}$) | $3.358\times 10^{-4}$ | $3.284\times 10^{-4}$ | $3.336\times 10^{-4}$ |
| $\Delta_I = 2.0\text{ meV}$: p2p $\Delta C/T$ ($1.5\text{ K}$) | $1.487\times 10^{-2}$ | $4.011\times 10^{-4}$ | $4.078\times 10^{-4}$ |
| $\Delta_I = 2.0\text{ meV}$: p2p $\Delta C/T$ ($2.0\text{ K}$) | $1.424\times 10^{-4}$ | $1.272\times 10^{-4}$ | $1.297\times 10^{-4}$ |
| $\Delta_I = 2.0\text{ meV}$: p2p $\Delta C/T$ ($3.0\text{ K}$) | $1.940\times 10^{-4}$ | $1.940\times 10^{-4}$ | $1.969\times 10^{-4}$ |
| $\Delta_I = 2.0\text{ meV}$: ratio $\text{p2p}(1.5\text{ K})/\text{p2p}(0.8\text{ K})$ | **$420.0\times$** (artifact) | **$11.44\times$** | **$11.46\times$** |
| $\Delta_I = 2.0\text{ meV}$: shortfall vs. $0.5$ at $0.8\text{ K}$ | $14{,}121\times$ | $14{,}264\times$ | $14{,}047\times$ |
| **$\Delta_I = 1.0\text{ meV}$:** mean $C_{\rm el}/T$ ($0.8\text{ K}$) | $3.657\times 10^{-1}$ | $5.748\times 10^{-1}$ | $5.748\times 10^{-1}$ |
| $\Delta_I = 1.0\text{ meV}$: p2p $\Delta C/T$ ($0.8\text{ K}$) | $2.996\times 10^{-2}$ | $3.059\times 10^{-2}$ | $3.105\times 10^{-2}$ |
| $\Delta_I = 1.0\text{ meV}$: p2p $\Delta C/T$ ($1.2\text{ K}$) | $3.202\times 10^{-2}$ | $3.183\times 10^{-2}$ | $3.233\times 10^{-2}$ |
| $\Delta_I = 1.0\text{ meV}$: p2p $\Delta C/T$ ($1.5\text{ K}$) | $1.508\times 10^{-1}$ | $7.419\times 10^{-3}$ | $7.556\times 10^{-3}$ |
| $\Delta_I = 1.0\text{ meV}$: p2p $\Delta C/T$ ($2.0\text{ K}$) | $1.626\times 10^{-2}$ | $1.632\times 10^{-2}$ | $1.656\times 10^{-2}$ |
| $\Delta_I = 1.0\text{ meV}$: ratio $\text{p2p}(1.5\text{ K})/\text{p2p}(0.8\text{ K})$ | **$5.0\times$** (grows; artifact) | **$0.24\times$** (**falls $4.12\times$**) | **$0.24\times$** (**falls $4.11\times$**) |
| $\Delta_I = 1.0\text{ meV}$: shortfall vs. $0.5$ at $0.8\text{ K}$ | $16.7\times$ | $16.3\times$ | $16.1\times$ |
| **$\Delta_I = 0.4\text{ meV}$** (new): p2p ($0.8, 1.2, 1.5\text{ K}$) | *(not reported)* | $0.435,\ 0.115,\ 0.246$ | $0.444,\ 0.117,\ 0.249$ |
| **$\Delta_I = 0.0\text{ meV}$** (gapless, new): p2p ($0.8, 1.2, 1.5\text{ K}$) | *(not reported)* | $0.637,\ 0.764,\ 0.633$ | $0.645,\ 0.776,\ 0.641$ |

- The unexpected drop at $\Delta_I = 1.0\text{ meV}$ between $0.8\text{ K}$ and $1.5\text{ K}$ is explained analytically by our closed-form gapped LK formula: $-\partial_z^2 R_T^{\rm gap}(z, d)$ crosses zero at a gap-dependent $\pi$-phase-shift temperature $T_\pi(\Delta_I) = 1.591\text{ K}$ for $\Delta_I = 1.0\text{ meV}$ (and $1.082\text{ K}$ for $0.4\text{ meV}$, $2.194\text{ K}$ for $2.0\text{ meV}$), causing the oscillation to dip near $1.5\text{ K}$ before rebounding at $2.0\text{ K}$.
- Every assertion in `verify.py` and every number/conclusion in `SOLUTION.md` has been updated to these corrected values.

---

## Reviewer Request 2: Narrow the Overbroad Claim on Clean Gapped Correlated Insulators, Justify the Gap Range (8 meV vs. 2 meV in Mizzi *et al.*), and Add Explicit SmB₆ Calculations

### Withdrawn / narrowed claim and updated mechanism summary
- **Withdrawn:** The previous claim that Theorem 2 *"rules out all clean gapped correlated insulators (mechanism II) for heat-capacity QOs in YbB₁₂ (Chen 2025) and SmB₆ (LaBarre 2022)"* has been withdrawn from the Result, Derivation, Compound-by-Compound Synthesis, Which Open Part, and Comparison sections of `SOLUTION.md`.
- **Replaced with conditional statement:** Theorem 2 now explicitly states that clean gapped two-band correlated insulators are **conditionally excluded in YbB₁₂ provided the bulk high-field full gap remains in its experimentally inferred range $\Delta_I \gtrsim 1.05\text{--}2.24\text{ meV}$ at $40\text{ T}$**, while **explicitly acknowledging** that if the true bulk gap at $40\text{ T}$ collapsed below $\Delta_I \lesssim 0.5\text{ meV}$, the same clean symmetric 3D two-band model yields $\Delta C_{\rm p2p}/T = 0.444\text{ mJ mol}^{-1}\text{K}^{-2}$ at $\Delta_I = 0.4\text{ meV}, T = 0.8\text{ K}$ (comparable to Chen *et al.*'s $0.5\text{ mJ mol}^{-1}\text{K}^{-2}$, though constrained by a $\pi$-node at $T_\pi = 1.08\text{ K}$). We also note explicitly that Theorem 2 does not rule out correlated charge-gapped models that host gapless neutral excitations or subgap spectral weight.

### Reconciliation of Mizzi *et al.*'s (2024) gap values (8 meV vs. 2 meV vs. 1.05–1.43 meV)
- **Zero-field thermodynamic/optical gap ($\Delta_0 \sim 8\text{ meV}$ in Mizzi main text):** Mizzi *et al.* (`arXiv:2303.04214`, main text p. 5, Eq. 4) deduce a zero-field RQL **half-gap** $\Delta_0 \sim 8\text{ meV}$ (full gap $2\Delta_0 \sim 16\text{ meV}$, matching the zero-field Kondo/optical gap $E_g \approx 15\text{ meV}$ reported in Xiang *et al.* 2021 and cited in Mizzi *et al.* 2024).
- **Origin of the $2.0\text{ meV}$ benchmark at $40\text{ T}$:** Under Mizzi *et al.*'s linear Zeeman gap-closure relation $2\Delta_{\rm eff}(B) = 2\Delta_0(1 - B/H_{\rm IM})$ (SI Eq. 204) with $H_{\rm IM} = 46.5\text{ T}$ (Chen *et al.* 2025 Fig. 4b), the field-reduced thermodynamic full gap at $B = 40\text{ T}$ is **$2.24\text{ meV}$** (from $16\text{ meV}$) or **$2.10\text{ meV}$** (from $15\text{ meV}$), directly motivating the $\Delta_I = 2.0\text{ meV}$ benchmark.
- **High-field transport activation gap at $40\text{--}44.5\text{ T}$:** Mizzi *et al.* Fig. 1(c) and SI Sec. VII directly measure $E_a \approx 6.1\text{--}8.3\text{ K}$ ($0.53\text{--}0.72\text{ meV}$) over $40\text{--}44.5\text{ T}$ (deviating upward from linear Zeeman closure), which under their intrinsic midgap definition $2E_a = (E_C^\uparrow-\mu)-(E_V^\downarrow-\mu)$ (SI Eq. 198) yields a full transport gap **$\Delta_{\rm tr} = 2E_a \approx 1.05\text{--}1.43\text{ meV}$** (with the single-activation edge $0.53\text{--}0.72\text{ meV}$ also explicitly evaluated as a caveat).

### Full gap scan, critical thresholds, and model-sensitivity analysis added
- **Critical thresholds at $T = 0.8\text{ K}$ (vs. $0.5\text{ mJ mol}^{-1}\text{K}^{-2}$):**
  - Clean 3D ($N_p = 1, r = 1, T_D = 0$): drops below $50\%$ ($<0.25$) for $\Delta_I > 0.60\text{ meV}$ and below $10\%$ ($<0.05$) for $\Delta_I > 0.92\text{ meV}$ (shortfall $21.8\times$ at $1.05\text{ meV}$, $411\times$ at $1.50\text{ meV}$, $14{,}047\times$ at $2.00\text{ meV}$, $8.14\times 10^4\times$ at $2.24\text{ meV}$, $5.76\times 10^{24}\times$ at $8.0\text{ meV}$).
  - With realistic Dingle broadening $T_D = 0.3\text{ K}$: $<10\%$ for $\Delta_I > 0.79\text{ meV}$.
  - Even for a clean pure-2D cylinder ($\gamma = 3.8\text{ mJ mol}^{-1}\text{K}^{-2}, T_D = 0$) or $N_p = 6$ identical 3D pockets: $<50\%$ for $\Delta_I > 0.96\text{ meV}$, $<10\%$ for $\Delta_I > 1.22\text{ meV}$ (still $3.50\times$ below $0.5$ at $1.05\text{ meV}$, $2{,}268\times$ below at $2.0\text{ meV}$, and $1.31\times 10^4\times$ below at $2.24\text{ meV}$).
  - **Heavy-$f$ band asymmetry ($r = m_c/m_f < 1$, fixed $m_c = 6.6\,m_e$):** Direct $l = 0$ quadrature shows the symmetric $r = 1$ case is the *most favorable* limit: at $r = 0.2$ ($m_f = 33\,m_e$), even $\Delta_I = 0.4\text{ meV}$ falls to $9.21\times 10^{-2}$, $\Delta_I = 1.0\text{ meV}$ falls to $1.95\times 10^{-4}$, and $\Delta_I = 2.0\text{ meV}$ falls to $3.81\times 10^{-9}\text{ mJ mol}^{-1}\text{K}^{-2}$.

### Explicit SmB₆ heat-capacity and torque calculations added
- Because SmB₆ retains an activated bulk charge gap $\Delta_I \ge 3.5\text{ meV}$ ($40\text{ K}$) essentially unchanged up to $45\text{ T}$ (Tan *et al.* 2015 Fig. 1B), we added explicit gapped two-band evaluations for SmB₆ in both `SOLUTION.md` and `verify.py`:
  - **LaBarre *et al.* (2022) flux-grown SmB₆ heat capacity:** At $\Delta_I = 3.5\text{ meV}$, Fig. 5b ($16\text{ T}, 0.58\text{ K}, m^*=4.7\,m_e$) gives $\tilde C_{\rm semi} = 1.56\times 10^{-17}\text{ mJ mol}^{-1}\text{K}^{-1}$ ($1.28\times 10^{16}\times$ below $0.20$) and Fig. 4 ($11.9\text{ T}, 0.518\text{ K}, m^*=6.6\,m_e$) gives $6.95\times 10^{-27}$ ($2.16\times 10^{24}\times$ below $0.015$); even at $\Delta_I = 1.0\text{ meV}$ shortfalls remain $3{,}960\times$ and $2.60\times 10^5\times$.
  - **Tan *et al.* (2015) FZ SmB₆ torque below $1\text{ K}$:** Evaluating the converged asymmetric Matsubara dHvA factor at both the $330\text{ T}$ ($30\text{ T}, m^* = 0.18\,m_e$) and $\alpha$ $11\text{ kT}$ ($35\text{ T}, m^* = 0.60\,m_e$) orbits for $r \in \{1.0, 0.2\}$ and $\Delta_I \in \{3.5, 7.0\}\text{ meV}$ yields $R(0.03\text{ K})/R(1.0\text{ K}) = 1.000000$ (within $<10^{-7}$)—exponential low-$T$ saturation unable to produce Tan *et al.*'s $\sim 6\times$ low-$T$ upturn.

---

## Reviewer Request 3: Remove the Unsupported Monotonic-Decay Claim for Chen *et al.* (2025) and Perform a Like-for-Like Comparison with Measured Amplitudes

### Removal of the unsupported claim
- Direct inspection of Chen *et al.*'s full LaTeX source (`arXiv:2501.07471`, `HeatCapacityYbB12.tex`) confirmed that the paper **never** claims monotonic amplitude decay from $0.8\text{ K}$ to $3.0\text{ K}$. Moreover, as the reviewer noted, the heat-capacity LK factor $-R_T''(z)$ changes sign at $z_\pi = 1.6061$, making the **gapless limit** ($\Delta_I = 0$) of our own model non-monotonic ($0.645, 0.776, 0.641\text{ mJ mol}^{-1}\text{K}^{-2}$ at $0.8, 1.2, 1.5\text{ K}$ on the 101-pt grid; $0.637, 0.764, 0.633$ on the 26-pt grid).
- Every assertion that Chen *et al.*'s amplitude "decays monotonically from $0.8\text{ K}$ to $3.0\text{ K}$" or that gapped bands are ruled out by "opposite $T$-slope over $0.8\text{--}1.5\text{ K}$" has been **completely removed** from `SOLUTION.md` and `verify.py`.

### Like-for-like 9-temperature comparison with Chen *et al.* Fig. 3(a)
- We extracted the vector curves directly from Chen *et al.*'s OriginLab EPS figure (`Figure3.eps`, cross-checked at $0.80\text{ K}$ against Extended Data Fig. 2 `SFigure2.eps` to $0.001\text{ mJ mol}^{-1}\text{K}^{-2}$: $0.6510$ vs. $0.6522\text{ mJ mol}^{-1}\text{K}^{-2}$) and extracted the fundamental $F = 670\text{ T}$ peak-to-peak amplitude $2A_1(T)$ over $B \in [37.0, 41.4]\text{ T}$ (with linear $1/B$ background subtraction to remove the high-field I–M onset tail above $2.2\text{ K}$) across **all 9 measured temperatures** ($0.80, 0.93, 1.30, 1.45, 1.80, 2.20, 2.40, 2.67, 3.00\text{ K}$), comparing like-for-like against the same $2A_1(670\text{ T})$ quantity from gapless 3D LK ($T_D = 0$ and $0.3\text{ K}$) and gapped two-band models ($\Delta_I = 0.4, 1.0, 2.0\text{ meV}$):
  - **Chen *et al.* Fig. 3(a) $2A_1$ (normalized to $0.80\text{ K}$):** `0.550 (1.00x), 0.546 (0.99x), 0.355 (0.64x), 0.315 (0.57x), 0.309 (0.56x), 0.211 (0.38x), 0.116 (0.21x), 0.064 (0.12x), 0.050 (0.09x)` (while individual $n=17$ peak-to-valley actually rises slightly from $0.651$ at $0.80\text{ K}$ to $0.668$ at $0.93\text{ K}$, and $n=16$ stays nearly flat at $0.45\text{--}0.49$ across $0.80\text{--}1.30\text{ K}$, accompanied by a continuous $-192^\circ$ phase drift from $0.80$ to $2.40\text{ K}$).
  - **Gapless 3D LK ($m^* = 6.6\,m_e$, $T_D = 0$):** rises from `0.412 (1.00x)` at $0.80\text{ K}$ to `0.639 (1.55x)` at $1.30\text{ K}$, then decays to `0.041 (0.10x)` at $3.00\text{ K}$ (demonstrating transparent tension with Chen *et al.*'s $0.80\text{--}1.30\text{ K}$ fundamental amplitude as well as the Theorem 3 phase drift).
  - **Gapped two-band models:**
    - $\Delta_I = 2.0\text{ meV}$ rises $10.53\times$ by $1.45\text{ K}$, dips near $T_\pi = 2.19\text{ K}$, and rebounds to $5.03\times$ at $3.00\text{ K}$ (vs. Chen *et al.*'s $0.09\times$), on top of its $14{,}047\times$ magnitude shortfall at $0.80\text{ K}$.
    - $\Delta_I = 1.0\text{ meV}$ drops to $0.30\times$ at $1.45\text{ K}$ near $T_\pi = 1.59\text{ K}$ and rebounds to $0.57\times$ at $2.20\text{ K}$, retaining $0.30\times$ at $3.00\text{ K}$ (on top of its $16.1\times$ magnitude shortfall at $0.80\text{ K}$).
    - $\Delta_I = 0.4\text{ meV}$ drops $>50\%$ between $0.80\text{ K}$ (`0.348`) and $0.93\text{ K}$ (`0.165`, $0.47\times$) approaching $T_\pi = 1.08\text{ K}$ and then rebounds to `0.205` ($0.59\times$) at $1.45\text{ K}$, distinct from Chen *et al.*'s flat $0.80\text{--}0.93\text{ K}$ pair (`0.550` vs. `0.546`).
