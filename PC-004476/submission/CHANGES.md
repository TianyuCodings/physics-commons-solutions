# Summary of Revisions for PC-004476 (Issue #11778, Revision Round 2)

This Revision Round 2 directly addresses the remaining reviewer request on issue `#11778` (`pc-intake:revision-2`) while preserving all Revision Round 1 fixes (`SOLUTION.md`, `verify.py`, `CHANGES.md`, `run_m48_benchmark.py`, `m48_benchmark_data.json`, and `suites_34_data.json` all reside directly in this submission directory). `verify.py` (Python 3 stdlib + `numpy` + `scipy` ONLY, zero `numba`, zero network) runs cleanly with `PYTHONPATH="" python3 -I verify.py` in **96.9 s (1.61 min)** (running Suites 1, 2, 5 + 6 core Suites 3–4 shards live across all 4 models and asserting `0.00e+00 < 1e-12` match against `suites_34_data.json`; `--full` runs all 26 Suites 3–4 shards live in **242.8 s [4.05 min]**) and exits with code `0`, reproducing and auditing every number reported in `SOLUTION.md` and below.

---

## Response to Round-2 Reviewer Request 1: Separate Generator Restriction from Pure Lifting on `ring_c4` (`RevGenD4` Control) and Explicitly Note `PivS3` vs. `LiftS3` at $T = 1.40$

**Reviewer's request (`pc-intake:revision-2`):**
> Please correct the statement (`SOLUTION.md`: 'Which open part' item 2 and the comparison table) that lifting gives a `3.4x` acceptance boost and a `1.66-2.09x` speedup over uniform `D4` on `ring_c4`: in `verify.py` and `run_m48_benchmark.py` the `D4` arm proposes all 7 non-identity elements, while `LiftD4` proposes only the two low-barrier generators. Either attribute the gain to that restriction, or add a reversible control using the same two generators and quote only `LiftD4`'s gain over it (please also state that reversible `PivS3` is faster than `LiftS3` at `T=1.40` in your `M=48` table).

### Root-Cause Diagnosis

The reviewer identified a genuine confound in our previous `ring_c4` comparison:
- On `ring_c4` ($\sigma^{\mathrm{tpl}} = (0.88, 0.96, 1.12, 1.04)$), the 7 non-identity elements of $D_4$ fall into two starkly separated barrier classes (quantified directly in `verify.py` Suite 2 at $T = 3.0$):
  - **2 minimal-barrier Coxeter generators** $\tau_0 = [0, 3, 2, 1]$ (`acc = 0.2924`, `med_dE = +6.936`) and $\tau_1 = [1, 0, 3, 2]$ (`acc = 0.1242`, `med_dE = +14.057`), both with $\max|\Delta\sigma| = 0.08$ (mean `acc = 0.2083`).
  - **5 non-generator elements** with $\max|\Delta\sigma| \in \{0.16, 0.24\}$ (`med_dE = +37.237` to `+82.176`, mean `acc = 0.0095`, vanishing exponentially at supercooled $T$).
- Uniform 7-element `D4` spends $5/7$ of its proposal budget on those 5 exponentially suppressed elements. Therefore, restricting proposals reversibly to $\{\tau_0, \tau_1\}$ automatically boosts acceptance by $3.14\times$ at $T = 3.0$ and $3.43\text{--}3.49\times$ at supercooled $T = 1.58\text{--}1.12$ (approaching the $7/2 = 3.50\times$ ceiling), whereas **lifting at fixed proposal set preserves the same marginal acceptance rate ($0.99\text{--}1.00\times$)**!

### Changes Made

1. **Added the reversible 2-generator control `RevGenD4` across all code and data (`verify.py`, `run_m48_benchmark.py`, `m48_benchmark_data.json`):**
   - Defined `RevGenD4` (`aid = 2` on `ring_c4`): proposes uniformly from ONLY the same two Coxeter generators $\{\tau_0 = [0,3,2,1],\; \tau_1 = [1,0,3,2]\}$ ($q(\tau_0) = q(\tau_1) = \frac{1}{2}$) with standard reversible Metropolis acceptance (analogue of `PivS3` on `otp_open`).
   - **Suite 1 (`verify.py`):** Explicitly verified exact detailed balance of `PivS3` and `RevGenD4` (`DB_rev = 6.94e-18`), exact skew detailed balance of the lifted flip kernel $Q$ (`skewDB = 6.94e-18`), and exact global balance of $P_{\mathrm{lift}}$ (`GB = 1.39e-17`).
   - **Suite 2 (`verify.py`):** Added `RevGenD4` to the zero-$\Delta t$ pure Metropolis MC Boltzmann-invariance test at $T = 3.0$ (`u = 27.0062 +/- 0.0735`, `t_u = +0.86`, `P = 50.958 +/- 0.470`, `t_P = +0.05`, `RMS_g = 0.0215`, `acc = 0.211` vs. `D4` `0.063` and `LiftD4` `0.216`) and added the per-element $D_4$ energy-barrier decomposition explaining why generator restriction alone yields the $3.14\times$ ($T=3.0$) to $3.49\times$ ($T=1.12$) acceptance jump.
   - **Suite 3 (`verify.py`):** Added live pure-NumPy `RevGenD4` on `ring_c4` ($M=20, T=1.64, t_{\mathrm{prod}}=72.0$, $R=4$), confirming `RevGenD4` vs. `D4` gives $3.31\times$ acceptance and $1.43\times$ $\tau_\alpha$ ($5.85 \to 4.10$), while pure lifting `LiftD4` vs. `RevGenD4` at this warmer $T=1.64$ is near unity ($1.02\times$ acc, $0.93\times$ [`eq=450`] / $1.08\times$ [`eq=1800`] in $\tau_\alpha$). Unified Suites 2–4 LPT sharding, replaced hot `np.einsum` calls with `norm2_3`/`dot3`, and added default live-core verification (`96.9 s [1.61 min]`, asserting `0.00e+00 < 1e-12` match vs. `suites_34_data.json`, with `--full` running all 26 shards live in `242.8 s [4.05 min]`).
   - **Suite 5 & $M = 48$ production dataset (`run_m48_benchmark.py` $\to$ `m48_benchmark_data.json`):** Generated 32 new deterministic $M = 48$ `RevGenD4` replicas ($R = 8$ at each of $T = 1.58, 1.35, 1.20, 1.12$, same equilibration/production budgets as `D4` and `LiftD4`, expanding `m48_benchmark_data.json` from 640 to 672 eq/prod records while keeping all 640 prior eq/prod + 128 hvc records bit-for-bit identical). Added automated energy-consistency checks, log-Welch $p$-values, and full decomposition tables to Suite 5.
2. **Corrected EVERY misattributed lifting statement in `SOLUTION.md` (`## Result`, `## Which open part` item 2, `## Derivation` Sec. 4, `## Verification`, and `## Comparison with known results`):**
   - Removed every claim attributing the $3.4\times$ acceptance boost or the full $1.66\text{--}2.09\times$ speedup over uniform `D4` to lifting.
   - Replaced them everywhere with the two-factor decomposition:
     - **Generator restriction (`RevGenD4` vs. uniform 7-element `D4`):** accounts for **100% of the $3.43\text{--}3.49\times$ acceptance boost** and **$1.26\text{--}1.57\times$** dynamical speedup across $T = 1.58\text{--}1.12$.
     - **Pure lifting (`LiftD4` vs. `RevGenD4` on identical $\{\tau_0, \tau_1\}$):** contributes **zero acceptance boost ($0.99\text{--}1.00\times$)**, is nearly neutral at warm $T = 1.58$ ($1.02\text{--}1.06\times$, $p = 0.0785$), and delivers a genuine supercooled dynamical speedup of **$1.36\times, 1.40\times, 1.29\times$** in $(\tau_\alpha, \tau_{\mathrm{cm}}, \tau_2)$ at $T = 1.35$ (log-Welch $p = 0.0007, 0.0074, 0.0015$), **$1.31\text{--}1.33\times$** at $T = 1.20$ ($p(\tau_\alpha) = 0.0209$), and **$1.31\times, 1.53\times, 1.63\times$** at $T = 1.12$ ($0/8$ `LiftD4` vs. $3/8$ `RevGenD4` replicas unrelaxed in $F_s^{\mathrm{cm}}$ within $t_{\mathrm{prod}} = 720$).
3. **Explicitly stated that reversible `PivS3` is faster than `LiftS3` at $T = 1.40$ on `otp_open`:**
   - Added explicit statements in `## Result`, `## Which open part` item 2, `## Verification` Suite 5 Part A (`M=48` table + caption + Part A2 decomposition table), and `## Comparison with known results` noting that at $M = 48, T = 1.40$, reversible `PivS3` achieves $(\tau_\alpha, \tau_{\mathrm{cm}}, \tau_2) = (10.04, 60.55, 61.01)$ ($4.39\times, 2.92\times, 3.43\times$ over MD) vs. `LiftS3`'s $(11.25, 69.35, 74.81)$ ($3.92\times, 2.55\times, 2.79\times$ over MD; ratio `PivS3/LiftS3` $= 0.89\times, 0.87\times, 0.82\times$; identical acceptance `0.046` vs. `0.047`; log-Welch $p = 0.44$, reflecting $1/8$ incipiently ordered `LiftS3` replica with $Q_6 = 0.336$ vs. $0/8$ for `PivS3`), whereas `LiftS3` is faster at $T = 1.25$ ($46.02, 223.55, 223.38$ vs. $79.84, 375.92, 358.92$).
4. **Minor consistency fix in `SOLUTION.md` Derivation Sec. 1:** Fixed the swapped listing of $q_{\mathrm{cm}}$ for `hetero_4mer` and `chiral_k4` from `5.1, 4.5, 4.8, 4.8` to `5.1, 4.8, 4.5, 4.8` so it matches `MODEL_SPECS` in `verify.py` and `run_m48_benchmark.py`.

---

### Old vs. New Comparison Tables (Round 2)

#### 1. `ring_c4` ($M = 48, R = 8$): Previous Confounded Claim vs. Revised Decomposition (`D4` $\to$ `RevGenD4` $\to$ `LiftD4`)

| Temperature | Old Claim (Attributed All Gain to Lifting vs. 7-el `D4`) | Revised Generator-Restriction Factor (`RevGenD4` vs. 7-el `D4`) | Revised **Pure Lifting Factor** (`LiftD4` vs. 2-gen `RevGenD4`) | Measured Relaxation Times $(\tau_\alpha, \tau_{\mathrm{cm}}, \tau_2)$: `D4` $\to$ `RevGenD4` $\to$ `LiftD4` |
| :---: | :--- | :--- | :--- | :--- |
| $T = 1.58$ | *(not decomposed)* | `acc` **$3.43\times$**; $\tau$: $1.38\times, 1.34\times, 1.33\times$ | `acc` **$1.00\times$**; $\tau$: **$1.06\times, 1.02\times, 1.03\times$** ($p=0.079$) | $(5.75, 51.50, 33.94) \to (4.15, 38.42, 25.46) \to (3.92, 37.79, 24.70)$ |
| $T = 1.35$ | `acc` $3.4\times$; $\tau$: $1.66\text{--}1.86\times$ attributed to lifting | `acc` **$3.49\times$**; $\tau$: $1.36\times, 1.26\times, 1.29\times$ | `acc` **$0.99\times$**; $\tau$: **$1.36\times, 1.40\times, 1.29\times$** (**$p=0.0007$**) | $(17.60, 150.81, 94.17) \to (12.93, 120.15, 72.83) \to (9.48, 85.73, 56.58)$ |
| $T = 1.20$ | *(not decomposed)* | `acc` **$3.47\times$**; $\tau$: $1.39\times, 1.57\times, 1.30\times$ | `acc` **$1.00\times$**; $\tau$: **$1.31\times, 1.33\times, 1.31\times$** (**$p=0.021$**) | $(48.54, 428.92, 230.19) \to (34.89, 272.34, 177.13) \to (26.72, 204.98, 135.34)$ |
| $T = 1.12$ | `acc` $3.4\times$; $\tau$: $1.93\times, >1.87\times, 2.09\times$ attributed to lifting | `acc` **$3.49\times$**; $\tau$: $1.48\times, >1.22\times, 1.28\times$ | `acc` **$1.00\times$**; $\tau$: **$1.31\times, 1.53\times, 1.63\times$** ($p=0.160$) | $(102.65, >720, 485.51) \to (69.52, 588.12, 378.01) \to (53.26, 384.52, 232.28)$ |

#### 2. `otp_open` ($M = 48, R = 8$): Reversible 2-Generator `PivS3` vs. Lifted `LiftS3`

| Temperature | `PivS3` (`acc`; $\tau_\alpha, \tau_{\mathrm{cm}}, \tau_2$) | `LiftS3` (`acc`; $\tau_\alpha, \tau_{\mathrm{cm}}, \tau_2$) | Pure Lifting Ratio `PivS3 / LiftS3` | Explicit Disclosure Added in Round 2 |
| :---: | :---: | :---: | :---: | :--- |
| $T = 1.40$ | `0.046`; $(10.04, 60.55, 61.01)$ | `0.047`; $(11.25, 69.35, 74.81)$ | `0.89x, 0.87x, 0.82x` (`acc` `1.03x`) | **Explicitly stated in Result, Which open part, M=48 table, and Comparison:** reversible `PivS3` is faster than `LiftS3` at $T = 1.40$ ($4.39\times$ vs. $3.92\times$ over MD; $p = 0.44$; $0/8$ vs. $1/8$ incipiently ordered replica). |
| $T = 1.25$ | `0.043`; $(79.84, 375.92, 358.92)$ | `0.043`; $(46.02, 223.55, 223.38)$ | `1.73x, 1.68x, 1.61x` (`acc` `0.99x`) | `LiftS3` faster ($p = 0.16$; both arms have $1\text{--}2/8$ ordered replicas). |
| $T = 1.15$ | `0.038`; $(93.22, 480.02, 478.58)$ | `0.037`; $(99.13, 421.43, 404.38)$ | `0.94x, 1.14x, 1.18x` (`acc` `0.99x`) | Mixed across observables ($p = 0.99$). |

---

## Summary of Preserved Round-1 Revisions (`pc-intake:revision-1`)

All three Revision Round 1 resolutions remain fully intact and verified in `verify.py`:
1. **Extrapolated $10^3\text{--}10^{13}\times$ speedups withdrawn** and replaced strictly with directly measured zero-extrapolation ratios ($3.92\times\text{--}28.58\times$ plus direct lower bounds where MD arrests), backed by the Suite 5 parabolic LOO instability audit (`2.93x` to `1.31e+07x` LOO span on prior 5-point MD fits).
2. **Near/below-$T_g$ equilibration claims withdrawn** and replaced by verified stationary $M=48$ windows with all three correlators ($F_s, F_s^{\mathrm{cm}}, C_2$) strictly below $e^{-1}$, $1\times$ vs. $4\times$ equilibration-length checks, old $M=20$ aging/finite-size audit, $8+8$ hot-vs-cold convergence ($4.6\text{--}31.9\times$ collapse, $F_s, F_s^{\mathrm{cm}}, C_2 \le 0.221$), and full inclusion of `run_m48_benchmark.py` and `m48_benchmark_data.json`.
3. **Fair `#7575` bond-rescaling involution + Jacobian implemented** (`AutAC_7575`, `Rev4_7575`, verified in Suites 1–3 & 5 with `med_dE_intra -> 0.000`, genuine speedups over MD, and empirical confirmation of `#7575` §2.2's anti-envelope-matching mechanism), alongside explicit prior-art credit to `arXiv:2506.21290`, polymer double-bridging MC (`arXiv:cond-mat/0306026`, Mavrantzas 2021, LAMMPS `fix bond/swap`), and Turitsyn–Chertkov–Vucelja (`arXiv:0809.0916`).
