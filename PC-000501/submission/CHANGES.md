# Summary of Changes Addressing Review on Issue #12596

This revision directly addresses both numbered reviewer requests on Physics Commons Issue #12596 across [`SOLUTION.md`](SOLUTION.md) and [`verify.py`](verify.py), while keeping all computations offline, reproducible, and verified to exit code `0`.

---

## Reviewer Request 1
> *"1. Please narrow the claim that the steady friction stress is independent of sliding speed (Theorem 1), or change the model: at 10 MPa your embedded MLIP data at 0.1 m/s give 32.0, 20.7, 12.3 and -0.5 MPa at 270, 275, 280 and 285 K against predictions of 70.3, 53.8, 36.0 and 16.6 MPa, and R^2 over speeds up to 1 m/s is about -0.18 (MLIP) and -0.56 (ClayFF), so please report the stress comparison at all speeds, state the range where the plateau holds, and state plainly that the agreement over all 88 experimental points depends on an added speed-dependent factor that is not part of Theorem 1 (with phi_0 = 1 the 88-point R^2_log falls from 0.94 to about 0.24)."*

### How This Was Addressed
1. **Narrowed Theorem 1 into a two-regime statement with an explicit velocity boundary (`SOLUTION.md` Result §1, Which open part, Derivation §1):**
   - **Old claim:** Theorem 1 asserted unconditionally that steady shear stress $\tau = \sigma_{\text{sat}}(T, p)$ is "completely independent of bulk water viscosity $\eta_0(T, p)$, sliding speed $v$, and stick-wall chemistry", and `verify.py` only tested $\sigma_{\text{sat}}$ at $v = 10\text{ m/s}$.
   - **New claim:** Theorem 1 is now rigorously constrained by the equilibrium premelting floor $h(t) \ge h_{\text{eq}}(T, p, \theta)$ into:
     - **Regime A (sub-plateau boundary-pinned regime, $v < v_{\text{plat}}(T, p, \theta)$, empirically $v \le 1.0\text{ m/s}$ on hydrophilic ice–silica):** $\tau_{\text{eq}}(v, T, p) < \sigma_{\text{sat}}(T, p)$, so recrystallization prevents excess film growth ($h \approx h_{\text{eq}}$), steady shear stress is strongly speed-dependent and strictly below $\sigma_{\text{sat}}$, and Theorem 1's plateau does **not** hold. This unifies hydrophilic low-speed roll-off, hydrophobic slip suppression (Eq. 6), and Baran's (2022) $600\text{ atm}, 262\text{ K}, U = 0.5\text{ m/s}$ state ($v_{\text{plat}} = 2.76\text{ m/s}$, Eyring $\tau_{\text{eq}} = 5.16\text{ MPa}$ vs. MD $4.36\text{ MPa} \ll \sigma_{\text{sat}} = 24.31\text{ MPa}$).
     - **Regime B (high-speed self-regulated amorphization plateau, $v \ge v_{\text{plat}}$, empirically $v \in [3.2, 31.6]\text{ m/s}$ across all four temperatures in both MLIP and ClayFF, and already $v \ge 1.8\text{ m/s}$ for $\Delta T \le -9\text{ K}$):** Excess thickness $\Delta h = h - h_{\text{eq}}$ escapes nanoconfinement, $\eta_{\text{eff}}$ cancels identically in the interior steady state, and $\tau^* = \sigma_{\text{sat}}(T, p)$ holds asymptotically across a full decade of velocity.
2. **Reported complete all-speed stress comparisons and speed-range $R^2$ tables (`SOLUTION.md` Result §1 & Verification §1; `verify.py` Section `[1.2b]`):**
   - Tabulated MD vs. $\sigma_{\text{sat}}$ at **all 9 speeds** ($0.1, 0.3, 1.0, 1.8, 3.2, 5.6, 10.0, 17.8, 31.6\text{ m/s}$) for both MLIP BP ($270, 275, 280, 285\text{ K}$) and ClayFF BP ($251, 256, 261, 266\text{ K}$), including per-speed $R^2$, RMSE, and mean excess thickness $\overline{\Delta h}$:
     - MLIP $v = 0.1\text{ m/s}$: MD `32.0, 20.7, 12.3, -0.5 MPa` vs. $\sigma_{\text{sat}}$ `70.3, 53.8, 36.0, 16.6 MPa` ($R^2 = -5.076$, RMSE $= 29.22\text{ MPa}$).
     - Sub-plateau $v \le 1.0\text{ m/s}$ ($n=12$): pure Theorem 1 gives **$R^2 = -0.1781$** (RMSE $= 19.93\text{ MPa}$, MLIP) and **$R^2 = -0.5599$** (ClayFF zero-shot; $-0.1807$ own $S_{\text{WF}}$).
     - Plateau $v \in [3.2, 31.6]\text{ m/s}$: MLIP all 3 faces ($n=55$) **$R^2 = 0.9675$** (RMSE $= 9.12\text{ MPa}$; BP 4T $n=20$: $0.7275$; $v \ge 1.8\text{ m/s}$: $0.9670$ / $0.7599$); ClayFF all $T < 270\text{ K}$ ($n=29$) zero-shot **$R^2 = 0.9743$** / own **$0.9838$** (4T $n=20$: zero-shot $0.9553$ / own $0.9392$).
     - All speeds combined ($0.1\text{–}31.6\text{ m/s}$): MLIP all 3 faces ($n=71$) $R^2 = 0.9419$ (BP 4T $n=36$: $0.6294$); ClayFF all $T < 270\text{ K}$ ($n=45$) zero-shot $0.8755$ / own $0.9088$ (4T $n=36$: $0.5650$ / $0.6614$).
   - Added nanoconfinement audit at $v = 0.1\text{ m/s}, \Delta T = -19\text{ K}$ ($\eta_{\text{app}} = 235.3\text{ mPa}\cdot\text{s}$ MLIP [$59.0\times$ bulk] vs. $220.0\text{ mPa}\cdot\text{s}$ ClayFF [$9.5\times$ bulk]) and split film-thickness $h(v, T)$ diagnostics across $v \le 1.0$ vs. $v \ge 3.2\text{ m/s}$.
3. **Stated plainly the added empirical low-speed factor outside Theorem 1 and added explicit $\phi_0 = 1$ ablations (`SOLUTION.md` Result §4, Which open part, Derivation Eq. (15a), Verification §2, Comparison; `verify.py` Section `[2.5]`):**
   - Explicitly labeled $[1 - (1 - \phi_0)e^{-v/v_k}]$ ($\phi_0 = 0.1437$, $v_k = 0.53\text{ m/s}$) in Eq. (15a) as an **added empirical low-speed crossover factor not derived from Theorem 1**.
   - Added full $\phi_0 = 1$ (pure Theorem 1, no speed factor) ablations across all model configurations:
     - Preferred (`p = min(35 MPa, Ph_Lief(T), 0.9 P_CC |T_C|)`, full CC, `R_p = 0.50 mm`): all-88 $R^2_{\log}$ drops from **`0.9383` $\to$ `0.2425`** (`train28`: `+0.8324` $\to$ **`-7.4940`**; `nonval33`: `+0.7887` $\to$ `-6.1867`; `val55`: `0.8454` $\to$ `0.8273`); removing the $35\text{ MPa}$ hardness cap yields `all88 = 0.9007`, `val55 = 0.8275`.
     - Best-listed (`p = 35 MPa, no CC, R_p = 0.80 mm`): all-88 drops from **`0.9444` $\to$ `0.2642`** (`train28`: `+0.8435` $\to$ **`-7.6060`**; `val55`: `0.8625` $\to$ `0.8809`).
     - Fixed-35 (`p = 35 MPa, no CC, R_p = 0.50 mm`): all-88 drops from `0.9290` $\to$ `0.1769` (`train28`: `+0.8377` $\to$ `-8.0648`).
     - Bore et al. ablation ($\sigma_c = \sigma_k$, removing their speed factor): all-88 similarly drops from `0.9384` $\to$ `0.2289` (`train28`: `+0.7144` $\to$ `-7.7258`; `val55`: `0.8827` $\to$ `0.8578`).

---

## Reviewer Request 2
> *"2. Please correct the comparison with Bore et al.: they report R^2_log = 0.88 on the 55 held-out points, while your preferred configuration gives 0.845 (0.86 for the best one you list), so the statement that your model matches or surpasses theirs should be removed or limited to the all-88 value, with both held-out numbers shown side by side."*

### How This Was Addressed
1. **Removed the overstatement and added an exact side-by-side comparison (`SOLUTION.md` Result §4, Verification §2, Comparison with known results; `verify.py` Section `[2.5]`):**
   - **Old wording:** *"replaces the lumped zero-latent-heat model with a 3D moving-source free-boundary Stefan PDE (matching or surpassing Bore's $R^2_{\log} = 0.938$ on all 88 experimental points...)"* without displaying Bore et al.'s held-out $R^2_{\log} = 0.88$ alongside our $0.8454$ / $0.8625$.
   - **New wording & verified side-by-side numbers:** Directly reproduced Bore et al.'s exact lumped model in `verify.py` (verified against their PRL 2026 text and Zenodo bundle `doi:10.5281/zenodo.23205825`) and placed all subsets side by side:

| Metric ($R^2_{\log}$) | Bore et al. (PRL 2026) | Our Preferred ($\min(35, P_h^{\text{Lief}})$, CC, $0.50\text{ mm}$) | Our Best-Listed (`35 MPa`, no CC, $0.80\text{ mm}$) | Preferred Pure Thm 1 ($\phi_0 = 1$) |
|---|---:|---:|---:|---:|
| **Held-out 55** ($v \ge 5\times 10^{-3}\text{ m/s}$) | **0.8827** (reported 0.88) | **0.8454** (lower by -0.0373) | **0.8625** (lower by -0.0202) | 0.8273 |
| **All 88** (pooled) | **0.9384** (reported 0.94) | **0.9383** (near-tie) | **0.9444** (+0.0060) | **0.2425** |
| Calibration 28 (Miyashita $v < 5\times 10^{-3}$) | 0.7144 | 0.8324 | 0.8435 | -7.4940 |
| Macro 80 (excluding Canale) | 0.9389 | 0.9427 | 0.9504 | 0.2551 |
| Held-out 48 (excluding Canale) | **0.8693** | 0.8428 | **0.8693** | 0.8360 |

   - Explicitly stated in `Result`, `Verification`, and `Comparison with known results` that **Bore et al. outperform both our preferred ($0.8454$) and best-listed ($0.8625$) 3D-PDE configurations on the 55 held-out points ($0.8827$)**, that parity/improvement is restricted strictly to the pooled all-88 set (driven by closer fit on the 28 low-speed Miyashita calibration points), and documented the per-dataset $SS_{\text{res}}$ breakdown (Miyashita, Akkok, Penner, Nyberg, Canale) explaining the exact origin of the held-out gap.
2. **Additional mathematical, numerical, and bibliographic fixes:**
   - Corrected Eq. (17) (`SOLUTION.md` and `verify.py` Section `[3.1]`) for finite-meniscus Reynolds squeeze-film impedance with atmospheric boundary condition $p(r_w)=0$ from $1 - (1+X_w)^{-2}$ (`98.9%`) to the exact analytical result $\left(\frac{X_w}{1+X_w}\right)^2 = \left(1 - \frac{1}{1+X_w}\right)^2$ (`80.2%` at $X_w = 8.57$, verified by direct numerical quadrature in `verify.py`), and explicitly computed $F_{\text{lub}} = 0.031\text{–}0.097\text{ mN} \ll F_T = 0.239\text{ mN}$, $\text{Pe}_{\text{ice}}$ ranges, and uniform-flux center peak heating ($\le 0.202\text{ K}$).
   - Disclosed explicitly the three-way hardness cap $p(T) = \min[35\text{ MPa}, P_h^{\text{Lief}}(T), 0.9 P_{\text{CC}}|T_C|]$ used in `verify.py` alongside the uncapped sensitivity row (`all88 = 0.9007, val55 = 0.8275`), aligned melted-zone squeeze-out viscosity with Eq. (15)'s $\eta_0(T_m(p))$ (and normalized `w40` in Section `[2.2]`, improving $\text{Pe}=0$ kernel error from $0.096\%$ to $0.026\%$), and reported Baran's $600\text{ atm}, U=5\text{ m/s}$ transient state ($\tau_{\text{rel}} = 18.7\text{ ns}$).
   - Corrected the typo in Liefferink et al.'s (PRX 2021) UvA PDF URL (`7573521` $\to$ `75733521`, plus open-access ARCNL URL `https://ir.arcnl.nl/pub/167/00158OA.pdf`) and added Issue #12596 to `## Sources`.
