# Response to Reviewer Requests on Issue #11685 (PC-001905)

Every numbered request in the review of issue `#11685` has been addressed by regenerating the entire $N = 1024$ and $N = 400$ atomistic datasets from scratch with bundled deterministic generation code, quantitative Swap Monte Carlo equilibration proofs, strict Cholesky minimum certification, analytical linear-response probing, direct live pure-NumPy traceability spot-checks, and explicitly narrowed scope claims.

---

## Request 1: Traceable $N = 1024$ Atomistic Code, Seeds/Configurations, and Equilibration Evidence

> *"Please add the code that produced the N=1024 data embedded in verify.py (glass preparation with swap Monte Carlo, cavity probing and athermal quasistatic shear), together with the seeds or configurations and evidence of equilibration at each T_p, because at present the headline accuracy, the ablations and the extracted renewal law cannot be traced back to any atomistic calculation."*

### Changes Made
1. **Added full deterministic atomistic generator (`generate_data.py`):** Implements the entire pipeline from scratch—exact detailed-balance rank-window Metropolis Swap MC (`rank_swap_mc`), Nyquist-safe FIRE 2.0 minimization with dense Cholesky strict positive-definiteness certification (`minimize_to_certified_is`), exact unprojected + PSD-SCHM + Frozen Matrix cavity probing (`CavityProbeFast`), and high-precision held-out AQS shear ($\Delta\gamma = 10^{-3}$, $\max|\mathbf{F}| \le 10^{-8}$ on every step)—replacing the untraceable opaque base64 payload (`N1024_BENCHMARK_B64`) in the previous `verify.py`.
2. **Bundled all raw atomic configurations, seeds, and benchmarks in `data/` (`3.62 MB` total):**
   - `data/configs_n1024.npz` (`2.07 MB`): all **96** minimized $N=1024$ inherent structures (`pos`, `sig`, `seeds`, `chain_seeds`, `Tps`, `roles`, `e_IS`, `s0`, `P0`, `mu`, `K`, `fmax`, `lam_min_H`)—32 independent static extraction glasses (8 per $T_p$) + 64 strictly disjoint held-out AQS test glasses (16 per $T_p$).
   - `data/configs_n400.npz` (`1.32 MB`): all **80** $N=400$ glasses (16 static + 64 held-out AQS), including **both** pre-quench equilibrated thermal liquid states (`pos_th`, `sig_th`) and certified inherent structures.
   - `data/equilibration_evidence.json` (`20.9 KB`): canonical detailed-balance cross-checks (Swap MC vs. pure translational Standard MC at $T_p = 0.500$ and $0.400$), energy traces $e_{\text{th}}(t)$ and $e_{\text{IS}}(t)$, production relaxation times $\tau_\alpha^{\text{swap}}$ and $\tau_\sigma^{\text{swap}}$, final decorrelation values $F_s(k^*, t_{\text{prod}})$, $C_\sigma(t_{\text{prod}})$, test-chain snapshot separation $F_s(k^*, \Delta t_{\text{sep}})$, MSD, $\langle|\Psi_6|\rangle$, and low-$k$ partial structure factor $S_{\text{small}}(k_{\min})$ at every $(N, T_p)$.
   - `data/benchmark_n1024.json.gz` (`146.5 KB`) and `data/benchmark_n400.json.gz` (`59.9 KB`): complete static cavity probe records (including unprojected `mu_loc_raw`, `mu_glob_raw`, PSD `mu_loc_psd`, `mu_glob_psd`, `n_neg_SBB`, `min_ev_SBB`, and full 6-tuple raw events before filtering) plus all held-out AQS curves.
3. **Direct live pure-NumPy traceability audits in `verify.py` (Suites 1 & 3, stdlib + `numpy` + `scipy` only, 24.73s):**
   - **Suite 1** recomputes energy and forces directly from raw coordinates on **all 176 saved glasses** (`max|e_IS diff| = 6.38e-16`, `max|F| = 9.99e-12`) and runs stratified dense Cholesky certification (`16/16` strictly PD, `max|dmu/mu| = 0.00e+00`).
   - **Suite 3** loads raw `(pos, sig)` from `data/configs_n1024.npz` and re-runs live pure-NumPy cavity probing on 4 cavities across $T_p = 0.500, 0.065$ (`max|linear diff| = 4.83e-6`, `max|dgc| = 0.00e+00`, `max|dtc| = 4.39e-7`, `max|core dMp| = 4.97e-6`) and 20 live pure-NumPy AQS steps on held-out $T_p = 0.065$ (`max|dsxy| = 4.18e-6`).

### Updated Traceable $N = 1024$ Numbers (Old Untraceable $\to$ New Traceable)
- Equilibration ($N=1024$): $T_p=0.500$ ($e_{\text{IS}}=0.22918 \pm 0.00099$, $136.5\,\tau_\alpha$, $F_s=-0.007$), $0.160$ ($0.20076 \pm 0.00078$, $49.9\,\tau_\alpha$, $F_s=-0.012$), $0.100$ ($0.17775 \pm 0.00089$, $35.5\,\tau_\alpha$, $F_s=+0.002$), $0.065$ ($0.15674 \pm 0.00051$, $18.2\,\tau_\alpha$, $F_s=+0.024$).
- Static $k=1 \to 2$ AR(1) renewal law ($N=1024$, $n=1{,}023$ pairs): pooled $\rho_{\text{mem}} = 0.372 \to 0.369$, $\tau_{c,\infty} = 0.249 \to 0.264$, $\sigma_\eta = 0.146 \to 0.144$; cross-$T_p$ ensemble $\rho_{\text{mem}} = 0.418 \to 0.458$, $\tau_{c,\infty} = 0.243 \to 0.247$.
- Out-of-sample EPM accuracy ($N=1024$, 64 held-out AQS glasses):
  - `OURS_pooled_AR1`: RMSE `0.0249` $\to$ **`0.0192`** (peak `8.6%` $\to$ `9.5%`, ss `7.2%` $\to$ `7.0%`, overshoot `3.4%` $\to$ `7.2%`, drop `8.0%` $\to$ `17.4%`; ultrastable $T_p=0.065$ RMSE `0.0272` $\to$ **`0.0196`**, peak `0.352` vs. `0.356`, ss `0.187` vs. `0.182`, drop `0.0364` vs. `0.0368`).
  - `OURS_singleTp_AR1`: RMSE `0.0242` $\to$ **`0.0212`** (peak `9.4%` $\to$ `11.2%`, ss `7.8%` $\to$ `10.4%`, overshoot `4.3%` $\to$ `7.9%`, drop `8.8%` $\to$ `17.6%`).
  - `ABL_A_instant_rejuv`: RMSE `0.0255` $\to$ `0.0197` (drop error `13.0%` $\to$ `41.4%`; at $T_p=0.065$, `OURS_pooled_AR1` cuts RMSE by `26.4%`, `0.0196` vs. `0.0266`).
  - `ABL_E_FrozenMatrix`: RMSE `0.2736` $\to$ `0.3108` (`16.2x` worse than `OURS_pooled_AR1`).

---

## Request 2: Reconciliation of $N = 1024$ Claims with Live $N = 400$ Results, Seed `7001`, and Restricted Scope Claims

> *"Please reconcile the headline claims with your own live N=400 test, where the RMSE is 0.058 at T_p=0.5 and 0.106 at T_p=0.065 (against about 0.025), the T_p=0.5 peak stress is underpredicted by about 41%, and glass seed 7001 (nearly unstable, bulk modulus about 1.1) gives local shear moduli from about -30 to 51 times the bulk value; either fix the probe for such cases or restrict the claims about accuracy, 0.1-1.8% modulus agreement and freedom from boundary artifacts to where they are shown to hold."*

### Root Causes Diagnosed and Fixed
1. **Seed `7001` unconverged saddle-point bug (diagnosed & live-verified in `verify.py` Suite 2):**
   - In the previous `verify.py`, `fire_minimize_vec(..., max_steps=4000, dt0=0.05)` had `dt_max = 0.40` (above the soft-sphere Nyquist stability limit $\sim 0.06$) and never checked convergence or Hessian stability. On seed `7001`, it stopped unconverged at a **saddle point** ($\max|\mathbf{F}| = 4.17\times 10^{-3}$, $\lambda_{\min}(\mathcal{H}_{\text{free}}) = -0.05357 < 0$), producing the spurious bulk shear modulus $\mu_0 = 1.096$ and causing the finite-difference probe (`dg = 1e-4`) to jump off the saddle (yielding $\mu_{\text{loc}}/\mu_0 \in [-30.2, +50.9]$). That broken $\mu_0 = 1.096$ also dragged down the 2-glass $T_p=0.5$ average $\mu_0$ by $\sim 30\%$ and inflated $e_{0,i} = \tau_{0,i}/\mu_s$ by $5\times$, causing the $41\%$ peak underprediction.
   - **Fix:** Replaced legacy FIRE with Nyquist-safe **FIRE 2.0** ($\Delta t_{\max} = 0.055$, half-step backtracking) plus mandatory **Cholesky strict PD certification** ($\mathcal{H}_{\text{free}} \succ 0$, $\max|\mathbf{F}| < 10^{-11}$), replaced finite-difference cavity moduli with **exact analytical linear-response differentiation**, and normalized initial strains by the ensemble continuum shear modulus $\bar{\mu}_0(T_p)$. Applied live in Suite 2 to the exact same pre-quench seed `7001` configuration, this yields $\max|\mathbf{F}| = 9.91\times 10^{-12}$, $\lambda_{\min} = +0.03410$, $\mu_0 = 4.850$, exact unprojected $|\mu_{\text{glob}}^{\text{raw}} - \mu_0|/\mu_0 \le 2.38\times 10^{-15}$, and **all 16 cavities positive** with $\mu_{\text{loc}}^{\text{psd}}/\mu_0 \in [0.76, 1.29]$.
2. **Legacy $N = 400$ $T_p = 0.065$ `RMSE = 0.1056`:**
   - Caused by grossly unequilibrated MD ($e_{\text{IS}} = 0.181$ vs. true $0.160$) plus coarse, under-converged AQS (`dg = 3.5e-3, max_steps = 800`) freezing avalanches mid-drop. With genuinely equilibrated Swap MC configs and converged AQS (`dg = 1e-3, fmax <= 1e-8`), $N = 400$ $T_p = 0.065$ RMSE drops **$2.8\times$** from `0.1056` to **`0.0382`** (`OURS_singleTp_AR1`, peak `0.381` vs. `0.394` [$3.3\%$ error]) and `0.0445` (`OURS_pooled_AR1`), while $T_p = 0.500$ RMSE drops from `0.0583` to **`0.0375`** (`OURS_pooled_AR1`, peak underprediction cut from $41\%$ to $24\%$).
3. **Explicitly restricted claims where physical finite-size and near-marginal effects remain:**
   - **Exact linear equivalence vs. PSD stiffening:** Unprojected SCHM matches $\mu_0$ to machine precision on *every* strictly stable glass and cavity; **PSD-SCHM** introduces a positive stiffening whenever $n_{\text{neg}}(\mathbf{S}_{BB}) > 0$. We corrected the erroneous previous statement that $T_p=0.065$ has zero negative modes ($n_{\text{neg}} > 0$ actually occurs in $21.9\%$ of $N=1024$ cavities at $T_p=0.065$, up to $95.1\%$ at $T_p=0.500$, though global stiffening averages only $0.01\%$ at $T_p=0.065$ and $0.98\%$ at $T_p=0.500$).
   - **Per-cavity vs. ensemble modulus agreement & genuine near-marginal glasses:** We explicitly restrict the `0.2%–1.9%` modulus agreement (`-0.37%` to `+1.87%`) to **$N = 1024$ ensemble averages**. Individual cavities exhibit broad physical heterogeneity including negative local moduli near soft spots ($\mu_{\text{loc}}^{\text{psd}}/\mu_0 \in [-1.33, 1.95]$ at $T_p=0.500$), and even a **strictly certified** near-marginal minimum (e.g., $N = 400, T_p = 0.160$ seed `201002`: $\lambda_{\min} = +0.0445$, $\max|\mathbf{F}| < 10^{-11}$, yet $\mu_0 = 0.864$) shows up to $+292.9\%$ PSD stiffening on $\mu_{\text{glob}}^{\text{psd}}$ and $\mu_{\text{loc}}^{\text{psd}}/\mu_0 \in [-1.89, +6.85]$.
   - **Explicit $N = 400$ vs. $N = 1024$ finite-size reconciliation:** Full equilibrated $N = 400$ benchmark (Suite 4) gives mean RMSE `0.0459` (`singleTp`) / `0.0487` (`pooled`) vs. FM `0.3041` ($6.2\times\text{–}6.6\times$ reduction), compared to `0.0192`–`0.0212` at $N = 1024$. We explicitly trace this residual gap to (i) cavity-plus-shell crowding at $L = 20$ ($2(R+R_{\text{margin}}) = 10.30\sigma > L/2 = 10.0\sigma$, occupying $20.8\%$ of the box vs. $8.1\%$ at $L = 32$, lowering $\tau_{c,\infty}$ from `0.264` to `0.221`), (ii) coarse $M = 4$ lattice forcing $\ell^2 = 25.0 < A_p \approx 29.2\text{–}31.7$, and (iii) small-sample sensitivity to near-marginal glasses (`seed 201002`), and explicitly restrict the $\sim 0.02$ RMSE claim to $N \ge 1024$ ($L \ge 32\sigma \gtrsim 6\ell$).

---

## Request 3: Proper Equilibration of $N = 400$ Glasses

> *"Please equilibrate the live N=400 glasses properly or relabel them, since the few thousand MD steps in verify.py do not establish equilibrium at T_p=0.065 (the Suite 1 glass prepared by that routine has an inherent-structure energy of 0.181, compared with 0.164 for your N=1024 set at the same label and 0.183 for your T_p=0.1 set)."*

### Changes Made
1. **Replaced the short MD routine with genuine Swap MC equilibration at $N = 400$:** Every $N = 400$ glass in `data/configs_n400.npz` is now equilibrated using the exact same rank-window Swap MC protocol as $N = 1024$ (`20k`, `50k`, `110k`, and `240k` sweeps for $T_p = 0.500, 0.160, 0.100, 0.065$), achieving $T/\tau_\alpha^{\text{swap}} = 133.4\times, 48.9\times, 36.2\times, 21.8\times$ and $|F_s(k^*, t_{\text{prod}})| \le 0.021$.
2. **Verified $e_{\text{IS}}$ consistency between $N = 400$ and $N = 1024$ at every $T_p$:**
   - $T_p = 0.500$: $e_{\text{IS}} = 0.22608 \pm 0.00232$ ($N=400$) vs. $0.22918 \pm 0.00099$ ($N=1024$).
   - $T_p = 0.160$: $e_{\text{IS}} = 0.20046 \pm 0.00099$ ($N=400$) vs. $0.20076 \pm 0.00078$ ($N=1024$).
   - $T_p = 0.100$: $e_{\text{IS}} = 0.17574 \pm 0.00127$ ($N=400$) vs. $0.17775 \pm 0.00089$ ($N=1024$).
   - $T_p = 0.065$: $e_{\text{IS}} = \mathbf{0.15986 \pm 0.00144}$ ($N=400$, Suite 1 glass seed `203001` has **`e_IS = 0.15904`** vs. legacy unequilibrated `0.1810`!) matching $N = 1024$ **`0.15674 \pm 0.00051`**.
3. **Live pure-NumPy Swap MC checks in `verify.py` Suite 1:**
   - Evolves a saved pre-quench equilibrated $N = 400, T_p = 0.065$ thermal liquid (`pos_th`, `sig_th`) live in pure-NumPy checkerboard Swap MC, verifying thermal energy stationarity (`e_th = 0.22538 -> 0.21811`) and equilibrium inherent-structure energy (`e_IS = 0.16039`, strictly PD).
   - Also equilibrates a fresh $N = 400, T_p = 0.500$ glass completely from scratch in pure NumPy (`e_IS = 0.23596`, $\mu_0 = 3.786$, $\lambda_{\min} = +0.0233$).

---

## Additional Audit Fixes
- **Earlier Physics Commons submission (#8163):** Corrected the previous draft's claim of "no earlier submissions" by reading and directly comparing against open Physics Commons issue `#8163` in `## Comparison with known results`.
- **Verified sources only:** Restricted `## Sources` strictly to the primary papers and Physics Commons issues that were directly downloaded/opened and verified, with exact DOIs, arXiv IDs, and URLs.
