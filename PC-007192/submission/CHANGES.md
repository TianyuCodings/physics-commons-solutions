# Revision Summary for PC-007192 (`PC-7192`, Issue `#15104`)

This revision addresses both numbered reviewer requests on `OpenRSI-Foundation/physics-commons#15104` in full, and updates [`verify.py`](verify.py) and [`SOLUTION.md`](SOLUTION.md) so that every reported number is reproduced cleanly under `numpy 2.2.6` and `scipy 1.15.3` (exit code `0`, runtime `153.2 s`).

---

## Reviewer Request 1

> *"1. Please include the frequency-dependent crust-resonance slippage in the combined models of verify.py (S5a, S5b, S6, S8, S9 and the cooling runs with Ekman damping, which now use a constant S_c = 0.055 via 'elastic_offres') and update the counts, or remove the statement that the unified boundary includes crustal torsional resonances."*

### How It Was Addressed

1. **Switched all combined static models (`S5a`, `S5b`, `S6`, `S8a`, `S8b`, `S9a`, `S9b`) to frequency-dependent GR-shifted crust-resonance slippage $\mathcal{S}_c(\nu)$ (`ekman_mode="elastic"`):**
   - `verify.py` now evaluates $\mathcal{S}_c(\nu)$ with the GR-shifted fundamental crustal torsional resonance $\nu_1^{\rm GR} = (\Delta_{\rm coord}/\Delta_{\rm prop})[e^{\nu_{\rm cc}}/(1-\omega(r_{\rm cc}))]\nu_1^{\rm Newt}$ across all five benchmark stars (`BSk24 1.4`: `488.6 Hz`, `BSk24 1.8`: `657.8 Hz`, `APR 1.8`: `828.3 Hz`, `FSU2H 1.7`: `504.2 Hz`, `TM1C 1.8`: `517.6 Hz`).
   - Added a full 3-way sensitivity table directly in Suite 5 of `verify.py` comparing (i) regularized resonant $\mathcal{S}_c(\nu)$ (`ekman_mode="elastic"`), (ii) constant off-resonant $\mathcal{S}_c = 0.055$ (`ekman_mode="elastic_offres"`), and (iii) the full analytical Glampedakis & Andersson (2006, `astro-ph/0411750`) Eqs. (1116)–(1118) expression (`ekman_mode="ga06_exact"`).

   | Model | Previous (`S_c = 0.055`) | Revised (`S_c(nu)`, resonant) | Cross-check (`GA06 Eq. 1116`) | Physical change |
   | :--- | :---: | :---: | :---: | :--- |
   | `S5a` (`BSk24 1.4`, TTav, ALS) | `11/20` fid, `12/20` env, `3/5` MSP | **`11/20` fid, `13/20` env, `3/5` MSP** | `11/20` fid, `13/20` env, `3/5` MSP | `SAX J1748.9-2021` ($442\,$Hz) stabilized in envelope on lower wing of $\nu_1^{\rm GR}=488.6\,$Hz ($\mathcal{S}_c=0.158$; GA06: $0.153$) |
   | `S5b` (`APR 1.8`, TTav, ALS) | `13/20` fid, `14/20` env, `3/5` MSP | `13/20` fid, `14/20` env, `3/5` MSP | `13/20` fid, `14/20` env, `3/5` MSP | Unchanged: $\nu_1^{\rm GR}=828.3\,$Hz exceeds all observed spins |
   | `S6` (`APR 1.8`, $T_{cn}=8.5\times 10^8\,$K) | `14/20` fid, `17/20` env, `3/5` MSP | `14/20` fid, `17/20` env, `3/5` MSP | `14/20` fid, `17/20` env, `3/5` MSP | Unchanged: $\nu_1^{\rm GR}=828.3\,$Hz exceeds all observed spins |
   | `S8a` (`FSU2H 1.7`, Unified GR) | `17/20` fid, `18/20` env, `3/5` MSP | **`18/20` fid, `18/20` env, `3/5` MSP** | `17/20` fid, `18/20` env, `3/5` MSP | `KS 1731-260` ($524\,$Hz) stabilized at fiducial $T$ on upper wing of $\nu_1^{\rm GR}=504.2\,$Hz ($\mathcal{S}_c=0.369$; GA06: $0.253$, marginally unstable at fiducial $T$, stable in envelope) |
   | `S8b` (`TM1C 1.8`, Unified GR) | `17/20` fid, `18/20` env, `3/5` MSP | **`18/20` fid, `18/20` env, `3/5` MSP** | `18/20` fid, `18/20` env, `3/5` MSP | `KS 1731-260` ($524\,$Hz) stabilized at fiducial $T$ adjacent to $\nu_1^{\rm GR}=517.6\,$Hz ($\mathcal{S}_c=0.949$; GA06: $0.634$) |
   | `S9a` (`FSU2H 1.7`, $\mathcal{B}_{\rm eff}=1.0\times 10^{-3}$) | `20/20` fid, `20/20` env, `3/5` MSP | `20/20` fid, `20/20` env, `3/5` MSP | `20/20` fid, `20/20` env, `3/5` MSP | Unchanged |
   | `S9b` (`FSU2H 1.7`, $\mathcal{B}_{\rm eff}=2.5\times 10^{-3}$) | `20/20` fid, `20/20` env, `5/5` MSP | `20/20` fid, `20/20` env, `5/5` MSP | `20/20` fid, `20/20` env, `5/5` MSP | Unchanged |

   The residual unstable set for unified GR (`S8a`, `S8b`) remains identically `IGR J00291+5934` ($599\,$Hz), `MXB 1659-298` ($567\,$Hz), `PSR J1748-2446ad` ($716.4\,$Hz), and `PSR J0952-0607` ($709.2\,$Hz) for both fiducial temperatures and $[T_{\rm acc}, T_{\rm Fe}]$ envelopes.

2. **Included exact continuous analytical $\mathcal{S}_c(\nu)^2$ in all Ekman-enabled cooling runs (`M3`, `M3b`, `M4`, `M5`):**
   - Refactored `build_rate_interpolators()` so smooth non-Ekman rates ($\tau_{\rm MF}^{-1} + \tau_\eta^{-1} + \tau_{\mathcal{D}}^{-1} + \tau_{\rm BV}^{-1}$) and rigid-Ekman rates ($\tau_{\rm Ek,rigid}^{-1}$) are interpolated on the $(\nu, \log_{10} T^\infty)$ grid while the exact continuous analytical frequency-dependent slippage $\mathcal{S}_c(\nu)^2$ is evaluated at every instantaneous $\nu(t)$ inside the ODE right-hand side (avoiding any grid aliasing of narrow torsional resonances).
   - Added `M3b` (`BSk24 1.4`, $\nu_1^{\rm GR} = 488.6\,$Hz) alongside its off-resonant control `M3b-offres` ($\mathcal{S}_c = 0.055$) to demonstrate the dynamical **crust-resonance spin-down barrier**:

   | Cooling model (`716.4 Hz, 2.0e8 K -> 10^8 yr`) | $\alpha_{\rm sat} = 10^{-4}$ ($\nu_f$, $T_f^\infty$) | $\alpha_{\rm sat} = 10^{-6}$ ($\nu_f$, $T_f^\infty$) |
   | :--- | :---: | :---: |
   | `M1`: GR Hyp BV Only (`FSU2H 1.7`) | `715.8 Hz`, `7.40e7 K` | `715.8 Hz`, `7.35e7 K` |
   | `M2`: Newt SF $npe\mu$ (`APR 1.8`, TTav) | `60.0 Hz`, `2.74e8 K` | `431.3 Hz`, `3.28e8 K` |
   | `M3`: GR SF+Ek(res) (`APR 1.8`, ALS, $\nu_1^{\rm GR}=828.3\,$Hz) | `280.1 Hz`, `1.32e7 K` | `408.6 Hz`, `3.20e8 K` |
   | **`M3b`: GR SF+Ek(res) (`BSk24 1.4`, ALS, $\nu_1^{\rm GR}=488.6\,$Hz)** | **`497.3 Hz`, `1.32e7 K`** | **`497.6 Hz`, `1.36e7 K`** |
   | `M3b-offres`: `BSk24 1.4` (const $\mathcal{S}_c = 0.055$) | `259.4 Hz`, `1.32e7 K` | `394.7 Hz`, `3.14e8 K` |
   | `M4`: UNIFIED GR (`FSU2H 1.7`, ALS, Ek res) | `715.9 Hz`, `7.05e7 K` | `715.9 Hz`, `7.00e7 K` |
   | `M5`: UNIFIED GR + $\mathcal{B}_{\rm eff}=2.5\times 10^{-3}$ (`FSU2H 1.7`, Ek res) | `716.4 Hz`, `1.32e7 K` | `716.4 Hz`, `1.32e7 K` |

---

## Reviewer Request 2

> *"2. Please demonstrate grid convergence of the low-frequency Ekman factor in Result 3 or withdraw it: verify.py with numpy 2.2.6 and scipy 1.15.3 stops at the 20 Hz assertion (3.03 instead of 9.09), and 50, 80, 110 and 160 core points give about 9.4, 2.7, 3.0 and 0.7."*

### Root-Cause Diagnosis

Reproducing the exact reviewer test under `numpy 2.2.6` and `scipy 1.15.3` identified three distinct numerical causes of the 20 Hz failure and non-monotonic grid dependence (`~9.4, 2.7, 3.03, ~0.7`):

1. **Primary bug — machine-roundoff tail node miscounting (overtone swapping):** At $\nu = 20\,$Hz, the fundamental Airy-localized GR $r$-mode $T_m(r)$ decays exponentially into the deep core down to floating-point roundoff ($\sim 10^{-16}$). The previous node counter `np.sum(np.diff(np.sign(Tm[2:nc])) != 0)` counted spurious machine-epsilon sign flips in the exponentially suppressed inner-core tail, misclassifying the true nodeless fundamental mode ($\sigma_1 \approx -0.10965$, $\mathcal{F}_{\rm Ek}^{\rm GR} \approx 9.05$) as having 1–6 nodes depending on `n_core` and LAPACK/BLAS instruction ordering. Sorting by `(nodes, -sigma1)` then selected the 1st radial overtone ($\mathcal{F}_{\rm Ek}^{\rm GR} = 2.68$ at `nc=80`, `3.03` at `nc=110`) or 2nd overtone ($\sim 0.7$ at `nc=160`).
2. **Secondary bug — core buoyancy smeared across the crust–core interface:** In the first crust cell `i = nc - 1` (`[r_cc, r_cc + dr_crust]`), midpoint averaging `0.5 * (G2[nc-1] + G2[nc])` smeared the nonzero core Schwarzschild discriminant $A(r_{\rm cc}^-) \ne 0$ into the barotropic crust ($A = 0$), introducing an $O(\Delta r_{\rm crust}/\Omega^2)$ discontinuity at $r_{\rm cc}$.
3. **Secondary bug — unresolved muon threshold $r_\mu$ on uniform grids:** In `BSk24 1.4`, the muon onset $r_\mu = 11.222\,$km lies just $0.323\,$km inside $r_{\rm cc} = 11.544\,$km, with a $\sqrt{r_\mu - r}$ cusp in $A(r)$ on the inner side and a steep $14\times$ increase in $|A(r)|$ across $[r_\mu, r_{\rm cc}]$. Uniform grids with `nc = 50..160` place only 1–4 cells across $[r_\mu, r_{\rm cc}]$ with $r_\mu$ landing off-grid.

### Fixes & Demonstrated $O(h^2)$ Grid Convergence

1. **Fixed the standard solver (`solve_normal_rmodes` & `solve_superfluid_rmodes`):**
   - Replaced raw sign-change counting with thresholded physical node counting (`_count_physical_nodes`, ignoring machine-roundoff tails $|T_m| \le 10^{-4}\max|T_m|$).
   - Replaced the smeared `i = nc - 1` cell average with exact crust-side barotropic limits ($A(r_{\rm cc}^+) = 0$ and smooth analytical `bsk24_cs2_crust(rho)`).
   - On the reviewer's exact uniform grids (`n_core = 50, 80, 110, 160`, `n_crust = 30`), Suite 2 now produces smooth, nodeless (`nodes = 0`) values monotonically approaching the continuum limit:
     - `nc = 50`: $\sigma_1 = -0.10851$, $\mathcal{F}_{\rm Ek}^{\rm GR} = 9.998$
     - `nc = 80`: $\sigma_1 = -0.10919$, $\mathcal{F}_{\rm Ek}^{\rm GR} = 9.819$
     - `nc = 110`: $\sigma_1 = -0.10948$, $\mathcal{F}_{\rm Ek}^{\rm GR} = 9.565$
     - `nc = 160`: $\sigma_1 = -0.10946$, $\mathcal{F}_{\rm Ek}^{\rm GR} = 9.343$

2. **Added exact multi-domain $O(h^2)$ cell-midpoint convergence verification in Suite 2 (`solve_normal_multidomain_o2`):**
   - Places $r_\mu$ and $r_{\rm cc}$ as exact domain interfaces with quadratic grading $r = r_\mu - (r_\mu - r_0) u^2$ on $[r_0, r_\mu]$ to render the $\sqrt{r_\mu - r}$ cusp smooth in $u$, solving via exact sparse shift-invert LU factorization across five successive grid doublings ($N_{\rm core} = 56, 112, 224, 448, 896$) for **both** crust boundary conditions:

   | $\nu$ [Hz] | Boundary condition | $\sigma_1$ ($N_{\rm core}=896$) | $\mathcal{F}_{\rm Ek}^{\rm GR}$ ($56 \to 112 \to 224 \to 448 \to 896$) | Rel. change ($448\to 896$) | $O(h^2)$ ratio |
   | :---: | :--- | :---: | :--- | :---: | :---: |
   | `20` | Fluid crust (elastic baseline) | `-0.1096544` | `8.9614 -> 9.0360 -> 9.0456 -> 9.0486 -> 9.0493` | `0.0075%` | `4.44` |
   | `50` | Fluid crust (elastic baseline) | `-0.1242504` | `3.8036 -> 3.8266 -> 3.8291 -> 3.8299 -> 3.8300` | `0.0046%` | `4.50` |
   | `200` | Fluid crust (elastic baseline) | `-0.1480285` | `1.0115 -> 1.0125 -> 1.0126 -> 1.0126 -> 1.0126` | `0.0006%` | `4.60` |
   | `500` | Fluid crust (elastic baseline) | `-0.1623549` | `0.7910 -> 0.7911 -> 0.7911 -> 0.7911 -> 0.7911` | `0.0000%` | `2.85` |
   | `700` | Fluid crust (elastic baseline) | `-0.1752648` | `0.7705 -> 0.7704 -> 0.7704 -> 0.7704 -> 0.7704` | `0.0001%` | `3.81` |
   | `20` | Rigid crust core-only ($\xi(r_{\rm cc})=0$) | `-0.1149313` | `6.9631 -> 6.9616 -> 6.9611 -> 6.9610 -> 6.9609` | `0.0005%` | `3.83` |
   | `50` | Rigid crust core-only ($\xi(r_{\rm cc})=0$) | `-0.1284000` | `3.1260 -> 3.1263 -> 3.1263 -> 3.1264 -> 3.1264` | `0.0000%` | `5.59` |
   | `200` | Rigid crust core-only ($\xi(r_{\rm cc})=0$) | `-0.1489591` | `0.9959 -> 0.9958 -> 0.9958 -> 0.9958 -> 0.9958` | `0.0001%` | `3.88` |
   | `500` | Rigid crust core-only ($\xi(r_{\rm cc})=0$) | `-0.1579152` | `0.8094 -> 0.8094 -> 0.8093 -> 0.8093 -> 0.8093` | `0.0001%` | `4.01` |
   | `700` | Rigid crust core-only ($\xi(r_{\rm cc})=0$) | `-0.1650380` | `0.7916 -> 0.7915 -> 0.7915 -> 0.7915 -> 0.7915` | `0.0001%` | `4.02` |

   This confirms that the non-monotonic GR Ekman crossover in Result 3 is genuinely physical and rigorously grid-converged under both boundary conditions, updating the converged fluid-crust benchmark from `9.088 -> 3.971 -> 1.016 -> 0.792 -> 0.771` to **`9.0493 -> 3.8300 -> 1.0126 -> 0.7911 -> 0.7704`** (and rigid-crust core-only **`6.9609 -> 3.1264 -> 0.9958 -> 0.8093 -> 0.7915`**).

---

## Additional Numerical & Documentation Improvements

- **Eliminated EOS second-derivative finite-difference cancellation noise:** Replaced the numerical 2nd finite differences (`h_p = 1e-6 * n_p` in `APREOS.core_thermo` and `1e-5 * n_p` in `BSk24EOS.core_thermo`, which had up to 31% and 1.5% outer-core roundoff error in $M_{pp}$, respectively) with exact closed-form analytical / exact spline derivatives. This eliminated numerical jitter in `APR 1.8` mutual-friction estimates (updating `IGR J00291+5934` on `APR 1.8` from $\mathcal{B}_{\min}^{\rm GR} = 6.98\times 10^{-5}$ to `7.25e-5` and `PSR J1748-2446ad` on `APR 1.8` from `3.42e-4` to `3.52e-4`; overall GR mutual-friction boost `19.0--122.0x` and $\mathcal{B}_{\min}$ reduction `14.4--79.5x`) and ensured full reproducibility across ODE tolerances and BLAS/LAPACK builds.
- **Exact sparse shift-invert eigensolver & caching:** Used banded sparse LU shift-invert `LinearOperator` (matching dense QZ `scipy.linalg.eig` to machine precision, with automatic dense QZ fallback) plus cached temperature-dependent entrainment and $\beta_{\rm MF}(r,T)$ profiles so the expanded verification suite (now including the 5-level $O(h^2)$ convergence table for both BCs, 3-way crust-slippage sensitivity table, and `M3b` + `M3b-offres` cooling comparison) completes in **`153.2 s`** (well under the 5-minute limit).
- **Sources & literature comparison updated:** Added Dong (2021, MNRAS **500**, 1505, `arXiv:2101.06626`) to `## Sources` and `## Comparison with known results`, removed local workspace paths from `## Sources`, and updated `## Comparison with known results` to reference this revision of issue `#15104`.
