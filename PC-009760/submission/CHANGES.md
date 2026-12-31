# Revision Summary for PC-009760 (Issue #15210)

This revision directly addresses all three points raised by the reviewers on Issue `#15210`. Below we quote each reviewer point verbatim and detail the mathematical, algorithmic, and numerical changes made, including old-versus-new equations, code, raw per-sample datasets, and equilibration checks.

---

## Reviewer Point 1

> **1. Please revisit `Upsilon_stag` (Derivation, Section 3): a two-interface slab shifted by `Lx/4` has `D = Q_A - Q_B = 0` with the same interface area as `|D| = dQ`, so their free-energy difference does not appear to give `2*A*Upsilon`. Please justify or replace the estimator and include the swap-MC code, per-sample data and equilibration checks that produce it.**

### Resolution: Quantitative Disproof & Complete Retirement of `Upsilon_stag`; Validated Replacements, Code, Per-Sample Data & Equilibration Checks

1. **The reviewer's objection is completely right — we confirmed it quantitatively and retired `Upsilon_stag`:**
   - **Old (retired) equation:**
     $$\Upsilon_{\rm stag}^{\rm (old)} = \frac{F(\bar{Q} = Q_{\rm mid},\, |D| = \Delta Q) - F(\bar{Q} = Q_{\rm mid},\, D = 0)}{2A}, \qquad D = Q_A - Q_B.$$
   - **Exact 3D Ising test ([`scripts/prod_ising_estimator_benchmark.py`](./scripts/prod_ising_estimator_benchmark.py), [`data/ising_estimator_benchmark.npz`](./data/ising_estimator_benchmark.npz)):** On a $12\times 6\times 6$ slab, the exact $T = 0$ energies of the aligned two-interface slab ($D = 2$) and the $L_x/4$-shifted two-interface slab ($D = 0$) are identical ($E = -1152\,J$). In finite-$T$ MC at $T = 3.0$ (where the exact APBC-vs-PBC Hasenbusch-Pinn tension is $\Upsilon_{\rm HP} = 1.3360\,J$), constraining $D = 0$ equilibrates directly into the $L_x/4$-shifted two-interface slab ($\langle |D_{\rm shifted}|\rangle = 1.642$), giving $(F(D_{\rm nat}=1.598) - F(0))/(2A) = +0.0163\,J$ (**$98.8\%$ below** the true tension), while forcing $D$ past $D_{\rm nat}$ to $1.865$ produces a spurious $+16.34\,J$ bulk over-compression artifact.
   - **Direct `3D-SS12-NA` test ([`scripts/prod_ss12_interface_final.py`](./scripts/prod_ss12_interface_final.py), [`data/ss12_interface.npz`](./data/ss12_interface.npz)):** Across 4 equilibrated $N = 288$ slabs ($L_x = 12, A = 24, T = 0.15, T_0 = 0.06$), constraining $D = 0$ yields $\langle |D_{\rm shifted}|\rangle = 0.408$ (confirming the $L_x/4$-shifted slab directly in the supercooled liquid), relaxed $D = 0.322$ yields $(F - F_0)/(2A) = -0.00136 \approx 0$, and over-compression to $D = 0.546$ yields a spurious $+0.01405$. **`Upsilon_stag` is removed entirely from the derivation and conclusions.**

2. **Three validated replacement estimators (all cross-checked in `3D-SS12-NA`, with 3D Ising validation):**
   - **Replacement A — Symmetrized Wall-Pinned Domain-Wall Thermodynamic Integration ($\Upsilon_{\rm DW}$):**
     $$\Delta F_{\rm DW} = \frac{1}{2}\big[F(+,-) + F(-,+) - F(+,+) - F(-,-)\big] = \frac{1}{2}\int_{\epsilon_{\rm lo}}^{\epsilon_{\rm hi}} \Big(\langle Q_{W_2}\rangle_{+,\epsilon_2} - \langle Q_{W_2}\rangle_{-,\epsilon_2}\Big)\,d\epsilon_2, \qquad \Upsilon_{\rm DW}^{\rm corr} = \frac{\Delta F_{\rm DW} + 2 T \ln(d_{\rm int}/a_0)}{2A}.$$
     *3D Ising validation vs. APBC-vs-PBC Hasenbusch-Pinn reference:* $1.3006$ vs. $1.3360$ ($2.6\%$) at $T = 3.0$; $0.9008$ vs. $0.9098$ ($1.0\%$) at $T = 3.5$; and clean steric-confinement convergence $0.6571 \to 0.5634 \to 0.5383$ toward $0.4850$ for $d_{\rm int} = 5, 7, 9$ at $T = 4.0$ ($0.89\,T_c$).
     *In `3D-SS12-NA` ($T = 0.15, T_0 = 0.06$):* Wide wall separation ($d_{\rm int} = 4.8\,\bar\sigma, N = 288, M = 4$) gives $\Upsilon_{\rm DW}^{\rm corr} = 0.00928 \pm 0.00181$ (matching $\Upsilon_{\rm 1D}(N=288) = 0.01088 \pm 0.00260$ and $\Upsilon_{\rm 1D}(N=216) = 0.01134 \pm 0.00097$ within $1\sigma$), while narrow steric confinement ($d_{\rm int} = 2.0\,\bar\sigma, N = 216, M = 6$) suppresses capillary wandering and yields $\Upsilon_{\rm DW}^{\rm corr} = 0.02721 \pm 0.00163$ ($0.01673 \pm 0.00155$ at $T = 0.125$).
   - **Replacement B — Bare Landau-Ginzburg Planar Tension ($\Upsilon_{\rm LG}$):**
     $$\Upsilon_{\rm LG} = \int_{Q_{\rm low}}^{Q_{\rm high}} \sqrt{2 K\,\Delta v_{\rm loc}(Q)}\,dQ,$$
     using the bare gradient stiffness $K = 0.2809 \pm 0.0067$ directly measured from $T/S_{\rm con}(k) = m^2 + K k^2$ on $N = 512, M = 20$ and the converged small-box ($N = 125$) local double-well free-energy density $\Delta v_{\rm loc}(Q)$. This gives a temperature-stable bare coupling **$\Upsilon_{\rm LG}(T=0.15, N=125) = 0.02276 \pm 0.00128$** ($w_{\rm LG} = 1.48\,\bar\sigma$) and **$\Upsilon_{\rm LG}(T=0.125, N=125) = 0.02250 \pm 0.00177$** ($N = 216$: $0.01689 \pm 0.00095$), independently agreeing with RFIM critical-scaling de-renormalization of arXiv:2105.08946's $\Upsilon_{\rm macro}(0.15) = 0.00410 \implies \Upsilon_0 = 0.01952$.
   - **Replacement C — Converged 1D Global Overlap PT-UI ($\Upsilon_{\rm 1D}$):** Reproduces arXiv:2105.08946 at $T = 0.15, T_0 = 0.06, N = 216$ ($\epsilon^* = 0.1677 \pm 0.0024$, $\sigma_\epsilon = 0.1011$ vs. $\sqrt{\Delta} \approx 0.097$, $\sigma_{\Delta f} = 0.05535$ vs. $0.0553$, $\Upsilon_{\rm 1D} = 0.01134 \pm 0.00097$; $N = 125$: $0.01435 \pm 0.00123$; $N = 288$: $0.01088 \pm 0.00260$).

3. **Full Swap-MC + Hybrid MD code, raw per-sample data, and equilibration checks shipped:**
   - Code: [`scripts/ss12_md_engine.py`](./scripts/ss12_md_engine.py), [`scripts/prod_ss12_refs.py`](./scripts/prod_ss12_refs.py), [`scripts/prod_ss12_interface.py`](./scripts/prod_ss12_interface.py), [`scripts/prod_ss12_interface_final.py`](./scripts/prod_ss12_interface_final.py), [`scripts/prod_ising_estimator_benchmark.py`](./scripts/prod_ising_estimator_benchmark.py).
   - Per-sample raw data & audits: [`data/ss12_refs_audit.json`](./data/ss12_refs_audit.json), [`data/ss12_interface.npz`](./data/ss12_interface.npz), [`data/ss12_interface.json`](./data/ss12_interface.json), [`data/ising_estimator_benchmark.npz`](./data/ising_estimator_benchmark.npz).
   - Equilibration checks included in every run and verified in `verify.py`: reference MSD ($2.57\text{--}11.36$) and Steinhardt $Q_6$ crystal audit ($\max Q_6 \le 0.093$); hi-start vs. lo-start convergence ($\langle \epsilon^*_{\rm hi} - \epsilon^*_{\rm lo}\rangle = -0.0056$ at $T=0.15, N=125$ and $-0.0130$ at $T=0.15, N=216$); PT swap acceptance ($0.14\text{--}0.17$ for 1D PT-UI, $0.53\text{--}0.63$ for Wall-DW); particle swap acceptance ($\sim 14\%$); endpoint saturation ($0.002\text{--}0.017$); MSDs ($2.3\text{--}4.2$ at $T=0.15$); and integrated autocorrelation times $\tau_{\rm int}$. Larger hi-vs-lo start lags at $T = 0.125$ (`T0125_N216`: $-0.0371$; `DW_T0125_N216_d20`: $+1.558$ vs. $+0.504$) are explicitly flagged rather than hidden.

---

## Reviewer Point 2

> **2. Please measure `V_c` for `3D-SS12-NA` or withdraw the claimed quantitative agreement with `T_c = 0.17`: your boundary formula with `Upsilon_stag` gives `T_c` of about `0.17` at `V_c = 5` but about `0.38` at `V_c = 15` and `0.89` at `V_c = 50`.**

### Resolution: We Did BOTH — Directly Measured $V_c$ in `3D-SS12-NA` AND Explicitly Withdrew the Claimed Quantitative Agreement with $T_c = 0.17$

1. **Direct measurement of $V_c$ in `3D-SS12-NA` ([`scripts/prod_ss12_vc.py`](./scripts/prod_ss12_vc.py), [`scripts/prod_ss12_vc_clean.py`](./scripts/prod_ss12_vc_clean.py), [`scripts/prod_ss12_vc_highq.py`](./scripts/prod_ss12_vc_highq.py), [`data/ss12_vc.npz`](./data/ss12_vc.npz)):**
   - Implemented and benchmarked the zero-bias two-replica Fourier estimator $\Delta(\mathbf{k}) = T^2 \widehat{S}_{\rm dis}^{(12)}(\mathbf{k})/[S_{\rm con}(\mathbf{k})]^2$ on 3D correlated-field RFIMs ($h^2_{\rm true} = 0.360, M = 48$): recovers $h^2_{\rm est} = 0.361\text{--}0.383$ and $V_c^{\rm est} = 0.82 \pm 0.19$ (true $1.00$), $5.24 \pm 0.74$ ($7.06$), $15.06 \pm 3.60$ ($18.17$), and $44.81 \pm 7.91$ ($30.77$).
   - Measured in `3D-SS12-NA` ($N = 512, L = 8.0, M = 20, T_0 = 0.06$) across 6 state points ($T = 0.15\text{--}0.32$, both low-$Q$ deeply ergodic with $\mathrm{MSD} = 16.3\text{--}33.4, |Q_1-Q_2| \le 0.0029$ and high-$Q$ two-replica with $|Q_1-Q_2| \le 0.0049, r_{\rm rep} = 0.67\text{--}0.81$):
     - Deconvolved bare correlation volume: **$V_c^{\rm bare} = 0.98 \pm 0.05\,\bar\sigma^3$** ($T=0.15$), $1.04 \pm 0.08$ ($T=0.18$), $1.26 \pm 0.12$ ($T=0.22$), and $1.38\text{--}2.65\,\bar\sigma^3$ in low-$Q$ ergodic states.
     - Dressed real-space local-overlap correlation volume: **$V_c^{\rm dressed} = 2.80 \pm 0.94\,\bar\sigma^3$** ($T=0.15$), $3.59 \pm 1.56$ ($T=0.18$), $6.33 \pm 1.65$ ($T=0.22$).
     - Box-size scaling ($N = 64, 125, 216, M = 16$): $\sqrt{N\,\mathrm{Var}(\epsilon^*)} = 0.1506, 0.1526, 0.0939$, independently confirming $V_c \ll 64\,\bar\sigma^3$.
     - Measured physical bracket: **$V_c \in [0.98, 6.33]\,\bar\sigma^3$** ($V_c^{1/6} \in [1.00, 1.36]$).

2. **Explicit withdrawal of quantitative $T_c = 0.17$ agreement and proof of why the old rigid-block finite-$T$ formula fails:**
   - Direct correlated-field finite-$T$ PT-MC (`scripts/prod_rfim_finiteT.py`, $\xi = 0.75, V_c = 7.06, h/J = 0.50, \mathcal{R}_{\rm cont} = 0.959$) gives $T_c(8,12)/J = 4.0407 \pm 0.0360$, matching microscopic UV-cutoff scaling ($4.190$, $3.7\%$ err) while **falsifying** the old rigid-block ansatz $J_{\rm eff} = \frac{1}{2}\Upsilon_0 V_c^{2/3}$ ($15.42$, **$3.8\times$ too high**). Finite-$T$ $T_c$ depends on the non-universal microscopic UV scale $a_{\rm UV}$, not $V_c^{2/3}$.
   - Auditing the old rigid-block formula (`verify.py` Suite 5b) reproduces the reviewer's numbers exactly ($T_c = 0.171, 0.381, 0.892$ at $V_c = 5, 15, 50$ for retired $\Upsilon_{\rm stag} = 0.03149$), while substituting our valid bare $\Upsilon_{\rm LG} = 0.02276$ at measured $V_c \in [0.98, 6.33]$ gives $T_c \in [0.000, 0.120]$.
   - **Updated bulk conclusion for `3D-SS12-NA`:** Rather than sitting "squarely inside the sharp-$T_K$ ordered phase" as claimed previously ($\mathcal{R}_{\rm cont} = 0.92\text{--}1.34$), with valid $\Upsilon_{\rm LG} = 0.02276$ and measured $V_c \in [0.98, 6.33]$, `3D-SS12-NA` yields **$\mathcal{R}_{\rm cont} = 1.79\text{--}2.44$** against $\mathcal{R}_c^{\rm eff} \in [2.14, 2.55]$ ($T = 0$ coupling floor $\Upsilon_0(T_K) > 0.0177\text{--}0.0241$ at $\mathcal{R}_c^{\rm eff} = 2.30$), placing `3D-SS12-NA` **right near / marginally on the ordered side of the 3D RFIM boundary**.

---

## Reviewer Point 3

> **3. Please make `verify.py` deterministic (`dw_crossing` seeds use Python's randomized `hash(label)`; three of four runs failed an assertion), include the `L <= 24` and finite-temperature RFIM production scripts behind the hardcoded values, and make the numbers in `SOLUTION.md` match the output.**

### Resolution: Bit-for-Bit Deterministic `verify.py`, Full Production Scripts & Raw Datasets, and Exact Number Alignment

1. **100% deterministic `verify.py` (zero `hash()` usage):**
   - Removed all calls to Python's randomized `hash()` (and any non-deterministic seed derivation); every live max-flow crossing, brute-force check, Metropolis check, and bootstrap resampler now uses explicit fixed integer seeds.
   - Tested with `PYTHONHASHSEED=1`, `2`, `3`, and `42` under `python3 -B -W error verify.py` from `/tmp`: **all four runs exited `0` (in `16.2–16.3 s` on an idle CPU; `< 5 min` under load) and produced bit-for-bit identical output** (excluding the final runtime timestamp).
   - All shipped production scripts in `scripts/` use `SCRIPT_DIR`-relative `../data/` paths (no hardcoded `/workspace/` paths).
   - Uses Python 3 standard library + `numpy` + `scipy` ONLY (no `numba`, no network).

2. **Full $L \le 24$ ($T = 0$) and finite-$T$ RFIM production scripts and raw datasets included:**
   - [`scripts/prod_rfim_T0.py`](./scripts/prod_rfim_T0.py) $\to$ [`data/rfim_T0_L24.npz`](./data/rfim_T0_L24.npz) & [`data/rfim_T0_L24.json`](./data/rfim_T0_L24.json) (all 15 disorder rows up to $L = 24$ with explicit integer seeds and per-sample $\Delta E_{\rm DW}$ arrays).
   - [`scripts/prod_rfim_finiteT.py`](./scripts/prod_rfim_finiteT.py) $\to$ [`data/rfim_finiteT.npz`](./data/rfim_finiteT.npz) & [`data/rfim_finiteT.json`](./data/rfim_finiteT.json) (all 5 i.i.d. + 3 correlated-field $\xi = 0.75$ PT-MC runs at $L = 8, 12$ with per-sample hot-start and cold-start Binder curves).
   - `verify.py` loads the raw per-sample `.npz` arrays and recomputes every crossing, bootstrap standard error, hot-cold check, and nonlinear phase-boundary fit live (zero unbacked hardcoded tables).

3. **Exact old-vs-new number reconciliation (every number in `SOLUTION.md` matches `verify.py` output verbatim):**

| Quantity | Previous Draft | Revised Submission (matches `verify.py` verbatim) |
|---|---|---|
| `verify.py` determinism & runtime | `hash(label)` (3/4 failed), `147.7 s` | Fixed integer seeds, 4/4 `PYTHONHASHSEED` bit-for-bit identical, `16.2–16.3 s` |
| $T = 0$ i.i.d. $(14,18)$ crossing | $2.321 \pm 0.044$ (hardcoded) | $2.2343 \pm 0.0705$ (recomputed from `data/rfim_T0_L24.npz`) |
| $T = 0$ continuum collapse ($V_c \in [7.04, 126]$) | $[2.579, 2.834]$ (mean $2.719$) | $[2.430, 2.747]$ (mean $2.549$) |
| $T = 0$ random-bond $\sigma_J/\bar{J} = 0.5$ | $2.170 \pm 0.032$ | $2.1407 \pm 0.0516$ ($-5.8\%$ vs. exact $2.27205$) |
| Finite-$T$ pure 3D Ising $T_c(0)/J$ | $4.5015 \pm 0.0049$ ($0.22\%$ err) | $4.5039 \pm 0.0012$ ($0.17\%$ err) |
| Finite-$T$ boundary fit $(p, q, \mathrm{RMSE}, \chi^2_{\rm red})$ | $(2.170, 1.612, 0.1796, 2.28)$ | $(2.3051, 1.5152, 0.2006, 1.25)$ + correlated-field UV proof |
| `3D-SS12-NA` coupling ($T=0.15, T_0=0.06$) | $\Upsilon_{\rm stag} = 0.03149 \pm 0.00596$ (**retired**) | $\Upsilon_{\rm LG}(N=125) = 0.02276 \pm 0.00128$ ($T=0.125$: $0.02250$); $\Upsilon_{\rm 1D}(N=216) = 0.01134 \pm 0.00097$; $\Upsilon_{\rm DW}^{\rm corr}(d=4.8) = 0.00928 \pm 0.00181$; $\Upsilon_{\rm DW}^{\rm corr}(d=2.0) = 0.02721 \pm 0.00163$ |
| `3D-SS12-NA` correlation volume $V_c$ | Unmeasured guess $[5, 50]\,\bar\sigma^3$ | Directly measured: $V_c^{\rm bare} = 0.98 \pm 0.05\,\bar\sigma^3$, $V_c^{\rm dressed} = 2.80\text{--}6.33\,\bar\sigma^3$ ($V_c \in [0.98, 6.33]$) |
| Claimed quantitative match to $T_c = 0.17$ | Claimed at $V_c = 5$ ($T_c \approx 0.164/0.171$) | **Explicitly withdrawn** (rigid-block formula falsified by $3.8\times$; new formula gives $0.00\text{--}0.12$) |
| `3D-SS12-NA` $\mathcal{R}_{\rm cont}$ & $T_K$ verdict | $0.92\text{--}1.34$ ("squarely subcritical", floor $0.0144$) | **$1.79\text{--}2.44$** vs. $\mathcal{R}_c^{\rm eff} \in [2.14, 2.55]$ (**near/borderline**, floor $0.0177\text{--}0.0241$) |
| `3D-HS` ($P = 40$) $\mathcal{R}_{\rm cont}$ bracket | $5.06$ vs. $1.06$ (at guessed $V_c = 15$) | $6.69$ vs. $1.40$ (at measured $V_c = 2.80$; $4.58\times$ cooling drop unchanged) |
