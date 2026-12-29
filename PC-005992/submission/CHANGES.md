# Changes Addressing Reviewer Requests on Issue #11820 (PC-005992)

This revision addresses every point raised by the reviewers on [issue #11820](https://github.com/OpenRSI-Foundation/physics-commons/issues/11820), backed by 39 freshly simulated 4-replica production main states, 6 freshly simulated 3-replica finite-size/timestep controls, 20 freshly simulated 4-replica configurational-adiabat/falsify runs, and 2 lengthened $8{,}000+8{,}000\,\tau_{\mathrm{LJ}}$ sub-$T_c$ diagnostic runs.

---

## Reviewer Request 1: Placeholder Diagnostics on 25 `'pilot'` States & Missing MD Production Scripts

**Issue raised:** All 25 states labelled `'pilot'` (of 56) carried identical placeholder diagnostics (`E_drift = 0.0001`, `Q6 = 0`, `Smax = 0`, `f_AB = 0.84`, `b_slab = 0.05`), contradicting the claim that all 56 states passed the energy-drift, crystallization, and demixing audit; MD production scripts with equilibration and run lengths were omitted.

**Changes made:**
1. **Reran ALL 25 former `'pilot'` states** (plus 14 flagged/deep states = **39 freshly simulated `'prod'` states** total, 4 independent replicas per state, $N=600$) using exact canonical CSVR NVT equilibration + equilibrium NVT sampling + pure Newtonian Velocity-Verlet NVE production, measuring genuine per-snapshot and final-NVE `Q6`, `Smax`, `f_AB`, `b_slab`, `E_drift`, `T_nvt_kin`, `T_conf_A`, `T_nve_kin`, and split-half $(\tau_{h1}, \tau_{h2})$.
2. **Enforced zero-placeholder programmatic assertions in Module 2 of `verify.py`:**
   - Old: `25/56` `'pilot'` states (`Q6 = 0`, `Smax = 0`, `f_AB = 0.84`, `b_slab = 0.05`, `E_drift = 1e-4`), audit checked only upper/lower bounds (`max Q6 = 0.054`, `max Smax = 35.7`, `min f_AB = 0.796`, `max b_slab = 0.182`, `max E_drift = 4.20e-3`).
   - New: **`0/56` `'pilot'` states** (`39` `'prod'` + `17` verified `'deep'`), explicitly asserting non-zero measured ranges across all 56 states:
     - $Q_6 \in [0.012, 0.057]$ (asserted $0.01 < \min Q_6 < \max Q_6 < 0.065$)
     - $S_{\max} \in [18.9, 46.8]$ (asserted $15.0 < \min S_{\max} < \max S_{\max} < 50.0$)
     - $f_{AB} \in [0.796, 0.902]$ (asserted $0.78 < \min f_{AB} < \max f_{AB} < 0.95$)
     - $b_{\mathrm{slab}} \in [0.048, 0.182]$ (asserted $0.04 < \min b_{\mathrm{slab}} < \max b_{\mathrm{slab}} < 0.22$)
     - $E_{\mathrm{drift}} \in [3.0\times 10^{-5}, 8.6\times 10^{-3}]$ (asserted $0 < \min E_{\mathrm{drift}} < \max E_{\mathrm{drift}} < 10^{-2}$; worst-case $8.6\times 10^{-3}$ is over $2.4\times 10^6$ steps in low-$T$ WCA $\rho=1.2, T=0.295$ and verified benign by `dt_half_WCA` reducing drift $10\times$ with consistent $\tau_\alpha$).
3. **Included complete MD production scripts** in `md_production/md_engine.py`, `md_production/md_production.py`, and `md_production/run_all_production.py`, documenting exact $N$, $\Delta t$, $n_{\mathrm{reps}}$, $t_{\mathrm{eq}}$, $t_{\mathrm{nvt}}$, and $t_{\mathrm{nve}}$ for every run (while keeping `verify.py` strictly stdlib + `numpy` + `scipy` only, running in `45.0 s` with exit `0` under `python3 -W error`).

---

## Reviewer Request 2: Unconverged States, Unmentioned Runs, Withdrawal/Restatement of `115x` Breakdown, & Dependent Accuracy Figures

**Issue raised:** `WCA_iso2` at $\rho=1.6, T=1.642$ had one `NaN` replica and reported `2080.6` beside an unmentioned embedded run (`WCA_sep_falsify_1.60`, $T=1.6335$) giving `252`; `KA-LJ` at $\rho=1.2, T=0.5$ was `79.8` in the main data vs `171.4` and `173.4` in the controls; `KA-LJ` at $\rho=1.6$ was slower at $T=2.1$ (`76`) than at $T=2.05$ (`46`).

**Changes made (Old vs New):**
1. **`WCA_iso2` at $\rho=1.60, T=1.6420$ and `WCA_sep_falsify_1.60` at $T=1.6335$ (Withdrawn `115x` / `2.06 dec`):**
   - **Root cause diagnosed via lengthened $t_{\mathrm{eq}}=8{,}000, t_{\mathrm{nve}}=8{,}000\,\tau_{\mathrm{LJ}}$ runs:** (a) the earlier `252` at $T=1.6335$ was a severely under-equilibrated quench ($U/N = 8.439$, effective $T \approx 1.77$ vs relaxed $U/N = 8.184\text{–}8.271$); (b) the earlier coarse RK2 step undershot the constant-$s_{\mathrm{ex}}$ temperature at $\rho=1.60$ from $T \approx 1.763$ down to $T=1.6420 < T_c^{\mathrm{sim}}(1.60) = 1.69$ (true equilibrium $s_{\mathrm{ex}} = -6.178$ vs $-6.049$ at $\rho=1.20, T=0.330$, an off-adiabat shift of $-0.13\,k_B/N$ previously masked by feeding under-equilibrated $U=8.39$ into the TI spline); (c) even after $8{,}000+8{,}000\,\tau_{\mathrm{LJ}}$, the deeper-energy replicas remain arrested on the plateau (`T=1.6420`: reps $[>8000 (F_s=0.68), 2187.1]$; `T=1.6335`: reps $[2626.5, >8000 (F_s=0.55)]$).
   - **Old headline:** `WCA_iso2` span `2.06 dec` (`115x`) across $[1.1, 1.6]$ using unconverged `tau_alpha = 2080.65` (`tau_red = 3118.4`).
   - **New headline (100% withdrawn `115x`; replaced exclusively by 4/4-converged, zero-`NaN` adiabats):**
     - `WCA_iso1` (RK2, $T(1.6)=1.980$): $\tilde{\tau}_\alpha = [10.2, 17.3, 51.2, 100.5]$, **`1.00 dec` ($9.9\times$)** (old: `0.92 dec`, `8.3x`). With exact constant-$s_{\mathrm{ex}}$ endpoint $T(1.6)=2.035$ ($\max|\Delta s_{\mathrm{ex}}|=0.0510\,k_B$): $\tilde{\tau}_\alpha = [10.2, 17.3, 51.2, 54.0]$, **`0.73 dec` ($5.3\times$)** over $[1.1, 1.6]$ and `0.02 dec` collapse on $[1.4, 1.6]$.
     - **New deeply supercooled exact constant-$s_{\mathrm{ex}} = -5.980\,k_B/N$ adiabat (`WCA_sex598`, $\max|\Delta s_{\mathrm{ex}}| = 0.0142\,k_B/N$, $R_{\min}=0.959$, 16/16 converged replicas, zero `NaN`):** $\tilde{\tau}_\alpha = [26.1, 65.5, 448.2, 809.7]$, **`1.49 dec` ($31.0\times$)** across $[1.1, 1.6]$ (**`1.09 dec`, $12.4\times$** across $[1.2, 1.6]$).
     - `WCA_iso2` reported strictly over its 3 fully converged densities $[1.1, 1.4]$ (12/12 converged replicas, zero `NaN`): $\tilde{\tau}_\alpha = [30.9, 130.1, 1379.4]$, **`1.65 dec` ($44.7\times$)** already by $\rho=1.40$ (fixing the earlier under-equilibrated `WCA_iso2_1.40` from `351.1` to converged `1343.6`).
     - All extra runs (`WCA_sep_falsify_1.10`, `WCA_iso2_1.60_sex` at $T=1.7626$, and the lengthened $T=1.6420 / 1.6335$ diagnostics) are embedded and printed transparently in Module 6, explicitly separated from converged point estimates.
2. **`KA-LJ` at $\rho=1.20, T=0.500$ (Main vs Controls & Repeats):**
   - Old: main `79.76` vs controls `N1000_LJ1.2 = 171.40`, `dt_half_LJ = 173.42`.
   - New (lengthened $t_{\mathrm{eq}} = 1500\text{–}1800, t_{\mathrm{nve}} = 1800\text{–}2200$): main $N=600$ **`143.14`** (4 reps $[228.8, 202.5, 89.2, 117.6]$, $h_1=133.8, h_2=147.9$), `N1000_LJ1.2` **`116.67`** (3 reps $[111.0, 103.2, 139.6]$, $h_1=112.6, h_2=120.9$), `dt_half_LJ` **`216.81`** (3 reps $[153.8, 391.0, 180.4]$, $h_1=206.9, h_2=230.2$), plus Stage-0 repeat ($N=600$): $[111.2, 227.0]$ — all reported transparently with split-half checks.
3. **`KA-LJ` at $\rho=1.60$ Monotonicity & Other Cross-Table Discrepancies Fixed:**
   - Old `KA-LJ` $\rho=1.60$: $T=1.92\to 174.5$, $T=2.05\to 46.3$, **$T=2.10\to 76.2$ (non-monotonic!)**, $T=2.20\to 29.3$.
   - New `KA-LJ` $\rho=1.60$ (4 replicas each): $T=1.92\to \mathbf{254.26}$, $T=2.05\to \mathbf{45.73}$, **$T=2.10\to \mathbf{34.64}$**, $T=2.20\to \mathbf{19.52}$, $T=2.60\to \mathbf{3.82}$, $T=4.00\to \mathbf{0.56}$ — strictly monotonic across all 8 isochores (verified by assertion in Module 2).
   - Also converged and reconciled all other controls and deep states: `WCA 1.20 T=0.35` (main `94.80`, `N1000_WCA1.2` `97.25`, `dt_half_WCA` `107.89`; old was `81.1` vs `44.3` vs `98.9`); `WCA 1.40 T=1.00` (main `45.97`, `N1000_WCA1.4` `42.58`; old `61.4` vs `39.5`); `LJ 1.40 T=1.15` (main `31.24`, `N1000_LJ1.4` `33.27`; old `40.2` vs `43.2`); `WCA 1.20 T=0.295` (`1499.7`, $F_s(\text{end})=0.031$, $h_1=1438, h_2=1354$; old `3551.8`, $F_s(\text{end})=0.236$); `LJ_iso1` ($0.01\text{ dec}$ on $[1.2, 1.6]$ vs old $0.23\text{ dec}$); `LJ_iso2` ($0.18\text{ dec}$ on $[1.2, 1.6]$ vs old $0.27\text{ dec}$).
4. **Updated Accuracy & Scaling Metrics (Old $\to$ New):**
   - `1c_SNN`: `1.659` (51/56) $\to$ **`1.667` (50/56)**; `1c_SAA`: `0.925` $\to$ **`0.925`**; `bin_nmct`: `0.496` (LJ `0.523`, WCA `0.472`) $\to$ **`0.501` (LJ `0.517`, WCA `0.487`)**; `bin_hyb_raw` LJ@1.2: `0.273` $\to$ **`0.221`**; **`bin_hyb_Zatt`**: `0.484` (LJ `0.498`, WCA `0.472`, LJ@1.2 `0.286`) $\to$ **`0.486` (LJ `0.486`, WCA `0.487`, LJ@1.2 `0.289`)**.
   - Module 5 static theory: $R_{\mathrm{pair}}$ RMS `0.0080` $\to$ **`0.0082`**; WCA $\gamma_{\mathrm{pair}}$ MRE `4.34%` $\to$ **`4.47%`**; LJ $\gamma_{\mathrm{lap}}$ MRE `2.31%` $\to$ **`2.43%`**; $\gamma_{\mathrm{BD}}$ MRE `1.24%` $\to$ **`1.21%`**.
   - Module 7 scaling collapse (RMS dec): KA-LJ Dense $[1.2, 1.6]$ $h_{\mathrm{BD}}$ `0.149` $\to$ **`0.102`**, $s_{\mathrm{ex}}$ `0.111` $\to$ **`0.095`**; KA-WCA All $[1.1, 1.6]$ $s_{\mathrm{ex}}$ `0.357` (max `0.785`) $\to$ **`0.372` (max `0.808`)**; KA-WCA High $[1.4, 1.6]$ Tier-1 best-$\gamma$ `0.075` ($\gamma=5.15$) $\to$ **`0.072` ($\gamma=5.50$)**, Tier-3 $s_{\mathrm{ex}}$ `0.085` $\to$ **`0.145`**.

---

## Reviewer Request 3: Overstated Resolution of Parts (ii)–(iv) & KA-LJ vs KA-WCA Ratio Discrepancies

**Issue raised:** The claim that parts (ii)–(iv) are resolved was stronger than supported for the KA-LJ vs KA-WCA difference: `bin_hyb_Zatt` predicted LJ/WCA ratios of `1.38` vs MD `3.63` at $\rho=1.4, T=1.15$, and `1.05` vs MD `3.54` at $\rho=1.6, T=2.1$.

**Changes made:**
1. **Added a complete 16-pair matched $(\rho, T)$ KA-LJ/KA-WCA ratio audit table** to both `SOLUTION.md` and Module 4 of `verify.py` (with explicit programmatic assertions verifying both the regimes of agreement and the high-density/deep-$\rho=1.20$ deficits).
2. **Explicitly stated all discrepancies on both the old and newly converged datasets:**
   - $\rho=1.40, T=1.150$: `bin_hyb_Zatt` predicts **`1.19`** vs converged MD **`2.67`** ($-0.350\text{ dec}$; old dataset: `1.38` vs `3.63`).
   - $\rho=1.40, T=1.300$: `bin_hyb_Zatt` predicts **`1.19`** vs converged MD **`1.90`** ($-0.204\text{ dec}$).
   - $\rho=1.60, T=2.100$: `bin_hyb_Zatt` predicts **`0.99`** vs converged MD **`1.40`** ($-0.150\text{ dec}$; old unconverged dataset: `1.05` vs `3.54`).
   - $\rho=1.20, T=0.500$: `bin_hyb_Zatt` predicts **`5.49`** vs converged MD **`19.96`** ($-0.560\text{ dec}$); $\rho=1.20, T=0.550$: **`3.81`** vs **`7.64`** ($-0.302\text{ dec}$).
3. **Withdrew the blanket claim that parts (ii)–(iv) are resolved** and explicitly **limited the part (iii) claim** in `## Result`, `## Which open part`, and `## Comparison with known results` to the state points where `bin_hyb_Zatt` reproduces the LJ/WCA separation ($\rho=1.10$ and moderate-to-viscous $\rho=1.20, T\ge 0.60$), tracing the high-density failure quantitatively to the $1/T^2$ decay of $|\mathbf{M}^{\mathrm{att}}|^2$ ($K_{\mathrm{att}}/K_{\mathrm{tot}} = 0.37\%$ at $\rho=1.4, T=1.15$ and $0.09\%$ at $\rho=1.6, T=2.10$) together with missing coherent $K_{\mathrm{crs}}$ and higher-order many-body ($g^{(3)}$/cooperative) effects.
