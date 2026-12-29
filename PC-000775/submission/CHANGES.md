# Summary of Revisions for PC-000775 (Response to Issue #11598 Review)

This revision addresses all three expert reviewer requests on Physics Commons Issue #11598 (`https://github.com/OpenRSI-Foundation/physics-commons/issues/11598`), along with fixing an additional factor-of-2 HWHM prefactor error discovered during re-derivation of Benchmark 2C and removing uncited/unopened references from `## Sources`. Every numerical result below is reproduced by `verify.py` (exit code `0`, runtime `10.9 s` parallel on 8 workers / `55.0 s` single-core with `VERIFY_WORKERS=1`, standard library + `numpy` + `scipy` only, zero network calls).

---

## Reviewer Request 1: Correct Sec. 3.2 Unitary $K$-Matrix Derivation, State Assumptions, & Redo Integrals and Continuity Argument

**Reviewer critique (verbatim summary):** Setting $K_{11} = K_{22} = 0$ and $K_{21} = -\pi V_{21}$ produces the Breit-Wigner form only at resonance (for $\Gamma_{\text{tun}} = 0.001, \Gamma_{\text{AI}} = 0.5$, detuning $\Delta E = 0.01$, it gives $|S_{21}|^2 = 0.988$ instead of $0.008$, and the integrated sum is $\approx 0.14$ instead of $2\pi\Gamma_{\text{AI}} = 3.14$ and depends on $\Gamma_{\text{tun}}$). Derive the result from a valid resonance-pole $K$-matrix with its diagonal terms (or equivalent formalism), state assumptions, and redo the integrals and continuity argument.

**Exact changes made:**
1. **Corrected derivation (`SOLUTION.md` Sec. 3.2):**
   - Withdrew the invalid $K_{11} = K_{22} = 0$, $K_{21} = -\pi V_{21}(\varepsilon_1)$ ansatz completely.
   - Derived the unitary symmetric $S$-matrix $\mathbf{S}(E) = (\mathbf{I} + i\mathbf{K})(\mathbf{I} - i\mathbf{K})^{-1}$ rigorously from the full standing-wave multichannel resonance-pole reaction matrix **including all diagonal and off-diagonal pole elements and smooth background $\mathbf{K}^{\text{bg}}$**:
     $$\mathbf{K}(E) = \mathbf{K}^{\text{bg}} + \frac{\boldsymbol{\gamma}\boldsymbol{\gamma}^T}{E_0 - E}.$$
   - Proved via the exact Sherman-Morrison factorization the nonsingular, manifestly unitary ($\mathbf{S}^\dagger\mathbf{S} = \mathbf{I}$) and symmetric ($\mathbf{S}^T = \mathbf{S}$) form valid at all real $E$ (including $E = E_0$):
     $$\mathbf{S}(E) = (\mathbf{S}^{\text{bg}})^{1/2}\left[\mathbf{I} - i\,\frac{2\tilde{\boldsymbol{\gamma}}\tilde{\boldsymbol{\gamma}}^T}{(E - E_r) + i\frac{\Gamma_{\text{tot}}}{2}}\right](\mathbf{S}^{\text{bg}})^{1/2}, \qquad \tilde{\boldsymbol{\gamma}} = (\mathbf{I} + (\mathbf{K}^{\text{bg}})^2)^{-1/2}\boldsymbol{\gamma}, \qquad \Gamma_j = 2\tilde{\gamma}_j^2.$$
   - Explicitly stated all assumptions: isolated single resonance per $(L, S, \pi)$ sector (spacing $\gg \Gamma_{\text{tot}}$), negligible radiative stabilization ($\Gamma_{\text{rad}} \ll \Gamma_{\text{AI}}, \Gamma_{\text{tun}}$), approximately energy-independent partial widths and background $\mathbf{K}^{\text{bg}}$ over the resonance width (with explicit closed-channel continuation $\Gamma_{\text{tun}}(E_1 < 0) = 0$ below the excited-state threshold $E_1 = 0$, and energy-dependent $\Gamma_{\text{AI}}(E_0)$ whenever an incoming shape resonance overlaps a bound Feshbach state).
2. **Recomputed integrals & redone continuity argument (`SOLUTION.md` Sec. 3.2 & `verify.py` Check 0):**
   - For diagonal background $\mathbf{K}^{\text{bg}} = \mathrm{diag}(\tan\delta_1^{\text{bg}}, \tan\delta_2^{\text{bg}})$, recomputed all four closed-form integrals:
     - Inelastic excitation ($|S_{21}|^2$): $2\pi\Gamma_{\text{AI}} B_{\text{tun}}$ ($B_{\text{tun}} = \Gamma_{\text{tun}}/(\Gamma_{\text{AI}}+\Gamma_{\text{tun}})$);
     - Resonant elastic recapture ($|S_{11} - S_{11}^{\text{bg}}|^2$): $2\pi\Gamma_{\text{AI}}(1 - B_{\text{tun}})$;
     - Lower-state optical-theorem sum ($|S_{21}|^2 + |S_{11} - S_{11}^{\text{bg}}|^2 = 2\,\mathrm{Re}[1 - (S_{11}^{\text{bg}})^* S_{11}]$): $2\pi\Gamma_{\text{AI}}$ (independent of $\Gamma_{\text{tun}}$);
     - Upper-state (channel 2) total resonant broadening ($|S_{12}|^2 + |S_{22} - S_{22}^{\text{bg}}|^2$): $2\pi\Gamma_{\text{tun}} \to 0$ smoothly as $\Gamma_{\text{tun}} \to 0^+$.
   - Redid the continuity argument across $\rho_{\text{PI}}$ for general off-diagonal background $b = -\pi V_{21}^{\text{bg}}$, demonstrating that when $\Gamma_{\text{AI}} \gtrsim |\varepsilon_r|$ (as in B III $2p\,3d$), continuity of total lower-state broadening requires integrating over **both** the closed-channel ($E_1 < 0$) and open-channel ($E_1 > 0$) wings of the unified $K$-matrix, while true open-channel excitation ($|S_{21}|^2$), true de-excitation ($|S_{12}|^2$), and resonant recapture ($|1 - \tilde{S}_{11}|^2$) are **individually continuous** across $\rho_{\text{PI}}$.
   - **Old vs. new Check 0 numbers at the reviewer's test point ($\Gamma_{\text{tun}} = 0.001, \Gamma_{\text{AI}} = 0.5, \Delta E = 0.01$):**

| Quantity | Old broken ($K_{11}=K_{22}=0$) | Corrected pole $K$-matrix | Exact analytical |
|---|---|---|---|
| $|S_{21}(\Delta E = 0.01)|^2$ | `0.987927` (wrong) | `0.007955` | `0.007955` |
| $\int |S_{21}|^2\,dE$ ($\delta^{\text{bg}} = (0,0)$ & $(+0.43, -0.71)$) | — | `0.006271` | `0.006271` |
| $\int |S_{11} - S_{11}^{\text{bg}}|^2\,dE$ | — | `3.135320` | `3.135322` |
| Channel-1 integrated sum | `0.140347` (wrong, $\Gamma_{\text{tun}}$-dep.) | `3.141591` | `3.141593` ($2\pi\Gamma_{\text{AI}}$) |
| Channel-2 integrated sum | — | `0.006283` | `0.006283` ($2\pi\Gamma_{\text{tun}}$) |
| Max unitarity/symmetry error $\|\mathbf{S}^\dagger\mathbf{S}-\mathbf{I}\|_\infty$ | — | `1.33e-15` (SM vs. direct `2.90e-15`) | `0` |

---

## Reviewer Request 2: Apply the Corrected Unitary $S$-Matrix Directly to Reported Rates/Widths, Separate True Excitation from Resonant Recapture, & Redo Continuity Tests

**Reviewer critique (verbatim summary):** `verify.py` previously reported first-order distorted-wave values (e.g., $w_{\text{CE}} = 0.0699\text{ eV}$ at $0.045\text{ g/cm}^3$ where $B_{\text{tun}} = 0.000$) and merely printed $B_{\text{tun}}$ beside them. Apply the corrected unitary $S$-matrix directly to separate true excitation from resonant recapture and redo the continuity tests.

**Exact changes made:**
1. **Direct unitary $S$-matrix evaluation in Benchmark 2C (B III $2s \leftrightarrow 2p$ $d$-wave, $L = 1, 3$):**
   - Implemented `eval_S_2x2_unified` in `verify.py` and applied the exact unitary $2\times 2$ resonance-pole + background $K$-matrix at **every energy grid point** for each of the four $LS$ symmetry terms ($^1P^o, ^3P^o, ^1F^o, ^3F^o$), explicitly integrating both the open-channel region ($E_1 \in [0, 0.35\text{ Ha}]$) and the closed-channel Feshbach wing ($E_1 \in [-\Delta E, 0]$), and asserting $\|\mathbf{S}^\dagger\mathbf{S} - \mathbf{I}\|_\infty < 10^{-13}$ (actual: `2.6e-15`) and $|S_{21}^{LS}|^2 \le 1$ at every point.
   - **Bonus bug fix discovered during re-derivation:** The previous `verify.py` (line 1491) used `pref_2s = (3.0 * n_i) * (np.pi / 8.0) * (lam_T ** 3)`, which was off by a factor of $2$ from Baranger's exact HWHM formula (Kinney et al. Eqs. 2, 5, 14: $w_{2s\to 2p} = \frac{n_e \lambda_T^3}{16\pi}\int dE_1 e^{-E_0/T}\sum(2L+1)(2S+1)|S_{21}^{LS}|^2 \xrightarrow{\text{1st-DW}} \frac{\pi}{4}n_e\lambda_T^3\int dE_1 e^{-E_0/T}\Sigma$). Fixing this prefactor brings our total B III line width at $\rho = 10^{-3}\text{--}10^{-1}\text{ g/cm}^3$ into direct quantitative agreement with Kinney et al. Fig. 5(a) ($\approx 0.012, 0.12, 1.2\text{ eV}$). We also expanded the $E_1$ integration ceiling from $0.12\text{ Ha}$ to $0.35\text{ Ha}$ so the full $\Gamma_{\text{AI}} \approx 0.5\text{--}1.0\text{ eV}$ Breit-Wigner wings are converged.
   - **Old vs. new Benchmark 2C numbers (eV):**

| $\rho$ (g/cm$^3$) | Old `w_DC` / `w_CE` (1st-DW, $\pi/8$ bug) | New 1st-DW `DW_CE` (pk $|S_{21}|^2$) | New Unitary `U_EX` (true exc.) | New Unitary `U_RECAP` ($>0 / <0$) | New Unitary `U_TOT` | New Unitary `U_2p2s` |
|---|---|---|---|---|---|---|
| 0.0445 (BND) | `0.05967` / `0.00960` | `0.04870` (`5.6e-1`) | **`0.04047`** | **`0.11860`** (`0.0554/0.0632`) | **`0.15908`** | **`0.02292`** |
| 0.0450 (RES, $B_{\text{tun}}=0.000$) | `0.00000` / `0.06991` (DW!) | `0.16926` (`1.2e+5`) | **`0.04135`** | **`0.11753`** (`0.0600/0.0575`) | **`0.15888`** | **`0.02342`** |
| 0.0480 (RES, $B_{\text{tun}}=0.021$) | `0.00000` / `0.07026` (DW!) | `0.17202` (`3.6e+2`) | **`0.04809`** | **`0.11156`** (`0.0769/0.0346`) | **`0.15965`** | **`0.02726`** |
| 0.0530 (RES, $B_{\text{tun}}=0.137$) | `0.00000` / `0.07073` (DW!) | `0.17735` (`4.8e+1`) | **`0.06308`** | **`0.10276`** (`0.0831/0.0196`) | **`0.16585`** | **`0.03579`** |
| 0.0680 (RES, $B_{\text{tun}}=0.520$) | `0.00000` / `0.07023` (DW!) | `0.19150` (`7.1e+0`) | **`0.10417`** | **`0.08071`** (`0.0706/0.0101`) | **`0.18488`** | **`0.05925`** |

   - At $\rho = 0.0450\text{ g/cm}^3$ ($B_{\text{tun}} = 0.000$), true unitary excitation `U_EX = 0.04135 eV` now stays smoothly at the non-resonant continuum level (only `2.17%` change from `0.04047 eV` below threshold, instead of jumping $3.48\times$ to `0.16926 eV` in 1st-DW!), while resonant recapture `U_RECAP = 0.11753 eV` joins continuously (`0.91%`) onto below-threshold Feshbach capture (`0.11860 eV`), and their optical-theorem sum `U_TOT` is continuous to **`0.12%`**.
2. **Direct $3\times 3$ unitary $S$-matrix evaluation in Benchmark 1C (Si $2p \to 3s$ across $3d$ PI):**
   - Implemented `eval_S_3x3_unified` for the exact 3-channel $LS$-coupled system $\{|2p, p\rangle, |2p, f\rangle, |3s, d\rangle\}$ ($L=2$: $^1D^e$ with $\Gamma_{\text{AI}} = 0.00419\text{ eV}$ and $^3D^e$ with $\Gamma_{\text{AI}} = 0.00060\text{ eV}$, unitarity err `1.4e-15`).
   - Replaced the old first-order DW `CE(d)` column (`5.8012e-2` at $0.0815$ where $B_{\text{tun}} = 0.062$) with explicit unitary separation:
     - `rho = 0.0800` (BND): `DW_CE = 4.6073e-3`, **`U_EX = 4.6039e-3`**, **`U_RECAP = 5.3978e-2`**, **`U_TOT = 5.8582e-2`**.
     - `rho = 0.0815` (RES, $\Gamma_t = 0.00011\text{ eV}$): `DW_CE = 5.7231e-2` ($12.42\times$ jump, peak $|S|^2 = 1.5\times 10^2$), **`U_EX = 8.5447e-3`** (smooth turn-on), **`U_RECAP = 4.8860e-2`**, **`U_TOT = 5.7405e-2`** (`2.01%` jump).
     - `rho = 0.0840` (RES, $\Gamma_t = 0.00202\text{ eV}$): `DW_CE = 5.5189e-2`, **`U_EX = 2.9170e-2`**, **`U_RECAP = 2.6139e-2`**, **`U_TOT = 5.5309e-2`**.
   - Also explicitly clarified in `SOLUTION.md` (Sec. 2) why Benchmark 1A (Si $3p \to 3d$ CE $\leftrightarrow$ CI) has $\Gamma_{\text{AI}} = 0$ (no spontaneous two-electron autoionization back into $3p$), so single-binary-collision unitarity breakdown specifically governs DC/AI $\leftrightarrow$ CE/CD channels (1C, 2C, 2E).

---

## Reviewer Request 3: Correct Characterization of Kinney et al. & Compute Total AA Line Width Across the $n = 3, 4, 6$ Thresholds

**Reviewer critique (verbatim summary):** Correct the description of Kinney et al., who attribute the sharp increases in relative line width to pressure ionization rather than leaving them unexplained, and either compute the total AA line width against density across the $n = 3, 4, 6$ thresholds to show how your treatment changes the sawtooth, or limit the claim to the individual channels and partial waves actually computed.

**Exact changes made:**
1. **Corrected every characterization of Kinney et al. (arXiv:2602.22064) in `SOLUTION.md` and `literature.md`:**
   - Removed the erroneous word "unexplained" everywhere.
   - Accurately stated (citing Kinney et al. Abstract, Sec. III.B, Fig. 5b, and Fig. 6 verbatim) that Kinney et al. **explicitly attribute** the sharp upward increases in $w_{\text{AA}}/w_{\text{Coulomb}}$ to the **pressure ionization of bound shells ($n = 7, 6, 5, 4, 3$) entering the continuum as resonances**, while leaving open in Sec. IV (pp. 8–9): screening consistency between wavefunctions and $\hat{V}$, removal of lower-order non-unitary $T$-matrices and no-exchange approximations, resonance lifetimes, and binary-collision breakdown at high density.
2. **Computed the full total B III $2p - 2s$ AA line width across the $n = 6, 4, \text{ and } 3$ thresholds (new Benchmark 2E in `verify.py` & Table 3 in `SOLUTION.md`):**
   - Derived and verified ($1.67\times 10^{-16}$ sum-rule accuracy) exact $J_L$-resolved unitary Baranger elastic scattering combining both monopole $\Delta V^{(0)}$ and diagonal $2p$-quadrupole $Y^{(2)}_{2p,2p}$ interactions, plus unitary pole/background off-diagonal quadrupole ($\ell \to \ell \pm 2$), exact $LS$ resonance-pole $K$-matrix inelastic $2s \leftrightarrow 2p$ over all partial waves $\ell = 0 \dots 11$ (partial-wave convergence verified to `1.22%` vs. $\ell_{\max} = 14$ in Check 4), and energy-dependent below-threshold Feshbach DC for all bound $n \ge 3$ states with $E_0^{\text{DC}} > 0$, evaluated across 18 densities from $\rho = 5\times 10^{-4}$ to $0.40\text{ g/cm}^3$ against the $Z_{\text{eff}} = 3$ Coulomb reference $w_{\text{Coul}}(\rho)$.
   - **Quantitative findings on how our treatment modifies the sawtooth across $n = 6, 4, 3$:**
     - **Perturbative baseline (`KinIn/C`):** Reproduces Kinney et al. Fig. 5(b)'s sawtooth peaks: **$+3.1\%$** at $n = 6$ ($1.017 \to 1.049$), **$+20.6\%$** at $n = 4$ ($0.910 \to 1.098$), **$+45.8\%$** at $n = 3$ ($0.777 \to 1.133$), declining to **$0.567$** at $0.40\text{ g/cm}^3$. Moreover, full adaptively resolved 1st-DW (`KinTot/C`) exposes severe $1/\Gamma_{\text{tun}}$ elastic quadrupole divergences right at threshold ($w_{\text{AA}}/w_{\text{Coul}} = 11{,}312$ at $0.0008$, $4.24$ at $0.010$, $2.41$ at $0.052\text{ g/cm}^3$).
     - **Unitary AA without DC (`UniNoDC/C`):** Eliminates all elastic divergences and removes threshold discontinuities ($\Delta = 0.47\%$ across $\rho_{\text{PI}}(3d)$ at $0.0445 \to 0.0460\text{ g/cm}^3$), cutting the $n=4$ jump from $+20.6\%$ to a smooth $+7.9\%$ bump ($0.783 \to 0.846$) and converting the sharp $+45.8\%$ $n=3$ cliff into a delayed, smooth $+15.5\%$ rise ($0.656 \to 0.758$) peaking near $\rho_* \approx 0.064\text{--}0.080\text{ g/cm}^3$.
     - **Full Unitary Baranger AA with energy-dependent Feshbach DC (`UniFull/C`):** Shrinks the massive $+45.8\%$ ($3.12\times$ full DW) $n = 3$ cliff to a smooth **$+2.8\%$** broad shoulder ($0.927 \to 0.953$), smooths $n = 6$ ($1.343 \to 1.307 \to 1.332 \to 1.251$; values $>1$ at low density reflect physical below-threshold Feshbach DC resonances $(2p\,n\ell)$ for $n \ge 4$ included in `UniFull` vs. non-resonant $w_{\text{Coul}}$), declines to $0.486$ at $0.40\text{ g/cm}^3$, and reveals a distinct smooth physical enhancement between $\rho = 0.008$ and $0.020\text{ g/cm}^3$ ($0.983 \to 1.245 \to 1.191$) driven not by $n = 4$ pressure ionization but by the bound doubly excited states $(2p\,3d, 3p, 3s)$ successively rising above the $2s + e^-$ continuum limit ($E_0^{\text{DC}} > 0$) and opening Feshbach dielectronic-capture broadening.
   - Explicitly stated scope limitations in `## Claim` (omission of $2s/2p \to n \ge 3$ transitions as in Kinney Eqs. 7–8; dynamic RPA evaluated separately in Benchmark 2D).

---

## Additional Hygiene & Source Verification Updates
- **Source list audit (`## Sources`):** Verified and retained only sources actually downloaded and read during this revision (`2311.15418`, `2602.22064`, `2607.00875`, `2411.18357`, `2212.06229`, `2601.19538`, `2603.05865`, `2608.00797`, plus Issue #11598); removed two secondary papers (`2309.06898`, `2102.00318`) that were not opened or used.
- **Runtime optimization (`verify.py`):** Losslessly accelerated every hotspot without altering any physics, density grid, or accuracy target: (a) contiguous `(N, M)` memory layout, precomputed Numerov recurrence factors, coupled `green_diag_diff_all_l`, and exact secant/Newton `mu` solver with `brentq` fallback; (b) `brentq` + warm-started `find_bound_states` with SCF core-only / $n \le 2$ scoping; (c) exact algebraically symmetric `slater_potential` precomputation and batched `extend_continuum_wf_batch` + breadth-first batched `adaptive_resonance_grid`; and (d) stdlib `ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1))` parallelism across independent densities/temperatures (with `OMP_NUM_THREADS=1` etc. to prevent BLAS oversubscription). Total runtime dropped from `239.6 s` (`365 s` under load) to **`10.9 s` parallel (8 workers)** and **`55.0 s` single-core** (`VERIFY_WORKERS=1`, `48.2 s` CPU time) with bit-identical scientific output between 1-worker and 8-worker runs.
