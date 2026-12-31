# Revision Changes for PC-007186 (Issue #15100)

This document lists each numbered reviewer request from Issue #15100 (`pc-intake:revision-1`) and details the exact code fixes, mathematical corrections, new converged numbers, and revised/narrowed claims.

---

## Reviewer Request 1
> "Please make submission/verify.py run to completion and regenerate verify_output.txt and the Result section from that exact code: at the pinned commit it exits with an AssertionError (the '>20x' cooling check; 7.7x rather than 60.9x), and with assertions disabled the r-mode table also differs (e.g. Bare_ESC_Xi at 1e8 K is 377 Hz, not 181 Hz)."

### Root Cause Diagnosed
In the previous `verify.py`, `evaluate_cooling_and_rmodes` sampled the stellar core by indexing 36 integers directly into the adaptive ODE step array returned by `solve_ivp`:
```python
idx = np.unique(np.linspace(0, np.sum(cm)-1, 36, dtype=int))
```
Because `solve_ivp` chooses slightly different numbers of adaptive steps across SciPy/BLAS environments (e.g. 94 vs. 93 or 95 core steps), those 36 integer indices shifted subtly across the razor-sharp $\Xi^-$ onset ($n_b = 0.3818\,\mathrm{fm}^{-3}$, $r = 5.505\,\mathrm{km}$) and $\Lambda$ onset ($n_b = 0.3344\,\mathrm{fm}^{-3}$, $r = 7.013\,\mathrm{km}$):
- On the environment where `N=36` happened to skip over $n_b \in [0.3818, 0.3899]$ and $n_b \in [0.3344, 0.3433]$, `Bare_HAL_Xi` missed the thin low-$k_{F\Xi^-}$ onset shell (yielding $2.81\times 10^{35}\,\mathrm{erg\,s^{-1}}$ and an apparent $60.9\times$ ratio) and `Bare_ESC_Xi` missed the outer $\Lambda$ onset shell (yielding $\nu_c(10^8\,\mathrm{K}) = 180.8\,\mathrm{Hz}$).
- On the reviewer's environment (and even on our machine at `N=35` or `N=37`), a grid point landed inside those onset shells, causing `Bare_HAL_Xi` to jump by $\sim 10\times$ (dropping the ratio to $\sim 7.7\text{--}8.9\times$ and tripping the `>20x` `AssertionError`) and causing `Bare_ESC_Xi` $\nu_c(10^8\,\mathrm{K})$ to jump to $362\text{--}377\,\mathrm{Hz}$.

### How Addressed
1. Replaced adaptive-step index sampling with deterministic TOV `dense_output=True` (`rtol=1e-9, atol=1e-12, max_step=50 m`) evaluated on **piecewise composite Gauss–Legendre radial quadrature** split at every exact species and direct-Urca momentum-triangle threshold radius ($r_{\Xi^-\mu}, r_{\Xi^- e}, r_{\Xi^-}^{\rm on}, r_{\Lambda\mu}, r_{\Lambda e}, r_{\Lambda}^{\rm on}, R_{\rm core}$).
2. Added sequential density continuation (`solve_beta_eq_chain`) to prevent any spurious high-density RMF branch jumps.
3. Verified `verify.py` runs cleanly to **exit code 0 in 92.60 s** (Python 3 stdlib + `numpy` + `scipy` only, no network, thread-capped).
4. Regenerated `verify_output.txt` and every number in `SOLUTION.md` directly from this exact run.
5. **Revised/narrowed claims:** The earlier `$60.9\times$ Pol_HAL/Bare_HAL cooling leak` claim and the earlier `complete thermal lockout` (`0.100e8 K`) claim for `ESC00` BNS inspirals were both artifacts of under-resolving the continuous low-$k_F$ onset shells and have been retracted and replaced with the true converged physics below.

---

## Reviewer Request 2
> "Please demonstrate convergence of the cooling results in the number of radial points and in the gap density grid near the Xi- onset: changing only the 36 radial points in evaluate_cooling_and_rmodes to 37, 72 or 144 gives a Pol_HAL/Bare_HAL ratio of about 54, 50 or 14 (7.7 at 36), so the stated Xi- to Lambda cooling-leak factor is not established."

### How Addressed
1. **Exact threshold localization:** Found exact `FSU2H-A` thresholds to $10^{-7}\,\mathrm{fm}^{-3}$: $n_{b,\Lambda}^{\rm on}=0.33444$ ($r=7.0128\,\mathrm{km}$), $\Lambda\to pe$ ($0.33508$), $\Lambda\to p\mu$ ($0.33850$), $n_{b,\Xi^-}^{\rm on}=0.38176$ ($r=5.5051\,\mathrm{km}$), $\Xi^-\to\Lambda e$ ($0.38178$, $5.5044\,\mathrm{km}$), $\Xi^-\to\Lambda\mu$ ($0.38296$, $5.4695\,\mathrm{km}$).
2. **Threshold-clustered gap-density grids:** Replaced the 12-point `nb_A` table (which jumped from $0.38$ to $0.40\,\mathrm{fm}^{-3}$ across $\Xi^-$ onset and $0.32$ to $0.34$ across $\Lambda$ onset) with nested grids logarithmically clustered down to $\Delta n_b = 5\times 10^{-5}\text{--}10^{-4}\,\mathrm{fm}^{-3}$ right above both $n_{b,\Lambda}^{\rm on}$ and $n_{b,\Xi^-}^{\rm on}$: $N_{n_b} = 32$ (half), $61$ (production), and $113$ (ultra-fine onset refinement).
3. **Explicit 2D convergence proof in `verify.py` (`[3-CONV]`):** At $T^\infty = 10^8\,\mathrm{K}$ (CCDK proton $^1S_0$ cooling and `Bare_ESC_Xi` $r$-mode $\nu_c$):
   - `(N_nb= 32, N_r=192)`: `Bare_HAL = 9.876e+36`, `Pol_HAL1 = 5.106e+36 (0.517x)`, `Pol_HALcc = 1.146e+35 (0.012x)`, `Pol_ESC = 1.612e+35`, `Bare_ESC nu_c = 492.5 Hz`
   - `(N_nb= 61, N_r= 96)`: `Bare_HAL = 9.916e+36`, `Pol_HAL1 = 5.126e+36 (0.517x)`, `Pol_HALcc = 1.147e+35 (0.012x)`, `Pol_ESC = 1.683e+35`, `Bare_ESC nu_c = 496.6 Hz`
   - `(N_nb= 61, N_r=192)`: `Bare_HAL = 9.949e+36`, `Pol_HAL1 = 5.109e+36 (0.513x)`, `Pol_HALcc = 1.147e+35 (0.012x)`, `Pol_ESC = 1.674e+35`, `Bare_ESC nu_c = 496.6 Hz`
   - `(N_nb= 61, N_r=384)`: `Bare_HAL = 9.956e+36`, `Pol_HAL1 = 5.112e+36 (0.513x)`, `Pol_HALcc = 1.147e+35 (0.012x)`, `Pol_ESC = 1.674e+35`, `Bare_ESC nu_c = 496.5 Hz`
   - `(N_nb=113, N_r=192)`: `Bare_HAL = 9.970e+36`, `Pol_HAL1 = 5.109e+36 (0.512x)`, `Pol_HALcc = 1.147e+35 (0.012x)`, `Pol_ESC = 1.674e+35`, `Bare_ESC nu_c = 497.6 Hz`
   - **Maximum relative change:** **$0.066\%$** radially ($N_r = 192 \to 384$) and **$0.204\%$** in gap-density grid ($N_{n_b} = 61 \to 113$), asserted `< 1%` in `verify.py`.
   - BNS inspiral quadrature was likewise converged to **$0.21\%$** from `(N_r=64, N_T=36)` to `(N_r=96, N_T=48)`.
4. **Updated physical conclusions (replacing the unestablished `60.9x` claim):**
   - Resolving the physical $\sim 100\,\mathrm{m}$ low-$k_{F\Xi^-}$ onset shell where $\Delta_{\Xi^-}^{\rm bare} \to 0$ raises `Bare_HAL_Xi` $L_\nu^\infty(10^8\,\mathrm{K}, \mathrm{pSF})$ from the missed-shell artifact $2.81\times 10^{35}$ to **$9.95\times 10^{36}\,\mathrm{erg\,s^{-1}}$** ($36.1\times$ above the $\Delta_{\Xi^-}\to\infty$ step model `K26_Lam0_XiInf` $= 2.76\times 10^{35}\,\mathrm{erg\,s^{-1}}$).
   - For single-channel `HAL12-1ch`, `Pol_HAL1 / Bare_HAL` at $10^8\,\mathrm{K}$ is **$0.51\times$** with self-consistent $a_0=-0.688\,\mathrm{fm}$ ($5.11\times 10^{36}\,\mathrm{erg\,s^{-1}}$, $18.5\times$ above `K26`) or **$1.66\times$** with the previous $a_0=-0.807\,\mathrm{fm}$ ($1.65\times 10^{37}\,\mathrm{erg\,s^{-1}}$, $59.8\times$ above `K26`), and $2.47\text{--}4.19\times$ at $2\times 10^8\,\mathrm{K}$—showing the old `60.9x` was actually `Pol_HAL1 / K26_Lam0_XiInf` masquerading as `Pol_HAL1 / Bare_HAL`.
   - Once coupled-channel $\Lambda\Lambda \leftrightarrow N\Xi$ is included (`Pol_HALcc_Xi_all`), the stronger revived $\Lambda$ gap **closes** the $\Xi^-\to\Lambda$ onset leak completely, suppressing $L_\nu^\infty(10^8\,\mathrm{K}, \mathrm{pSF})$ by **$86.5\times$** below `Bare_HAL_Xi` to $1.15\times 10^{35}\,\mathrm{erg\,s^{-1}}$.
   - Resolving the outer $\Lambda$ onset shell ($r_\Lambda = 7.013\,\mathrm{km}$) also raises cold-regime `Bare_ESC_Xi` / `Pol_ESC_Xi_all` $r$-mode $\nu_c(10^8\,\mathrm{K})$ to **$496.6\,\mathrm{Hz}$ / $420.2\,\mathrm{Hz}$** (preserving the dual-regime drop vs. `K26` $1095.6\,\mathrm{Hz}$ and $>2\times$ warm-regime boost at $5\times 10^8\,\mathrm{K}$), and replaces the coarse-grid BNS inspiral "complete thermal lockout" for `ESC00` with delayed outer-shell ignition ($T_{\rm final}^\infty = 7.739\times 10^8\,\mathrm{K}$ for `Bare_ESC_Xi`, $4.264\times 10^8\,\mathrm{K}$ for `Pol_ESC_Xi_all`) accompanied by a **$9.44\times$ GW phase-shift suppression** in `Pol_ESC_Xi_all` ($5.926\times 10^{-5}$ vs. $5.592\times 10^{-4}\,\mathrm{rad}$).

---

## Reviewer Request 3
> "Please reconcile the HAL QCD Lambda-Lambda baseline with arXiv:1912.08630: the t/a=12 potential as coded gives a0 = -0.69 fm at the lattice mass, while the published -0.81 fm is the t/a=12 central value and your benchmark obtains it from t/a=11. State whether the Lambda-Lambda to N-Xi coupling is omitted and show its effect on the Lambda gap, or correct the potential."

### Root Cause Diagnosed
In `arXiv:1912.08630` (Sasaki et al. 2020), the published scattering parameters $a_0^{(\Lambda\Lambda)} = -0.81 \pm 0.23^{+0.00}_{-0.13}\,\mathrm{fm}$ and $r_{\rm eff}^{(\Lambda\Lambda)} = 5.47 \pm 0.78^{+0.09}_{-0.55}\,\mathrm{fm}$ (Eq. 12) come from solving the **$2\times 2$ coupled-channel $(\Lambda\Lambda, N\Xi)$ Schrödinger equation** using Table 2 ($V^{\Lambda\Lambda}$), Table 3 ($\bar{V}^{\Lambda\Lambda}_{N\Xi}$), and Table 4 ($V^{N\Xi}(^{11}S_0)$) at $t/a=12$ (central) and $t/a=11, 13$ (systematic band). The previous `verify.py` coded only diagonal Table 2 ($V^{\Lambda\Lambda}$), omitting $\bar{V}^{\Lambda\Lambda}_{N\Xi}$ and $V^{N\Xi}$, and misleadingly benchmarked single-channel `t/a=11` ($a_0=-0.814\,\mathrm{fm}$) against the coupled-channel `t/a=12` central value ($-0.81\,\mathrm{fm}$).

### How Addressed
1. **Implemented full HAL QCD Tables 2, 3, and 4** ($V^{\Lambda\Lambda}$, $\bar{V}^{\Lambda\Lambda}_{N\Xi}$, $V^{N\Xi}(^{11}S_0)$, and $V^{N\Xi}(^{31}S_0)$ for $t/a=11, 12, 13$) and corrected Suite 1b to solve **both** single-channel and exact $2\times 2$ coupled-channel Schrödinger equations at the lattice masses of Table 1 ($m_N=955.3, m_\Lambda=1139.8, m_\Xi=1355.2\,\mathrm{MeV}$):
   - `t11`: 1-ch $a_0=-0.8145\,\mathrm{fm}$ ($r_{\rm eff}=5.79\,\mathrm{fm}$) | **2-ch $a_0=-0.9370\,\mathrm{fm}$ ($r_{\rm eff}=4.91\,\mathrm{fm}$)**
   - `t12`: 1-ch $a_0=-0.6875\,\mathrm{fm}$ ($r_{\rm eff}=6.66\,\mathrm{fm}$) | **2-ch $a_0=-0.8070\,\mathrm{fm}$ ($r_{\rm eff}=5.44\,\mathrm{fm}$)**
   - `t13`: 1-ch $a_0=-0.6960\,\mathrm{fm}$ ($r_{\rm eff}=6.80\,\mathrm{fm}$) | **2-ch $a_0=-0.8286\,\mathrm{fm}$ ($r_{\rm eff}=5.45\,\mathrm{fm}$)**
   This quantitatively reproduces both the $t/a=12$ central values ($-0.81, 5.47\,\mathrm{fm}$) and the $t/a=11, 13$ systematic shifts ($-0.130$ vs. $-0.13\,\mathrm{fm}$; $-0.53$ vs. $-0.55\,\mathrm{fm}$), and is cross-checked in momentum space ($a_0 = -0.8070\,\mathrm{fm}$, matching to $<10^{-4}\,\mathrm{fm}$).
2. **Quantified the exact effect of $\Lambda\Lambda \leftrightarrow N\Xi$ coupling on the $\Lambda$ $^1S_0$ pairing gap in dense matter:**
   - Derived and implemented the exact 3-channel charge-basis $(\Lambda\Lambda, p\Xi^-, n\Xi^0)$ Schur-complement elimination of the coupled BCS equations (including both $^{11}S_0$ and $^{31}S_0$ $N\Xi$ potentials, `FSU2H` RMF single-particle energies, and asymmetric Pauli blocking), and reported both single-channel `HAL12-1ch` (with self-consistent $a_0=-0.688\,\mathrm{fm}$, plus $a_0=-0.807\,\mathrm{fm}$ for comparison) and full coupled-channel `HAL12-cc` (with self-consistent $a_0=-0.807\,\mathrm{fm}$) side by side:
     - **Bare BCS (`FSU2H-A` & `FSU2H-C`):** $\Delta_\Lambda^{\rm bare} = 0.0000\,\mathrm{MeV}$ everywhere even with full $\Lambda\Lambda \leftrightarrow N\Xi$ coupling (`t/a=11, 12, 13`).
     - **Matsubara-RPA polarized (`FSU2H-A`):** Coupling to $N\Xi$ amplifies the peak polarized $\Lambda$ gap by **$2.34\times$** over self-consistent single-channel `HAL12-1ch` ($0.4023 \to 0.9411\,\mathrm{MeV}$ full bath; $0.3320 \to 0.7830\,\mathrm{MeV}$ nucleon bath; $0.9050\,\mathrm{MeV}$ with `pp`-only blocking; $1.8206\,\mathrm{MeV}$ unblocked vacuum Feshbach reference; $0.3515\text{--}1.2175\,\mathrm{MeV}$ across $\alpha_{N\Lambda}\in[0.30,0.00]$; $0.2787\,\mathrm{MeV}$ at $Z_\Lambda=0.90$; $0.9411\text{--}1.1688\,\mathrm{MeV}$ across $t/a=11,12,13$).
3. **Propagated both `Pol_HAL1_Xi_all` (1-ch) and `Pol_HALcc_Xi_all` (3-ch coupled)** through Suite 3 cooling, $r$-modes, and BNS inspiral heating, showing that $\Lambda\Lambda \leftrightarrow N\Xi$ coupling closes the $\Xi^-\to\Lambda$ cooling leak ($86.5\times$ below `Bare_HAL_Xi`), deepens cold-LMXB $r$-mode drops ($-227$ to $-277\,\mathrm{Hz}$) and warm resonant boosts ($+206\,\mathrm{Hz}$ at $3\times 10^8\,\mathrm{K}$), and raises BNS inspiral $T_{\rm final}^\infty$ to $5.707\times 10^8\,\mathrm{K}$.
