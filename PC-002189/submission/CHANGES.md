# Changes in Revised Submission — PC-2189 (PC-002189, Issue #14915)

All three reviewer requests on GitHub issue `OpenRSI-Foundation/physics-commons#14915` have been diagnosed, resolved numerically with high-resolution radial and angular convergence, and reproduced programmatically by the revised `verify.py` (which passes all 6 modules deterministically in $\sim 2\text{--}3.5\text{ min}$—`213.2 s` under shared load, `~130 s` unloaded—under `python3 -W error` from `/tmp` with exit code `0`, stdlib + `numpy` + `scipy` only, no network access).

---

## Root Cause Shared Across Requests 1–3

The previous `verify.py` monitored only the spherical-harmonic angular spectral tail (`ltail`, top $20\%$ of harmonic degrees) and omitted any radial Chebyshev convergence diagnostic (`rtail`). In a single-domain Chebyshev discretization on $[0, 1]$, radial truncations of $N = 38\text{--}64$ place only $\sim 8\text{--}11$ nodes inside the $d = 0.04$ stratified layer $[0.96, 1.0]$ and under-resolve thin CMB radial gradients in both layer-trapped MAC modes and mantle-locked $O(\mathrm{Le}^2)$ neutral slow MC modes. In this revision:
- `verify.py` adds a radial Chebyshev spectral-tail diagnostic `cheb_rad_tail` (`rtail`, top $20\%$ of Chebyshev degrees across all fields) alongside `ltail`, and upgrades axial angular momentum $L_z$ integration from trapezoidal rule to Clenshaw–Curtis quadrature (`clenshaw_curtis_pos`).
- `MatchedSolver.solve` implements exact 4-field Schur reduction of the buoyancy field $\Theta$ and sparse 6-subblock off-diagonal operators, cutting high-$N$ solve cost and memory by $>2\times$ without approximation and enabling converged solves up to $(M, N) = (136, 160)$ well within the 5-minute runtime budget.

---

## Request 1: Converged $\widetilde{N}_0^2 = 0.10$ MAC Values and Resolution Series for All Quoted MAC Modes

**Reviewer request:** *Replace the $\widetilde{N}_0^2=0.10$ MAC values in Result 1 and §4 ($\Gamma_\eta/\langle b_r\rangle=1.144$, $2{,}774\times$, and derived torque and $\Delta\mathrm{LOD}$) with converged ones and show a resolution series for the other quoted MAC modes. The solver gave `1.144` at `(80, 56)`, `0.930` at `(92, 64)`, and `0.934` at `(104, 64)`.*

**What was changed (`SOLUTION.md` Result 1, Derivation §4, Verification §4; `verify.py` Module 5b & Module 6):**
- **$\widetilde{N}_0^2 = 0.10$ MAC mode (`N010_w0106`, $\omega = 0.106357, \sigma = -0.042682, Q = 1.2459, P = 182.6\text{ yr}$):** Reproduced the reviewer's exact non-converged sequence at low $N$—`1.1435` at `(80, 56)` (`rtail = 3.6e-2`), `0.9299` at `(92, 64)` (`rtail = 1.4e-2`), `0.9343` at `(104, 64)` (`rtail = 1.2e-2`)—and extended radial resolution to $N = 112, 144, 160$, obtaining smooth monotonic convergence: `0.9875` at `(104, 112)` $\to$ `0.9987` at `(120, 144)` $\to$ **`0.9992`** at `(120, 160)` (`0.048%` shift, `ltail = 1.3e-8, rtail = 4.6e-7`). Replaced all derived values accordingly.
- **$\widetilde{N}_0^2 = 0.36$ MAC mode (`N036_w0203`, $\omega = 0.202511, \sigma = -0.079285, Q = 1.2771, P = 95.9\text{ yr}$):** Full resolution series from `(80, 56)` (`0.8894`, `rtail = 1.9e-1`) and `(104, 64)` (`0.5384`, `rtail = 1.2e-1`) through `(104, 112)` (`1.8602`), `(120, 144)` (`2.1354`), `(120, 160)` (`2.1584`, `1.08%` $N$-shift), to **`2.1633`** at `(136, 160)` (`0.23%` $M$-shift, `ltail = 1.1e-8, rtail = 2.9e-5`). Replaced all old `(80, 56)` values.
- **$\widetilde{N}_0^2 = 0.01$ MAC modes:** The resolution series revealed that the previous submission's high-wavenumber $\omega = 0.388$ mode (`N001_w0388_prev`) was severely radially under-resolved at `(80, 56)` (`rtail = 0.19`): its $\Gamma_\eta/\langle b_r\rangle$ drops from `4.521e-2` at `(80, 56)` to `3.106e-3` at `(104, 112)` and `1.077e-3` at `(120, 144)`. We document this transparently in the resolution table and replace it as the primary $\widetilde{N}_0^2 = 0.01$ benchmark with two converged large-scale $Q > 1$ MAC modes at the Buffett frequency scale ($\omega \propto \widetilde{N}_0$):
  - `N001_w0042` ($\omega = 0.042115, \sigma = -0.019732, Q = 1.0672, P = 461.1\text{ yr}$): `8.744e-2` `(80, 56)` $\to$ `8.804e-2` `(96, 112)` $\to$ **`8.804e-2`** `(120, 128)` (`0.008%` shift, `ltail = 8.2e-9, rtail = 2.4e-7`).
  - `N001_w0058` ($\omega = 0.057768, \sigma = -0.023433, Q = 1.2326, P = 336.1\text{ yr}$): `7.090e-2` `(80, 56)` $\to$ `7.073e-2` `(96, 112)` $\to$ **`7.073e-2`** `(120, 128)` (`0.0004%` shift, `ltail = 8.0e-9, rtail = 3.4e-7`).

| Quantity | Old Value (Previous Submission) | New Converged Value (Revised) |
|---|---|---|
| $\widetilde{N}_0^2 = 0.10$ MAC $\Gamma_\eta/\langle b_r\rangle$ | `1.144` at `(80, 56)` | **`0.9992`** at `(120, 160)` (`0.9987` at `(120, 144)`) |
| $\widetilde{N}_0^2 = 0.10$ MAC $\omega, \sigma, Q$ | `0.1061, -0.0434, 1.22` | **`0.10636, -0.04268, 1.246`** |
| $\widetilde{N}_0^2 = 0.10$ MAC $\Gamma_\eta/\lvert u_\phi\rvert_{\max}$ | `0.1124` | **`0.1019`** |
| $\widetilde{N}_0^2 = 0.10$ MAC ratio vs. neutral MC | `2,774×` (vs. `4.12e-4`) | **`1,105×`** global (vs. `9.045e-4`) / **`23,874×`** matched `[0.10, 0.20]` |
| $\widetilde{N}_0^2 = 0.10$ MAC $\Gamma_\eta$, $\Delta\mathrm{LOD}$ ($100\text{ nT}$) | `1.53e16 N m`, `0.235 ms` | **`1.340e16 N m`**, **`0.205 ms`** |
| $\widetilde{N}_0^2 = 0.36$ MAC $\Gamma_\eta/\langle b_r\rangle$ | `0.889` at `(80, 56)` | **`2.1633`** at `(136, 160)` (`2.1584` at `(120, 160)`) |
| $\widetilde{N}_0^2 = 0.36$ MAC $\omega, \sigma, Q, \Gamma_\eta/u$ | `0.2032, -0.0694, 1.46, 0.1359` | **`0.20251, -0.07929, 1.277, 0.0746`** |
| $\widetilde{N}_0^2 = 0.36$ MAC ratio vs. neutral MC | `2,157×` (vs. `4.12e-4`) | **`2,392×`** global / **`1.17e5×`** matched `[0.20, 0.40]` |
| $\widetilde{N}_0^2 = 0.36$ MAC $\Gamma_\eta$, $\Delta\mathrm{LOD}$ ($100\text{ nT}$) | *(not tabulated)* | **`2.902e16 N m`**, **`0.233 ms`** |
| $\widetilde{N}_0^2 = 0.01$ MAC primary mode | `w=0.3898, Q=1.87, 4.52e-2` *(drops to `1.08e-3` at `(120, 144)`)* | **`w=0.04212, Q=1.067, 8.804e-2`** (`97.3×` global; `1.181e15 N m`, `45.6 us`) & **`w=0.05777, Q=1.233, 7.073e-2`** (`78.2×` global / `259×` matched) |

---

## Request 2: Baseline MAC-to-Neutral Ratio Under the Same Definition & Documented Neutral Slow-MC Spectrum Sweeps

**Reviewer request:** *Support the statement that the enhancement "persists and strengthens" by computing the MAC-to-neutral torque ratio at the Seuren baseline with the same definition (the `10²×` in Derivation §4 had no computation behind it in `verify.py`), and take the neutral comparator and the claim that all neutral slow MC modes are overdamped from a documented sweep of the spectrum, not a few eigenvalues near two targets (`verify.py` Module 4, `k=4`).*

**What was changed (`SOLUTION.md` Result 1, Derivation §4, Verification §3–4; `verify.py` Modules 4c, 4d, 5c):**
- **Documented Seuren-baseline neutral slow-MC sweep (Module 4c):** Replaced the uncomputed baseline comparator with a 13-target $\times k=16$ sweep at `(80, 72)` across $\omega \in [0.005, 2.0]$ (plus an `(88, 80)` peak check), filtered to `ltail < 1e-3, rtail < 1e-3, res < 1e-5`. Found **$n = 74$** distinct converged neutral slow MC modes over $\omega \in [0.0007, 1.8345]$: **all strictly overdamped** ($\max Q = 0.796$, $\max Q = 0.721$ for $\omega < 1$), with global torque peak **$\Gamma_\eta/\langle b_r\rangle = 1.0219\times 10^{-3}$** at $\omega = 0.25335, \sigma = -0.20452, Q = 0.619$ (`rel diff = 0.00e+00` at `(88, 80)`), plus five documented frequency-band maxima.
- **Documented Earth-core neutral slow-MC sweep (Module 4d):** Replaced the old two-target `k=4` check at `(80, 50)` (whose `4.12e-4` at $\omega = 0.1485$ was radially under-resolved) with a two-stage sweep combining 10 targets $\times k=16$ at `(80, 64)` and 7 higher-resolution targets across `(96, 104)`, `(104, 112)`, and `(120, 128)` up to $\omega = 0.70$, strictly filtered to `ltail < 1e-3, rtail < 5e-4, res < 1e-6`. Found **$n = 101$** distinct strictly converged neutral slow MC modes over $\omega \in [0.00074, 0.6351]$: **all strictly overdamped** ($\max Q = 0.8931 < 1$), with global torque peak **$\Gamma_\eta/\langle b_r\rangle = 9.0453\times 10^{-4}$** at $\omega = 0.02535, \sigma = -0.02045, Q = 0.620$ (`rel diff = 0.00e+00` at `(104, 112)`—the $10\times$-downshifted magnetostrophic partner of Seuren's peak mode), and five documented frequency-band maxima (`9.045e-4`, `2.732e-4`, `4.185e-5`, `1.851e-5`, `4.243e-6`).
- **Direct baseline MAC-to-neutral computation (Module 5c):** Computed Seuren-baseline stratified modes at $\widetilde{N}_0^2 = 0.01, 0.10, 0.36, 1.00$ (`Ek = 2e-9, Em = 1e-7, Le = 1e-3, Pr = 1, thermal_diff = True`, verified across `(64, 72) -> (80, 96)` / `(96, 112)`) using the **identical physical L2-RMS definition**, replacing the unsupported `10²×` assertion in Derivation §4 with the computed side-by-side table:

| $\widetilde{N}_0^2$ | Seuren Baseline MAC / Global Neutral (Matched) | Earth Core MAC / Global Neutral (Matched) | Strengthening Factor (Global) |
|---:|---:|---:|---:|
| $0.01$ | **`0.98×`** ($Q = 0.494 < 1$, no $Q>1$ MAC) | **`97.3×`** ($Q=1.067, \omega=0.0421$) / **`78.2×`** (`259×` matched, $Q=1.233$) | **`99×`** (onset threshold lowered $100\times$) |
| $0.10$ | **`4.36×`** ($Q = 0.646 < 1$, no converged $Q>1$ MAC) | **`1,105×`** (**`23,874×`** matched, $Q=1.246, \omega=0.1064$) | **`253×`** |
| $0.36$ | **`43.6×`** (`315×` matched, $Q=1.146$; decadal `23.7×`, $Q=0.873$) | **`2,392×`** (**`1.17e5×`** matched, $Q=1.277, \omega=0.2025$) | **`55×`** (`101×` vs. decadal) |
| $1.00$ | **`135.6×`** (`978×` matched, $Q=1.083$, reference baseline) | *(not needed; weak stratification already reaches $10^3\text{--}10^5\times$)* | — |

---

## Request 3: Fix $\mathrm{Le} = 10^{-5}$ Neutral-Mode Convergence, $|\lambda L_z|/|\Gamma_\eta|$ Balance, and $O(\mathrm{Le}^2)$ Verification

**Reviewer request:** *Fix the $\mathrm{Le}=10^{-5}$ point in the §3 neutral-mode table: its $|\lambda L_z|/|\Gamma_\eta|=0.80$ contradicts "holds to $<0.2\%$", and at `(64, 44)` and `(80, 44)` the reviewer obtained `1.06` and `1.17` with $\Gamma_\eta/\langle b_r\rangle$ of `2.8e-6` and `2.6e-6`, so the `99.9×` $O(\mathrm{Le}^2)$ verification is not converged.*

**What was changed (`SOLUTION.md` Result 4, Derivation §4, Verification §3; `verify.py` Modules 4a & 4b):**
- **Diagnosis & resolution convergence at $\mathrm{Le} = 10^{-5}$ (Module 4a):** Reproduced the previous `(48, 38)` failure (`Geta/br = 3.7537e-6`, `|lam*Lz|/|Geta| = 0.79786`, phase error `+22.6°`, `rtail = 1.0e-4`) and both of the reviewer's low-$N$ points—`(64, 44)` (`2.8078e-6`, `1.06315`) and `(80, 44)` (`2.5549e-6`, `1.16819`)—showing that increasing $M$ at fixed low $N$ worsens the radial-under-resolution overshoot of the mantle-locked $O(\mathrm{Le}^2)$ CMB boundary gradient. Increasing $N$ to `80, 100, 120` (with Clenshaw–Curtis $L_z$ quadrature) achieves smooth convergence to **`Geta/br = 2.9925e-6`** and **`|lam*Lz|/|Geta| = 1.00007`** (`0.000°` phase error, `ltail = 4.6e-11, rtail = 9.6e-11`) at `(64, 120)` (and `2.9914e-6`, `1.00042` at `(56, 100)`).
- **Converged 8-point $\mathrm{Le}$ sweep and honest $O(\mathrm{Le}^2)$ verification (Module 4b):** Replaced the 3-point `(48, 38)` table with an 8-point converged sweep at `(56, 100)` over $\mathrm{Le} \in [5\times 10^{-6}, 10^{-3}]$:
  - Global angular momentum balance $|\lambda L_z|/|\Gamma_\eta| = 1$ holds to **`<0.05%`** across $\mathrm{Le} = 10^{-3} \to 10^{-5}$ (`1.00000` to `1.00042`; `1.00007` at `(64, 120)`) and **`<0.17%`** down to $\mathrm{Le} = 5\times 10^{-6}$ (`1.00169`).
  - Replaced the non-converged `99.9×` claim for $\mathrm{Le} = 10^{-4} \to 10^{-5}$: the converged drop is **`124.9×`** (`3.7366e-4 -> 2.9914e-6`) because $\mathrm{Le} = 10^{-4}$ sits on the $\mathrm{Le}_* \approx 1.1\times 10^{-4}$ crossover shoulder where $\operatorname{Re}\hat{\lambda} < 0$ produces a mild resonant peak near $\mathrm{Le} = 3\times 10^{-4}$ (`9.6336e-4`); the old `99.9×` resulted from accidental cancellation between radial under-resolution at $N = 38$ and this shoulder.
  - Verified the asymptotic $O(\mathrm{Le}^2)$ law directly deep below $\mathrm{Le}_*$ via the local log-log exponent $p = d\ln(\Gamma_\eta/\langle b_r\rangle)/d\ln\mathrm{Le}$, which converges monotonically to **`2.00`**: `+2.2346` ($10^{-4}\to 5\times 10^{-5}$) $\to$ `+2.0773` $\to$ `+2.0309` $\to$ `+2.0113` ($2\times 10^{-5}\to 10^{-5}$) $\to$ **`+2.0045`** ($10^{-5}\to 5\times 10^{-6}$).

| Quantity | Old Value (`(48, 38)`) | New Converged Value (`(56, 100)` / `(64, 120)`) |
|---|---|---|
| $\mathrm{Le}=10^{-5}$ $\Gamma_\eta/\langle b_r\rangle$ | `3.754e-6` | **`2.9914e-6`** (`(56, 100)`) / **`2.9925e-6`** (`(64, 120)`) |
| $\mathrm{Le}=10^{-5}$ $\lvert\lambda L_z\rvert/\lvert\Gamma_\eta\rvert$ | `0.7989` (trapezoidal; `0.79786` CC, phase error `+22.6°`) | **`1.00042`** (`(56, 100)`) / **`1.00007`** (`0.000°`, `(64, 120)`) |
| $\mathrm{Le}=10^{-4} \to 10^{-5}$ drop | `99.9×` *(unconverged cancellation)* | **`124.9×`** *(crossover-shoulder drop)* |
| Deep $O(\mathrm{Le}^2)$ local exponent $p$ | *(not measured)* | **`2.077 -> 2.031 -> 2.011 -> 2.005`** ($\mathrm{Le} = 5\times 10^{-5} \to 5\times 10^{-6}$) |

---

## Additional Audit & Quality Improvements

- **Stratified Earth TA convergence (Module 5a):** Upgraded from `(44, 40)` (`870 -> 186 -> 45`) to converged `(80, 96)` and `(96, 112)` runs (`872.0 -> 357.5 -> 151.8–208.3` in $\Gamma_\eta/\langle b_r\rangle$; $\Gamma_\eta/|u_\phi|_{\max} = 0.05443 \to 0.05507 \to 0.05169$), confirming the $2.44\times$ ($\widetilde{N}_0^2=0.10$) and $4\text{--}6\times$ ($\widetilde{N}_0^2=1.0$) drops in $\Gamma_\eta/\langle b_r\rangle$ while noting the near-resonant TA–MAC hybridization sensitivity of $b_r$ at $\widetilde{N}_0^2=1.0$.
- **Prandtl/Schmidt invariance (Module 5d):** Re-verified on the converged $\widetilde{N}_0^2=0.10$ MAC mode at `(104, 112)` (`Pr=1` vs. `Sc=100`: `1.15e-7`; vs. adiabatic: `1.16e-7`, updating previous `2.22e-7`).
- **Source hygiene (`SOLUTION.md` Sources & Comparison):** Restricted `## Sources` strictly to directly opened publications and public code (`arXiv:2510.23361`, Jault et al. 2026 HAL/JGR DOI, `arXiv:1604.04525`, `arXiv:2308.15912`, and `https://github.com/repepo/kore` `bin/utils4pp.py`), removing references to un-opened Zenodo archive line numbers, and updated the Physics Commons history note to cite issue `#14915`.
- **Deterministic, fast, warning-free `verify.py`:** Fixed ARPACK starting vectors (`rng = np.random.default_rng(12345)`), enforced single-threaded BLAS per parallel `spawn` worker with cgroup-aware worker counts, eliminated the duplicate `(104, 112)` adiabatic solve in Module 5d, and verified bare `python3 -W error verify.py` (tested from `/tmp`) exits `0` in **`~140 s`** unloaded (`213.2 s` under shared load) with zero warnings.
