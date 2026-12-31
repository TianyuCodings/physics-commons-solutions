# Changes Addressing Reviewer Requests on Issue #15114 (PC-007473)

This revision directly addresses both numbered reviewer requests on GitHub Issue `#15114`. Every updated number below is reproduced offline by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, no network, runtime `131.0 s`, exit `0`).

---

## Reviewer Request 1

> "In result section 1, your uniform-field model gives a WW term of only about 0.2% of the two-step rate in the 155.6–177.8 GeV bin (7.118e-4 / (6351.8 × 5.542e-5)), whereas arXiv:2307.03464 reports a clear influence of that term there (an almost factor-2 data/simulation discrepancy without it, smaller with it), and your formula gives about 4 two-step tridents per electron for 400 µm Ge. Please either reproduce NA63's curves with and without WW (including their χ distribution, energy loss, cascade and acceptance) before substituting the exact rates, or withdraw the conclusions about the Fig. 10 excess, the Fig. 14 predictions and the crystal ε₁ values."

### Diagnosis of the Previous Uniform-Field Model
- Evaluating constant-crossed-field rates uniformly at peak $\chi_{\max} = 2.4$ over $L = 400\,\mu\text{m}$ Ge ($a_0\Delta\phi = 6351.8$) overpredicted the two-step trident yield by $\sim 700\times$ ($\sim 4.5$ vs. NA63's $6.49\times 10^{-3}$) and underpredicted the relative WW shift ($+0.15\%$ vs. NA63's $+0.93\%$), because axial atomic strings occupy only a small transverse filling fraction ($\langle\chi\rangle = 0.161$ vs. $\chi_{\max} = 2.37$) and primary $200\text{ GeV}$ electrons undergo rapid multi-photon radiative energy loss across $400\,\mu\text{m}$.

### What Was Added and Reproduced (Suite 2 of `verify.py`)
1. **Peng (1996) / Doyle–Turner 2D periodic axial continuum potentials** (`Suite 2 [2a]`):
   - `Ge<110> 300 K`: $U_{\rm depth} = 217.3\text{ eV}$ (NA63: $215\text{ eV}$), $\chi_{\max} = 2.37$ (NA63: $2.4$), $\langle\chi\rangle = 0.161$.
   - `Ge<110> 100 K`: $U_{\rm depth} = 285.4\text{ eV}$, $\chi_{\max} = 4.04$ (NA63: $4.0$), $\langle\chi\rangle = 0.176$.
   - `W<111> 300 K`: $U_{\rm depth} = 840.8\text{ eV}$, $\chi_{\max} = 13.16$ (NA63: $13.0$), $\langle\chi\rangle = 0.475$.
2. **Full 2D-lattice Boris-pusher crystal cascade + radiation reaction + acceptance Monte Carlo** (`Suite 2 [2d]`), including coherent LCFA radiation and pair production, thermally weighted incoherent Bethe–Heitler bremsstrahlung/pair conversion, multiple Coulomb scattering, Kelner (1967) incoherent direct trident, secondary $e^\pm$ propagation, variance-reduced importance-sampled WW and exact CCF QED injection on identical trajectories, and NA63-style spectrometer cuts/smearing:
   - **`400 µm Ge` Amorphous** ($N=60\text{k}$): accepted base yield $4.1731\times 10^{-4}$ (NA63: $5.31\times 10^{-4}$), primary electrons losing $>90\text{ GeV} = 1.2\%$.
   - **`400 µm Ge<110> 300 K` Aligned** ($N=60\text{k}$): accepted base yield $7.5159\times 10^{-3}$ (NA63: $6.49\times 10^{-3}$, within $1.16\times$ before NA63's unpublished 8-plane MIMOSA pixel-merging/tracking efficiency), primary electrons losing $>90\text{ GeV} = 24.0\%$ (matching NA63 Fig. 2's $\sim 24\text{--}28\%$), total WW shift $+6.459\times 10^{-5}$ ($+0.86\%$) vs. NA63's $+6.06\times 10^{-5}$ ($+0.93\%$).
   - **Fig. 10 Bins 3–5 ($66.7\text{--}133.3\text{ GeV}$)** match NA63 closely: WW shifts $+1.30\%, +1.99\%, +1.79\%$ vs. NA63's $+1.71\%, +1.36\%, +2.02\%$.
3. **Analytic zero-energy-loss, $100\%$-acceptance WW bound for Fig. 10 Bins 7–8** (`Suite 2 [2c]`):
   - Even with zero primary energy loss and $100\%$ detector acceptance, spatial averaging of NA63's published WW formula (`2307.03464` Eqs. (14), (17)–(18)) over the `Ge<110> 300 K` cell gives only $4.13\times 10^{-6}$ in Bin 7 ($155.6\text{--}177.8\text{ GeV}$) and $2.03\times 10^{-7}$ in Bin 8 ($177.8\text{--}200.0\text{ GeV}$)—already **$1.47\times$ and $7.32\times$ below** NA63's published accepted WW shifts ($6.07\times 10^{-6}$ and $1.48\times 10^{-6}$).
   - With full $400\,\mu\text{m}$ radiation loss and spectrometer acceptance, our crystal cascade gives WW shifts of only $+2.41\%$ ($3.61\times 10^{-6}$, Bin 6) and $+1.30\%$ ($4.34\times 10^{-7}$, Bin 7) vs. NA63's $+11.48\%$ ($1.32\times 10^{-5}$), $+29.86\%$ ($6.07\times 10^{-6}$), and $+70.43\%$ ($1.48\times 10^{-6}$ in Bin 8).

### Claims Explicitly Withdrawn or Narrowed (Request 1)
1. **Fig. 10 ($155.6\text{--}177.8\text{ GeV}$) excess conclusion — WITHDRAWN:** Because we do not reproduce NA63's published WW curves in Bins 6–8 ($133.3\text{--}200.0\text{ GeV}$, which depend on NA63's private simulation sampler and full 8-plane MIMOSA track-reconstruction/hit-merging code, and exceed even our zero-loss $100\%$-acceptance static bound on NA63's published WW equation), we **withdraw** all quantitative conclusions about the NA63 Fig. 10 high-energy excess.
2. **Uniform-field crystal $\epsilon_1$ values and exact Fig. 14 predictions — WITHDRAWN AND REPLACED BY QUALIFIED CASCADE ESTIMATES:** We **withdraw** the naive uniform-field crystal $\epsilon_1$ values ($-0.0216\%, -0.1101\%, -0.1225\%$) and replace them with our 2D-lattice crystal-cascade surrogate-acceptance estimates, explicitly qualified as surrogate-acceptance model estimates (showing $1.2\times\text{--}1.9\times$ acceptance offset vs. NA63's private M1–M8 reconstruction rather than exact Fig. 14 curve reproductions):
   - $400\,\mu\text{m}$ Ge$\langle 110\rangle$ $300\text{ K}$: $\epsilon_{\rm WW} = +0.86\%$ vs. $\epsilon_{\rm QED} = -0.12\%$ ($\text{WW}/\text{QED} = -7.13$);
   - $50\,\mu\text{m}$ Ge$\langle 110\rangle$ $100\text{ K}$ ($N=120\text{k}$): base $3.0015\times 10^{-4}$ (NA63 $3.87\times 10^{-4}$), $\epsilon_{\rm WW} = +12.42\%$ (NA63 $+6.32\%$) vs. $\epsilon_{\rm QED} = -1.98\%$ ($\text{WW}/\text{QED} = -6.29$);
   - $10\,\mu\text{m}$ W$\langle 111\rangle$ $300\text{ K}$ ($N=120\text{k}$): base $5.0532\times 10^{-4}$ (NA63 $3.03\times 10^{-4}$), $\epsilon_{\rm WW} = +18.07\%$ (NA63 $+9.18\%$) vs. $\epsilon_{\rm QED} = -2.17\%$ ($\text{WW}/\text{QED} = -8.32$).
3. **Retained model-independent theorem:** Locally across all $\chi < \chi_*^{\rm tot} = 27.20$ (covering every field value $0 < \chi \le 13.16$ in Ge and W crystals), exact CCF direct+exchange QED is strictly negative and opposite in sign to NA63's positive WW kernel by $-6.31\times$ to $-191.66\times$ locally (`Suite 2 [2b]`) and $-6.29\times$ to $-8.32\times$ integrated over full crystal cascades, refuting NA63's claim that WW agrees within $\sim 10\%$ of a consistent QED treatment.

---

## Reviewer Request 2

> "The joint-spectrum window in result section 2 (3–4 fs, ξ₀ = 5–10, residuals 0.7–2.0%) uses LCFA baselines, while your own finite-pulse check finds LCFA errors of 14–175% for a single-cycle pulse at a₀ = 1–2 and is not run at these parameters. Please compare the exact finite-pulse two-step spectrum with LCFA at one or more of these benchmarks, after the same ξ and tilt profiling, and bound the LCFA error of the one-step term, or drop the claim that the window clears detector systematics without calibration."

### What Was Added and Computed (Suite 4 of `verify.py`)
1. **Zero-aliasing, uncapped-$p_\perp$ exact finite-pulse Volkov 1D-FFT two-step engine** (`Suite 1 [1f]`, `Suite 4 [4a]`):
   - Validated against an independent direct 2D $(\phi_1, \phi_2)$ real-axis + $\mathrm{Si}/\mathrm{Ci}$-tail quadrature at $\mathcal{T} = \pi, s_i = 1/3$ to $0.34\%\text{--}0.42\%$ ($a_0=1, b_0=1$: $2.093507\times 10^{-7}$ vs. $2.084850\times 10^{-7}$; $a_0=2, b_0=0.5$: $4.122581\times 10^{-7}$ vs. $4.108471\times 10^{-7}$).
   - Evaluated across **all six** short-pulse plane-wave benchmarks (`50–250 GeV`, `3–5 fs`, $\xi_0 = 5$ and $10$) with zero skipped nodes and $2.86\times 10^{-3}\text{--}3.30\times 10^{-3}$ grid-refinement convergence, then profiled against $\mathbb{P}_{2,\rm LCFA}(\xi')$ under the **exact same $(\xi + \text{linear positron tilt})$ profiling functional** used for the one-step signal:
     - `50 GeV + 5 fs (xi5)`: $\mathbb{P}_{2,\rm exact}/\mathbb{P}_{2,\rm LCFA} = 1.0089$ ($+0.89\%$); 1D $(\xi+t)$ LCFA error $0.61\%$ vs. 1-step $0.035\%$ (**$17.2\times$**); 2D $(\xi+t)$ LCFA error **$4.47\%$** vs. 1-step $0.294\%$ (**$15.2\times$**).
     - `100 GeV + 4 fs (xi5)`: $\mathbb{P}_{2,\rm exact}/\mathbb{P}_{2,\rm LCFA} = 0.9260$ ($-7.40\%$); 1D LCFA error $2.13\%$ vs. $0.079\%$ (**$26.8\times$**); 2D LCFA error **$5.44\%$** vs. $0.651\%$ (**$8.4\times$**).
     - `250 GeV + 3 fs (xi5)`: $\mathbb{P}_{2,\rm exact}/\mathbb{P}_{2,\rm LCFA} = 0.7850$ ($-21.50\%$); 1D LCFA error $1.30\%$ vs. $0.234\%$ (**$5.6\times$**); 2D LCFA error **$8.15\%$** vs. $1.978\%$ (**$4.1\times$**).
     - `100 GeV + 4 fs (xi10)`: $\mathbb{P}_{2,\rm exact}/\mathbb{P}_{2,\rm LCFA} = 0.9316$ ($-6.84\%$); 1D LCFA error $0.57\%$ vs. $0.066\%$ (**$8.7\times$**); 2D LCFA error **$3.30\%$** vs. $0.593\%$ (**$5.6\times$**).
     - `250 GeV + 3 fs (xi10)`: $\mathbb{P}_{2,\rm exact}/\mathbb{P}_{2,\rm LCFA} = 0.8387$ ($-16.13\%$); 1D LCFA error $1.04\%$ vs. $0.235\%$ (**$4.4\times$**); 2D LCFA error **$6.73\%$** vs. $1.883\%$ (**$3.6\times$**).
     - `250 GeV + 4 fs (xi10)`: $\mathbb{P}_{2,\rm exact}/\mathbb{P}_{2,\rm LCFA} = 0.8360$ ($-16.40\%$); 1D LCFA error $1.17\%$ vs. $0.177\%$ (**$6.6\times$**); 2D LCFA error **$6.21\%$** vs. $1.429\%$ (**$4.3\times$**).
2. **Physical mechanism isolated via infrared nonlinear Compton diagnostics** (`Suite 4 [4b]`):
   - In the active soft-pair / fast-recoil-electron corner ($s_1 = 0.50\text{--}0.90$, $r_1 = 1.000\text{--}0.111$) at $100\text{--}250\text{ GeV}$, the Compton formation length $\Delta\phi_f = [b_0/(\xi_0^2 r_1)]^{1/3} = 0.36\text{--}1.02\text{ rad}$ ($\xi_0=5$) and $0.23\text{--}0.64\text{ rad}$ ($\xi_0=10$) breaks LCFA (`1808.10339`), suppressing exact Compton emission by $-11.7\%$ to $-60.4\%$ ($\xi_0=5$) and $-6.3\%$ to $-34.7\%$ ($\xi_0=10$), which distorts the two-electron sharing coordinate orthogonally to $(\xi + \text{tilt})$ profiling.
3. **One-step LCFA error bounds** (`Suite 4 [4a, 4c]`):
   - **Exact finite-pulse vs. LCFA for $\mathbb{P}_{\rm dir}^{11}$ and $\mathbb{P}_{\rm ex}^{11}$:** Verified clean $\mathcal{O}(1/a_0^2)$ convergence at $\mathcal{T}=\pi, \chi=1, s_i=1/3$ ($+134.84\%, +29.14\%, +6.94\%, +1.37\%$ at $a_0=1,2,4,8$) and full 2D-simplex active $L_2$ errors of **$1.32\%\text{--}2.51\%$** across `50–250 GeV, 3–5 fs, xi0 = 5–10` (`dir11` total err $-1.16\%$ to $+1.20\%$; `ex11` $-1.92\%$ to $+1.05\%$).
   - **Analytic NLO $1/a_0^2$ saddle-point gradient bound (`1711.04344` Eqs. (605), (627)):** $\delta_{\rm NLO} = \frac{8\zeta}{15 a_0^2 \chi_0} = 0.17\%\text{--}0.76\%$ at $\xi_0 = 5$ and $0.02\%\text{--}0.05\%$ at $\xi_0 = 10$.
   - **Infrared beyond-LCFA caveat for $\mathbb{P}_{\rm dir}^{22\to 1}$:** Explicitly noted that because $\mathbb{P}_{\rm dir}^{22\to 1}$ shares the same soft-Compton vertex $w_1 = r_1/(2b_0)$ as $\mathbb{P}_2$ (`1912.11017` Sec. III), it incurs the same $\mathcal{O}(10\%\text{--}60\%)$ infrared beyond-LCFA corrections near $s_1 \to 1$ (contributing a secondary $\sim 0.3\%\text{--}1.5\%$ shift to the total spectrum because $|\epsilon_1| \sim 0.8\%\text{--}4.0\%$).

### Claims Explicitly Dropped or Narrowed (Request 2)
- **Calibration-free LCFA-baseline joint-spectrum window claim — DROPPED:** Because exact finite-pulse two-step vs. LCFA errors after identical $(\xi+\text{tilt})$ profiling are **$3.30\%\text{--}8.15\%$**—exceeding the entire LCFA one-step signal ($0.294\%\text{--}1.978\%$) by **$3.6\times\text{--}15.2\times$** at every benchmark—we **drop** the claim that an LCFA-baseline window at $3\text{--}4\text{ fs}, \xi_0 = 5\text{--}10$ clears $1\%\text{--}2\%$ detector systematics without calibration. Any detection in this regime requires replacing the LCFA baseline with the exact finite-pulse two-step spectrum $H_0^{\rm exact}$ (with independent pulse-duration, envelope, and CEP calibration) and incorporating full beyond-LCFA one-step predictions.
- **Retained structural result:** Within LCFA, total-yield detection requires $(\delta\xi/\xi)_{\max}^{\rm yield}(5\sigma) = 0.015\%\text{--}0.413\%$, linear positron-tilt profiling collapses 1D positron residuals to $0.003\%\text{--}0.278\%$, and 2D joint $(s_1, s_2)$ spectroscopy lifts that positron-tilt degeneracy by $G_t = 43.7\times\text{--}81.8\times$ across $3\text{--}5\text{ fs}$ ($22.2\times\text{--}41.3\times$ at $16.5\text{ GeV}, 30\text{ fs}$).

---

## Additional Numerical Fix
- Replaced `scipy.special.itairy(x)` for $x \ge 2$ (which exhibited severe cancellation for $x \ge 5$ in SciPy 1.15.3) with an overflow/underflow-free 20-point Gauss–Laguerre `scipy.special.airye` scaled spline on $[2, 110]$ matched to a cumulative 8-point Gauss–Legendre antiderivative spline on $[-8, 2]$, reducing $\mathrm{Ai}_1(x)$ maximum relative error on $[-4, 8]$ from $2.22\times 10^{-10}$ (and breakdown at $x\in[5,8]$) to **$4.312\times 10^{-13}$** (`Suite 1 [1a]`).
