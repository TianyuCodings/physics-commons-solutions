# Revision Summary for PC-004606 (Issue #11784 — Revision Round 2)

This document details how each of the two reviewer requests in **Revision Round 2** on issue #11784 has been investigated and addressed in the revised [`SOLUTION.md`](SOLUTION.md), [`verify.py`](verify.py), and companion script [`run_extended_scans.py`](run_extended_scans.py). All primary results are reproduced directly by running `python3 verify.py` (exit code `0`, runtime `93.8s`, `workers=10`, zero network).

*(For historical context, Revision Round 1 previously addressed: (1) removing the undocumented rate-2 isotropic pressure relaxation at line 959 and fixing per-cell clipping in `hf_step` for machine-precision energy conservation; (2) defining $k_{\parallel,\mathrm{eff}} = 2k_0$, replacing ad-hoc subgrid constants `3.5, 0.25, 0.30, 0.50` with derived RSC15/KSS14/MSK16 expressions verified against full-Stix Vlasov, and qualifying "zero free parameters" to "zero per-run retuned parameters"; and (3) correcting the rank-3 unmagnetized heat-flux uniqueness claim for the 4D purely transverse kernel and fixing the unnormalized cyclic sum.)*

---

## Round-2 Request 1: 3D Dynamo Seed-to-Seed Scatter, Grid-Resolution Dependence ($N=12, 16, 20$), & Withdrawal of Overclaimed Quantitative Agreement

### Reviewer concern
> "Please test the 3D dynamo results (Result 4, `verify.py` Section 6) over several random seeds and grid resolutions and report means and scatter, or withdraw the quantitative ranges and kinetic-agreement claims. In reruns changing only the seed, the ion-electron `gamma_B L/U` ranged from 0.68 to 5.96 and `E_B/E_K` from 0.76 to 5.06, and `N=16` and `N=20` runs also differ strongly from `N=12` (the forcing history changes with N too)."

### Root-Cause Diagnosis & Numerical Fixes
1. **Reproduced the reviewer's legacy scatter (`verify.py` Section 6C):** Rerunning the legacy Strang-split + $N$-coupled-RNG solver across seeds reproduces the scatter observed by the reviewer: for ion–electron ($m_i/m_e=100, N=12$), `seed=1` yields `g_raw*L/U = +5.96`, `E_B/E_K(6pt) = 5.06`; `seed=7` yields `+0.68`, `0.76`; `seed=42` yields `+1.01`, `0.81`; and `N=16, seed=42` jumps to `+2.73`, `2.87` with `b_max` dropping from `4.81e-3` to `3.85e-3`.
2. **Identified and fixed two genuine numerical bugs in the legacy 3D solver:**
   - **Bug A ($N$-coupled RNG & adaptive-$\Delta t$ forcing drift):** Previously, `B = rng.normal(0, 1, (3, N, N, N))` consumed $3N^3$ random numbers before drawing `fp`, and `fp` was updated at every adaptive timestep $\Delta t \propto N^{-2}$, so changing $N$ scrambled both $\mathbf{B}_0(\mathbf{x})$ and the entire forcing trajectory $\mathbf{f}(\mathbf{x}, t)$. **Fix:** Generate $\mathbf{B}_0$ in canonical low-$k$ Fourier mode order ($0.5 \le |\mathbf{n}| \le 3.5$) with a dedicated `rng_B`, and precompute the continuous-time OU forcing $\mathbf{f}(\mathbf{x}, t)$ on a fixed $\Delta t_f = 0.04$ grid with a dedicated `rng_f`, ensuring the identical physical initial condition and driving across all $N$.
   - **Bug B ($\Omega_e\Delta t \gg 1$ operator-splitting error in Strang-split `rotP`):** In the ion–electron ($m_i/m_e=100$) run, $|\Omega_e|\Delta t \approx 6\text{--}15 \gg 1$ at $N=12$. Splitting Lorentz gyration (`rotP`) outside explicit RK2 let unrotated non-gyrotropic electron pressure perturbations grow $\sim |\Omega_e|\Delta t$ times too large inside `rhs` and feed spurious $\mathcal{O}(\Delta t)$ error into $\nabla\times(m_i\nabla\cdot\mathsf{P}_e/e)$. Because $\Delta t \propto N^{-2}$, this caused a spurious $3\text{--}5\times$ monotonic drop in $B_{\mathrm{sat}}^2$ from $N=12$ to $N=20$ (confirmed by a $4\times$ timestep cut at fixed $N=12$ dropping $B^2(16)$ from $8.56\times 10^{-3}$ to $3.21\times 10^{-3}$). **Fix:** Replace external `rotP` with an **Asymptotic-Preserving (AP) IMEX** implicit Lorentz gyration $(\mathcal{I} - \Delta t\,\Omega_s\mathcal{G}_{\hat{\mathbf{b}}}^{(2)})^{-1}$ inside both RK2 stages using the closed-form 3-eigenspace resolvent already derived in Derivation Sec. 5 (strictly trace-preserving to $\le 5.0\times 10^{-17}$ across both stages, stiff inversion residual $\le 5.84\times 10^{-13}$ at $|\Omega\Delta t|=285$).
3. **Identified why seed-to-seed scatter remains large in 3D ion–electron runs (and narrowed claims accordingly):**
   - Averaging saturated diagnostics over the final third of the run ($t \ge 2T/3$) rather than just 6 snapshots ($3.2$ time units $< \tau_f = 4.0$) eliminates artificial spikes in $E_B/E_K$ when a forcing gust drops near $t=T$.
   - However, in the ion–electron ($m_i/m_e=100$) run, the early pressure-tensor-battery/Weibel term ($\nabla\times[(m_i\nabla\cdot\mathsf{P}_e - m_e\nabla\cdot\mathsf{P}_i)/e]$) boosts $B^2$ by $\sim 500\times$ in $t < 2$, while subsequent inductive growth spans only $\sim 2.4$ eddy turnovers at low $\mathrm{Re}_{\parallel,i} < 0.1$. Consequently, `g_raw*L/U` mixes the fast battery jump with slow inductive stretching and scatters across **`[0.70, 8.72]`** at $N=12$ (and `10.80` at $N=20, s=42$), and even the stage-separated post-electron-magnetization growth rate `g_ind*L/U` retains substantial scatter (`0.96 +/- 0.56 [0.38, 2.01]` at $N=12$; `1.00 +/- 0.87 [0.34, 2.23]` at $N=16$).
   - Furthermore, under bug-free AP-IMEX, even with an explicit cooling sink ($\gamma_{\mathrm{cool}}=2$), the ion–electron runs saturate at $\beta_{\mathrm{sat}} \sim 200\text{--}400$ with `Mir/FH/St = 62/33/5%` (not `63/20/17%` as in the previous Strang-split run, where the $\Omega_e\Delta t$ error artificially inflated $B^2$ to $\beta_{\mathrm{sat}} \approx 48$).
4. **Claims withdrawn & narrowed:** Withdrew all single-seed quantitative 3D dynamo ranges (`gamma_B L/U in [1.01, 1.76]`, `E_B/E_K in [0.81, 1.45]`, `beta_sat^{-1}/M_0^2 in [0.22, 0.40]`), withdrew the claim that ion–electron `gamma_B L/U = 1.01` matches St-Onge & Kunz (2018)'s $\sim 1.0$, and withdrew the claim that `cool=2` recovers St-Onge & Kunz (2018)'s `54/27/19%` stable fraction. Section 6 is now presented transparently with full multi-seed means $\pm$ standard deviations, min–max ranges, and $N \in \{12, 16, 20\}$ convergence tables as a **qualitative / order-unity multi-regime demonstration**.

### Old vs. New Section 6 Numbers

| Regime / Resolution | Metric | Previous (single seed `42`, Strang-split) | Revised AP-IMEX (`verify.py` Sec. 6A–6B, mean $\pm$ std `[min, max]`) | Extended (`run_extended_scans.py`, $n=8$ at $N=12$, $n=3$ at $N=16, 20$) |
| :--- | :--- | :---: | :---: | :---: |
| **Pair $L/d_e=126$ weak** ($N=12$) | `g_raw*L/U` / `g_ind*L/U` | `+1.43` / — | `1.04+/-0.41 [0.59, 1.85]` / `0.90+/-0.38 [0.48, 1.65]` ($n=6$) | `1.31+/-0.58` / `1.04+/-0.44` ($n=8$) |
| | `E_B/E_K` ($\langle B^2\rangle/\langle M^2\rangle$) | `1.29` | `1.08+/-0.14 [0.94, 1.34]` (`1.08`) | `1.08+/-0.13 [0.94, 1.34]` (`1.08`) |
| | $P_t$ / Mir-FH-St (%) | `1.76` / `33/13/55` | `1.82+/-0.27` / `30/12/59` | `1.83+/-0.24` / `29/12/59` |
| **Pair $L/d_e=126$ med** ($N=12$) | `g_raw*L/U` / `g_ind*L/U` | `+1.76` / — | `1.39+/-0.75 [0.18, 2.32]` / `0.91+/-0.27 [0.51, 1.40]` ($n=6$) | `1.66+/-0.80` / `1.06+/-0.37` ($n=8$) |
| | `E_B/E_K` ($\langle B^2\rangle/\langle M^2\rangle$) | `1.45` | `0.93+/-0.20 [0.65, 1.31]` (`0.87`) | `0.99+/-0.20 [0.65, 1.31]` (`0.92`) |
| | $P_t$ / Mir-FH-St (%) | `2.92` / `21/10/69` | `2.94+/-0.59` / `27/11/62` | `2.98+/-0.52` / `27/10/62` |
| **Pair $L/d_e=378$** ($N=12$) | `g_raw*L/U` / `g_ind*L/U` | `+1.22` / — | `0.73+/-0.39 [0.24, 1.31]` / `0.82+/-0.15 [0.57, 1.04]` ($n=6$) | `0.88+/-0.43` / `0.90+/-0.20` ($n=8$) |
| | `E_B/E_K` ($\langle B^2\rangle/\langle M^2\rangle$) | `1.37` | `0.73+/-0.12 [0.57, 0.91]` (`0.70`) | `0.73+/-0.10 [0.57, 0.91]` (`0.71`) |
| | $P_t$ / Mir-FH-St (%) | `3.11` / `13/4/83` | `3.40+/-0.65` / `12/5/82` | `3.47+/-0.58` / `13/6/82` |
| **Ion–e $m_i/m_e=100$** ($N=12$) | `g_raw*L/U` / `g_ind*L/U` | `+1.01` / — | `3.36+/-2.92 [0.70, 8.72]` / `0.96+/-0.56 [0.38, 2.01]` ($n=6$) | `3.51+/-2.55` / `1.14+/-0.58` ($n=8$) |
| | `E_B/E_K` ($\langle B^2\rangle/\langle M^2\rangle$) | `0.81` | `0.53+/-0.20 [0.25, 0.83]` (`0.44`) | `0.54+/-0.20 [0.25, 0.83]` (`0.47`) |
| | $P_t$ ($p_i, p_e$) / Mir-FH-St (%) | `1.82` (`1.22,0.59`) / `64/33/4` | `1.86+/-0.23` (`1.34,0.52`) / `55/43/2` | `1.88+/-0.21` (`1.36,0.52`) / `55/43/2` |
| **Ion–e grid conv.** ($N=12/16/20$) | $B_{\mathrm{sat}}^2$ ($\times 10^{-3}$) | legacy `s=42`: `10.8 / 12.2 / —` (res-indep `7.93 / 3.64 / 2.78`) | `s=42`: `3.73 / 3.44 / 4.07`; 3-seed $N=12,16$: `4.94 / 4.41` | 3-seed `[1,7,42]`: `4.94 / 4.41 / 5.22` |
| | `E_B/E_K` / $P_t$ | legacy `s=42`: `0.81 / 2.87 / 0.68` | `s=42`: `0.65 / 0.60 / 0.72` / `1.70 / 1.70 / 1.69` | 3-seed: `0.59 / 0.51 / 0.63` / `1.83 / 1.81 / 1.81` |
| **Pair-378 grid conv.** ($N=12/16/20$) | $B_{\mathrm{sat}}^2$ / `E_B/E_K` / $P_t$ | single `N=12` only | `s=42`: `0.151/0.145/0.132` / `0.72/0.54/0.47` / `3.31/3.49/3.56` | 3-seed: `0.175/0.156/0.160` / `0.63/0.50/0.50` / `3.48/3.62/3.69` |
| **Ion–e cooling** ($\gamma_{\mathrm{cool}}=2$) | $P_t$ / `b_max` / Mir-FH-St (%) | `1.03` / `2.07e-2` / `63/20/17` | `1.02` / `5.62e-3` / `62/33/5` ($n=2$ seeds) | — |

---

## Round-2 Request 2: Correction of the 2D Weibel Benchmark $\tau_{\mathrm{lin}}$ Scaling Claim

### Reviewer concern
> "Please correct the statement in Result 4 that the 2D benchmark reproduces the `(L/d_e)^(-1/4) S_0^(-3/8)` scaling cleanly: your `tau_lin` values (0.559 to 0.397, and 0.559 to 0.453) correspond to exponents of about -0.49 and -0.52. Either remove the claim or show a fit over enough points that supports it."

### Scientific Diagnosis & Resolution
1. **Withdrew and corrected the erroneous claim in Result 4, Claim, Verification, and Comparison:** The previous 2-point comparisons ($L/d_e \in \{64, 128\} \Rightarrow$ slope $-0.494$; $S_0 \in \{0.2, 0.3\}$ at $L/d_e=64 \Rightarrow$ slope $-0.518$) did **not** support the asymptotic $(L/d_e)^{-1/4} S_0^{-3/8}$ scaling.
2. **Regime diagnosis from Zhou et al. (2022, `arXiv:2110.01134`, Eqs. 15 & 18) & 1D $\kappa(\tau)$ / WKB analysis (`verify.py` Sec. 3C):**
   - In Zhou et al. (2022), $\tau_{\mathrm{lin}} \sim (L/d_e)^{-1/(\kappa\alpha+1)} S_0^{-\alpha/(\kappa\alpha+1)}$. Both $L/d_e = 64$ and $128$ at $S_0=0.2$ lie in the **post-plateau regime** ($L/d_e \lesssim 200$, $\tau_{\mathrm{lin}} > \tau_0 \approx 0.25$, where $\kappa = \mathrm{d}\ln\Delta/\mathrm{d}\ln\tau$ drops from $2$ down to $0.6\text{--}1.0$). In this post-plateau regime, Zhou et al. (2022) themselves predict and measure $\tau_{\mathrm{lin}} \sim (L/d_e)^{-1/2}$ (NOT $-1/4$) and steeper-than-$-3/8$ $S_0$ scaling.
   - Only for $L/d_e \gtrsim 200$ (**pre-plateau regime**) do the exponents begin flattening toward the deep asymptotic $(-1/4, -3/8)$ prediction (which Zhou et al. 2022 note requires $\tau_{\mathrm{lin}} \lesssim 0.1$, i.e. $L/d_e \gtrsim 10^4$).
3. **Replaced the 2-point check with multi-point OLS log-log fits (with standard errors and $R^2$) across both regimes (`verify.py` Sec. 4B–4C & 3C, extended in `run_extended_scans.py`):**

| Scan & Regime | Points | Fitted Power-Law Exponent ($\pm$ SE) | $R^2$ | Theoretical / Zhou (2022) Reference |
| :--- | :--- | :---: | :---: | :--- |
| **Previous claim (withdrawn)** | 2 pts ($L/d_e=64,128$; $S_0=0.2,0.3$) | $-0.494$ ($L/d_e$), $-0.518$ ($S_0$) | — | Erroneously claimed to match $(-1/4, -3/8)$ |
| **2D UM10 $L/d_e$ post-plateau** (`verify.py` 4B) | $n=6$: $\{32, 48, 64, 96, 128, 192\}$ ($n=5$: $48\text{--}192$) | **$-0.5553 \pm 0.0586$** (**$-0.4543 \pm 0.0239$**) | `0.9574` (`0.9917`) | Zhou (2022) post-plateau: $-1/2 = -0.500$ |
| **2D UM10 $L/d_e$ pre-plateau** (`verify.py` 4B) | $n=3$: $\{192, 256, 384\}$ (local $256\to 384$) | **$-0.4354 \pm 0.0653$** (**$-0.3441$**) | `0.9780` | Flattening toward $-1/4$ (steeper than PIC due to $\alpha_{\mathrm{UM10}} \approx 1.35$ vs. $\alpha_{\mathrm{PIC}} \approx 2$) |
| **2D UM10 $L/d_e$ extended** (`run_extended_scans.py`) | $n=5$: $\{256, 384, 512, 768, 1024\}$ (local $768\to 1024$) | **$-0.3561 \pm 0.0077$** (**$-0.296$**) | `0.9986` | Monotonic approach toward $-1/4 = -0.250$ |
| **2D UM10 $S_0$ post-plateau** (`verify.py` 4C) | $n=5$: $S_0 \in \{0.10, 0.15, 0.20, 0.30, 0.40\}$ at $L/d_e=64$ | **$-0.5435 \pm 0.0431$** | `0.9815` | Post-plateau (steeper than $-3/8$) |
| **2D UM10 $S_0$ pre-plateau** (`verify.py` 4C) | $n=5$: $S_0 \in \{0.10, 0.15, 0.20, 0.30, 0.40\}$ at $L/d_e=384$ | **$-0.3868 \pm 0.0043$** | `0.9996` | Asymptotic $-3/8 = -0.375$ (within $3.1\%$) |
| **2D UM10 $S_0$ extended fine** (`run_extended_scans.py`) | $n=5$: $S_0 \in \{0.10..0.40\}$ at $L/d_e=512$ ($N=224, \Delta t=0.40$) | **$-0.3845 \pm 0.0026$** | `0.9999` | Asymptotic $-3/8 = -0.375$ (within $2.5\%$) |
| **1D WKB-UM10 asymptotic** (`verify.py` 3C) | $L/d_e = 64 \to 65536$ | local $L/d_e$: **$-0.381 \to -0.268$**; $S_0$: **$-0.697 \to -0.400$** | — | Confirms asymptotic $(-1/4, -3/8)$ requires $L/d_e \gtrsim 10^4$ |
