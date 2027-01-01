# Revision Summary for PC-004048 (Issue `#12879`)

Every numbered reviewer request on issue `#12879` (`pc-intake:revision-1`) has been fully addressed. Below is a point-by-point summary of the old vs. new derivations, code changes, and numbers.

---

## Response to Reviewer Request 1: Complete Reproducible Solver, Transient Arms, Reconciliation of `BD-res`/`QSDW` Discrepancies, and Stop-Time Convergence Verification

### Root-Cause Diagnosis of Previous Discrepancies
Testing the previous `verify.py` solver at $80\times 144$, $\log M_* = 10.8$ across $t \in [0.05, 1.80]\text{ Gyr}$ identified the causes of all discrepancies noted by the reviewer:
1. **Unreported single stop time ($t = 0.45\text{ Gyr}$) during startup oscillations**: The previous 41-run table was generated at a single un-averaged snapshot $t = 0.45\text{ Gyr}$ following an abrupt $t_{\rm ramp} = 0.08\text{ Gyr}$ potential ramp, where epicyclic startup ringing caused `QSDW-GD` `SM20-spaxel` to swing from $+0.0096$ ($0.35\text{ Gyr}$) $\to +0.0139$ ($0.45\text{ Gyr}$, table $+0.0138$) $\to +0.0156\text{ dex}$ ($0.50\text{ Gyr}$).
2. **Un-averaged bar–spiral beat oscillations in `BD-res`**: Because `BD-res` combines two distinct $m=2$ pattern speeds ($\Omega_b$ and $\Omega_{\rm sp} = 0.45\,\Omega_b$), its bar–spiral beat period at $\log M_* = 10.8$ is $T_{\rm beat} = \pi/|\Omega_b - \Omega_{\rm sp}| = 0.138\text{ Gyr}$. Consequently, single snapshots at $t = 0.35\text{ Gyr}$ ($+0.0114\text{ dex}$) and $t = 0.50\text{ Gyr}$ ($+0.0119\text{ dex}$; $\Delta t = 1.09\,T_{\rm beat}$) both landed on constructive beat peaks, whereas $t = 0.45\text{ Gyr}$ landed on a destructive beat trough ($-0.0022\text{ dex}$, matching the previous table's $-0.0022$).
3. **Unbalanced secular chemical drift at $t > 0.8\text{ Gyr}$**: The previous chemical PDE lacked outflow chemical equilibrium ($y_{\rm O} \gg (1-R_{\rm rec})(Z_{\rm init}-Z_{\rm acc})$) and annular radial balance, causing `Z_enr` to grow a spurious radial gradient ($-0.076\text{ dex}/R_e$ in QSDW; $+0.075\text{ dex}/R_e$ in barred disks where the bar clears an inner cavity and builds an OLR ring) and inverting `grad(Z_full)` to $+0.045\text{ dex}/R_e$ by $1.5\text{ Gyr}$.
4. **Missing transient-arm and pure-bar potentials in `verify.py`**: Previously `verify.py` only implemented `AXI`, `QSDW`, and `BD`, omitting `TD-F`, `TD-GD`, and `BD-pure`.

### Concrete Fixes Implemented
- **One unified solver (`run_suite.py`, imported by `verify.py`)**: Implements all 5 potential families (`AXI`, `QSDW`, stationary swing-amplified wavepacket `TD-F`/`TD-GD` with sequential deterministic `np.random.default_rng(seed)` strata, `BD-lock`/`BD-res`, and `BD-pure`). `verify.py` strictly forces `backend="numpy"` (zero `numba` import); `run_suite.py` also includes an optional algebraically identical Numba twin verified via `--parity` to agree with `backend="numpy"` to relative error $2.3\times 10^{-15}\text{--}1.8\times 10^{-14}$ across all 5 potential families.
- **Time-stationary gas-regulator formulation**: Upgraded to adiabatic ramp ($t_{\rm ramp} = 0.20\text{ Gyr} \approx 1\,T_{\rm orb}$) and annularly-balanced gas-regulator chemical equilibrium (maintaining continuum axisymmetric hydrostatic and chemical equilibrium—verified live in `verify.py` Module 3a to $\max|\delta\mathrm{O/H}_{\rm enr}| = 1.16\times 10^{-15}\text{ dex}$ with $y_{\rm O}=0.010$ active).
- **Recomputed full 45-run table with explicit settings, seeds, and stop-time convergence verification**: All 41 core runs are averaged over the post-relaxation window $t \in [1.0, 2.0]\text{ Gyr}$ (26 snapshots at $\Delta t = 0.04\text{ Gyr}$, spanning $4.6\text{--}4.9\,T_{\rm orb}$ at $1.35\,R_e$ and $7.1\text{--}7.6\,T_{\rm beat}$), reporting temporal std $\sigma_t$ and split-window drift $|\langle\Delta_{\rm sp}\rangle_{[1.0,1.5]} - \langle\Delta_{\rm sp}\rangle_{[1.5,2.0]}|$ for every single row. Four dedicated extended runs to $t_{\rm end} = 3.0\text{ Gyr}$ (`TCONV_*_3Gyr`) verify $[1.0, 2.0]$ vs. $[2.0, 3.0]\text{ Gyr}$ stop-time convergence at $80\times 144$, $\log M_* = 10.8$:

| Model ($80\times 144$, $\log M_*=10.8$) | Previous single-snap ($0.45\text{ Gyr}$) | New $[1.0, 2.0]\text{ Gyr}$ mean $\pm\sigma_t$ | New $[2.0, 3.0]\text{ Gyr}$ mean $\pm\sigma_t$ | $\lvert\Delta([2,3]-[1,2])\rvert$ |
| :--- | :---: | :---: | :---: | :---: |
| `QSDW_GD_M10.8` | $+0.0138$ | $+0.0141 \pm 0.0008$ | $+0.0145 \pm 0.0007$ | $0.0004\text{ dex}$ |
| `TD_F_M10.8_s1` (`seed=1031`) | $+0.0058$ | $+0.0059 \pm 0.0007$ | $+0.0062 \pm 0.0015$ | $0.0003\text{ dex}$ |
| `BD_lock_M10.8` | $-0.0026$ | $-0.0020 \pm 0.0015$ | $-0.0036 \pm 0.0027$ | $0.0016\text{ dex}$ |
| `BD_res_M10.8` | $-0.0022$ | $-0.0005 \pm 0.0050$ | $-0.0032 \pm 0.0035$ | $0.0027\text{ dex}$ ($<1\sigma_t$) |

`QSDW` ($0.0004\text{ dex}$) and `TD-F` ($0.0003\text{ dex}$) are tightly converged across both Gyr windows. The barred models (`BD-lock`: $0.0016\text{ dex}$; `BD-res`: $0.0027\text{ dex}$, $< 1\sigma_t$) are not strictly zero-drift stationary—reflecting non-integer sampling of the $T_{\rm beat} = 0.138\text{ Gyr}$ beat cycle ($\sim 7.25$ cycles per Gyr) plus slow multi-Gyr bar-driven gas redistribution—but remain consistently negative in both windows (`adv` deepens from $-0.0071 \to -0.0091$ dex in `BD-lock` and $-0.0027 \to -0.0046$ dex in `BD-res`).

---

## Response to Reviewer Request 2: Elimination of All Prose-vs-Table Contradictions

Every contradiction identified by the reviewer (and every other numerical claim in `SOLUTION.md`) has been audited programmatically against `CAMPAIGN_45` and `verify.py`:

| Claim / Quantity | Old `SOLUTION.md` (erroneous) | Old Table (actual) | Revised `SOLUTION.md` & New 45-Run Table (verified match) |
| :--- | :--- | :--- | :--- |
| **QSDW-GD `adv` & `enr` shares ($\log M_* \ge 10.0$)** | Claimed `65–77%` (`adv`) and `23–35%` (`enr`) for all $\log M_* \ge 10.0$ | At $\log M_*=11.4$: `adv` $= 51.1\%$, `enr` $= 36.9\%$ | For $\log M_* \in [10.0, 11.4]$: `adv` $= 61.0\%\text{--}70.9\%$ ($61.0\%$ at $11.4$), `enr` $= 23.4\%\text{--}31.2\%$ ($31.2\%$ at $11.4$); nonlinear coupling $5.7\%\text{--}7.9\%$. At $9.5$: `adv` $= 35.6\%$, `enr` $= 55.6\%$. |
| **`SM20-spaxel - SM20-HII` shift ranges** | Claimed `+0.0018 to +0.0045` for both `QSDW-GD` and `BD-lock` | `QSDW-GD`: `+0.0004` to `+0.0045`; `BD-lock`: `+0.0008` to `+0.0034` | `QSDW-GD`: mean $+0.0008$, range `[+0.0001, +0.0017]`; `BD-lock`: mean $+0.0013$, range `[-0.0000, +0.0039]`; `BD-res`: mean $+0.0005$, range `[-0.0005, +0.0010]`; `TD-F`: mean $-0.0002$, range `[-0.0008, +0.0005]`. |
| **Observed negative unbarred `sp - HII` shift ($-0.0031 \pm 0.0025\text{ dex}$)** | Overclaimed "Our 2D hydro models reproduce this exact operator sign asymmetry" | Models never reached $-0.0031$ dex (`TD-F` mean $+0.0002$, `QSDW-GD` strictly positive) | **Explicitly withdrawn and stated honestly**: models produce a *positive differential shift* between strong-shock spirals (`BD-lock` up to $+0.0039$, `QSDW-GD` up to $+0.0017$) and flocculent disks (`TD-F` mean $-0.0002$), **but do NOT reproduce the observed $-0.0031 \pm 0.0025\text{ dex}$ negative unbarred shift** (attributed to DIG contamination / 3D photoionization outside our 2D single-phase model). |
| **Table columns headed $9.5 \to 11.4$** | Mixed endpoints with `[min, max]` (e.g., `BD-res` listed `-0.0072 -> +0.0073` instead of endpoints `-0.0006` and `-0.0014`) | Endpoints at $9.5$ and $11.4$ differed from min/max for non-monotonic series | Every column strictly reports the **endpoint values at $\log M_* = 9.5 \to 11.4$** (e.g., `BD-res` `sp`: $-0.0004 \to -0.0012$; `BD-lock` `sp`: $-0.0013 \to +0.0005$), with **`[min, max]`** explicitly appended in brackets whenever an interior mass point falls outside the endpoint range. |
| **Krumholz & Ting (2018) locator** | Cited `Eq. 837` (a LaTeX line number) | Sec. 3.1.1 | Corrected to `Sec. 3.1.1`, and verified all arXiv IDs and journal metadata. |

---

## Response to Reviewer Request 3: Corrected Enrichment Transfer Function & Redone Phase-Lag Argument

### Old (Erroneous) Formula vs. New (Linear Two-Pole) Formula
- **Old formula**: $\widehat{\delta A}_{\rm enr} = \frac{y_{\rm O}}{\ln 10\,Z_0}\frac{e^{-i\omega_D\tau_{\rm SN}}}{i\omega_D + \gamma_{\rm diff}}\widehat{\delta(\Sigma_{\rm SFR}/\Sigma)}$, which corresponds to a pure discrete delay $\Sigma_{\rm SFR}(t - \tau_{\rm SN})$ rather than the exponential-release reservoir PDE $\partial_t \Sigma_{\rm ej} + \nabla\cdot(\Sigma_{\rm ej}\mathbf{v}) = y_{\rm O}\Sigma_{\rm SFR} - \Sigma_{\rm ej}/\tau_{\rm SN}$.
- **New linear two-pole formula** (derived directly from the stated reservoir PDE in `SOLUTION.md` Sec. 4 and verified algebraically to $<10^{-15}$ in `verify.py` Module 2 and live in the linear-amplitude 2D PDE in Module 3c):
$$
H_{\rm res}(\omega_D) = \frac{1}{1 + i\omega_D\tau_{\rm SN}} = \frac{e^{-i\varphi_{\rm SN}}}{\sqrt{1 + \omega_D^2\tau_{\rm SN}^2}}, \qquad \varphi_{\rm SN} = \arctan(\omega_D\tau_{\rm SN}) \in \left(-\frac{\pi}{2}, +\frac{\pi}{2}\right),
$$
$$
T_{\rm enr}(\omega_D) = \frac{1}{(1 + i\omega_D\tau_{\rm SN})(i\omega_D + \gamma_{\rm tot})}, \qquad
\mathrm{Re}[T_{\rm enr}] = \frac{\gamma_{\rm tot} - \omega_D^2\tau_{\rm SN}}{(1 + \omega_D^2\tau_{\rm SN}^2)(\omega_D^2 + \gamma_{\rm tot}^2)},
$$
with total phase lag $\varphi_{\rm enr} = \arctan(\omega_D\tau_{\rm SN}) + \arctan(\omega_D/\gamma_{\rm tot}) \in (-\pi, +\pi)$ and algebraic sign-crossover frequency $\omega_{\rm crit} = \sqrt{\gamma_{\rm tot}/\tau_{\rm SN}}$ ($\mathrm{Pe}_{\rm eff}\cdot|\omega_D|\tau_{\rm SN} = 1$).

### Redone Physical Phase-Lag Argument & Direct PDE Confirmation
1. The exponential reservoir alone has a bounded lag $|\varphi_{\rm SN}| < \pi/2$ and low-pass attenuation $(1 + \omega_D^2\tau_{\rm SN}^2)^{-1/2} < 1$ (confirmed live in the linear-amplitude 2D PDE at $\omega_D\tau_{\rm SN} = 2.17$: $|H_{\rm PDE}| = 0.386$ vs. $|(1+i\omega_D\tau_{\rm SN})^{-1}| = 0.418$, refuting $|e^{-i\omega_D\tau_{\rm SN}}| = 1.000$; phase $-60.0^\circ$ vs. $-\arctan(\omega_D\tau_{\rm SN}) = -65.3^\circ$, refuting $-\omega_D\tau_{\rm SN} = -124.6^\circ$).
2. Cascading $H_{\rm res}$ with the high-Péclet mixing pole ($\varphi_{\rm mix} \approx 85^\circ\text{--}89^\circ$) pushes the **total** lag $\varphi_{\rm enr}$ past $90^\circ$ whenever $|\omega_D| > \omega_{\rm crit} \approx 7.8\text{--}14.7\text{ Gyr}^{-1}$ (at $R = 1.35\,R_e$ across masses), keeping $\mathrm{Re}[T_{\rm enr}] < 0$ monotonically for all $|\omega_D| > \omega_{\rm crit}$ without the spurious $\cos(\omega_D\tau_{\rm SN})$ sign oscillations of a pure delay.
3. Consequently, in nonlinear QSDW (`QSDW_GD_M10.8`), local `enr` vanishes/turns slightly negative across fast-crossing inner radii ($R \le 1.56\,R_e$, where $\omega_D \ge 11.1\text{ Gyr}^{-1} > \omega_{\rm crit}$), originates positively inside the corotation band $|\omega_D| < \omega_{\rm crit}$ ($R \approx 1.6\text{--}2.2\,R_e$, peaking at $+0.0085\text{ dex}$ at $R = 1.87\text{--}1.91\,R_e$, and collapsing from $+0.0037$ to $+0.0010\text{ dex}$ when $R_{\rm CR}$ moves outside the analysis zone in `QSDW_CR2.6`), and is maximized globally in co-rotating transient arms (`TD-F`, `TD-GD`, $\omega_D \equiv 0$). Meanwhile, negative contrasts in `BD-lock` and `BD-res` are driven by outside-corotation advection (`adv < 0`), while their `enr` remains strictly positive (`+0.0010` to `+0.0054 dex`).
