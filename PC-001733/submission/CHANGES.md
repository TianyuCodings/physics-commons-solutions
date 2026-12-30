# Revision Summary (`CHANGES.md`) — Response to Reviewers on Issue `#11667` (Revision Round 2)

This document addresses both Reviewer Requests from **Revision Round 2** on Physics Commons Issue `#11667`, detailing every methodological upgrade, exact old-vs-new numerical change, explicitly narrowed claim, and updated public issue metadata across [`SOLUTION.md`](./SOLUTION.md), [`verify.py`](./verify.py), and [`README.md`](./README.md).

---

## Response to Revision Round 2 — Reviewer Request 1
> *"Please redo the memory comparisons at the number of rounds each workload needs, since per-round rates measured over 3 to 6 rounds do not always carry over to 7 to 18 rounds. Using your circuits and decoder with other seeds, QT-576-int at p = 0.003 run for the 8 rounds of workload M2 failed in 31 (Z) and 34 (X) of 256 shots per basis, a block failure of about 24% against your reported 3.1% and the 10% target. Please then update the pass/fail tables, pseudo-thresholds and ratios over BB, HGP and surface codes, or show convergence in the number of rounds, and drop the zero-extrapolation wording unless it holds."*

Every part of Request 1 has been addressed directly and verified end-to-end in [`verify.py`](./verify.py) (`python3 -W error verify.py`, exit `0`, zero warnings, `651.5 s` total CPU across 10 workers, `~55 s` idle / `162.2 s` under heavy host load):

1. **Reproduced and Diagnosed the Reviewer's `QT-576-int` Finding (`R=8, p=0.003`):**
   - Running our exact interleaved `QT-576-int` circuit ($D=11, P=13$) directly at M2's $R_m = \lceil 104/13 \rceil = 8$ rounds with 256 shots/basis at $p = 3\times 10^{-3}$ reproduces the reviewer's `(31,34)/256` ($\approx 24\%$) result almost to the single shot: **`(31, 33)/256` $\implies$ `p_blk = 23.44% [15.82%, 32.57%]`** (`p_L = 3.28e-2 [2.13e-2, 4.81e-2]`, **FAIL at 95%** against M2's `10%` target, versus Round 1's `3.09%` extrapolated from $R=3$).
   - **Root-cause diagnosis (Stage 5C round-convergence audit, $R = 3, 4, 6, 8, 12$):** At $R=3$, noiseless initial state preparation ($t=0$) and noiseless final data readout ($t=3$) pin spacetime errors near both temporal boundaries, artificially suppressing failure rates on high-weight ($w=9, 12$) Tanner graphs. On `QT-576-int` at $p = 3\times 10^{-3}$, BP convergence collapses across $R = 3 \to 4 \to 6 \to 8 \to 12$ (`21.9% -> 11.7% -> 0.8% -> 0.4% -> 0.0%`), driving block failure from `1.6% -> 4.6% -> 9.3% -> 23.4% -> 42.6%` (`p_L = 5.22e-3 -> 1.18e-2 -> 1.61e-2 -> 3.28e-2 -> 4.52e-2`).
   - **Decoder-iteration ablation (`QT-576-int`, $R=8, p=3\times 10^{-3}$):** Raising damped min-sum BP from `16` to `60` iterations and combination-sweep OSD from `OSD-4` to `OSD-16` only improves block failure to `(5,5)/64` $\implies$ **`15.01% [4.27%, 34.00%]`** (`conv = (4.7%, 3.1%)`, `p_L = 2.01e-2`) — still above M2's `10%` target.
   - **Sub-threshold stability check (Stage 5C):** Deep sub-threshold at $p = 2\times 10^{-3}$, `QT-576-int` (`0` failures across $R=3, 4, 6, 8, 12$), `QT-288-int` (`p_L = 0, 7.33e-4, 1.57e-3` at $R=4, 8, 12$), `HGP-400` (`1.18e-2, 1.23e-2, 9.34e-3` at $R=4, 10, 12$), and `BB-144` at $p=3\times 10^{-3}$ (`0, 5.27e-4, 5.80e-4` at $R=6, 13, 18$) remain stably sub-threshold.

2. **All Memory Comparisons Redone Directly at Actual Workload Round Counts ($R_m = \lceil 104/P \rceil \in [7, 18]$):**
   - To run all 29 Model A and 7 Model B codes directly at $R_m$ (`SC`: $18$, `BB`: $13$, `HGP`: $10$, weight-9 `QT-int`: $8$, weight-12 `QT-int` & `QT-Good-int`: $7$, `QT-seq`: $4\text{–}6$) well under the 5-minute verification budget, `verify.py` introduces a zero-dense DEM+BP compiler (`5.8x` faster, bit-for-bit exact), IEEE-754 `uint32` LUT sign-bit BP (`1.53x` faster, bit-for-bit exact), and an exact early-exit OSD-CS solver verified bit-for-bit identical against full OSD-CS on 8 `QT-144-int` $R=8$ syndromes.
   - **Major Reversal on Workload M2 ($K=24, T=104, p=3\times 10^{-3}, \epsilon=0.10$):** Directly at actual $R_m$, **ALL 15 QT blocks (`P_reg = 0.2344–1.0000`), ALL HGP (`0.3551–0.7525`), and ALL SC (`0.4321–0.7186`) FAIL at 95% confidence**; **ONLY `BB-144` (`V=59,904, P_reg=0.0136 [0.0037,0.0395]`) and `BB-288` (`V=119,808, P_reg=0.0052 [0.0001,0.0327]`) PASS at 95%** (`BB-72` is `0.1429` BORDERLINE). Round 1's claim that `QT-576-int` passes M2 is **retracted**.
   - **Updated Workload M1 ($K=16, T=104, p=2\times 10^{-3}, \epsilon=0.05$):** Finite variants `QT-288-int` ($Q=576, V=59{,}904, P_{\mathrm{reg}}=0.0059\,[0.0010,0.0188]$), `QT-432-int` ($0.0078$), and `QT-576-int` ($0.0000\,[0.0000,0.0337]$) still **PASS at 95%**, while `HGP-400` ($0.1162\,[0.0704,0.1771]$, upgraded from Round 1 BORDERLINE to **FAIL at 95%**) and `SC-d5` ($0.1584$, **FAIL at 95%**) both fail. However, `BB-72` passes at half the spacetime volume ($V=29{,}952, P_{\mathrm{reg}}=0.0155$) and `BB-144` ties `QT-288-int` ($V=59{,}904, 0/512$). Both provably good QT blocks (`QT-Good-108/128-int`), `QT-144/144b-int`, and all 4 weight-12 QT variants fail M1 at 95%.
   - **New Low-Noise Workload M0 ($K=12, T=104, p=5\times 10^{-4}, \epsilon=0.02$):** Added to evaluate the provably good QT blocks sub-threshold. **`QT-Good-108-int` passes at 95%** ($Q=204, V=21{,}420, P_{\mathrm{reg}}=0.0049\,[0.0009,0.0171]$), beating `HGP-400` ($86{,}240, 4.03\times V$), `HGP-225` ($97{,}020, 4.53\times V$), and `SC-d5` ($63{,}504, 2.96\times V$), while **`BB-72` ($Q=144, V=14{,}976$, `0/1024`, `PASS (95%)`) wins by $1.43\times$**. `QT-Good-128-int` fails M0 at 95% (`0.1212`).

3. **Exact Old (Round 1, $R=3\text{–}6$) vs New (Round 2, Actual $R_m=7\text{–}18$) Numerical Comparison:**

| Metric (Model A unless noted) | Old (Round 1, Short $R=3\text{–}6$) | New (Round 2, Actual $R_m=7\text{–}18$) | Change / Impact |
|---|---|---|---|
| `BB-72` $p_0$ | `N/A` (not in Stage 5A) | **`0.505% [0.439, 0.575]`** ($R_m=13$) | Added; wins M0 & M1 |
| `BB-144` $p_0$ | `0.647% [0.625, 0.673]` ($R=6$) | **`0.577% [0.548, 0.611]`** ($R_m=13$) | $-10.8\%$; wins M2 |
| `BB-288` $p_0$ | `0.718% [0.691, 0.742]` ($R=6$) | **`0.603% [0.570, 0.641]`** ($R_m=13$) | $-16.0\%$; passes M2 |
| `HGP-400` $p_0$ | `0.313% [0.296, 0.331]` ($R=4$) | **`0.270% [0.240, 0.298]`** ($R_m=10$) | $-13.7\%$; fails M1 at 95% |
| `HGP-625` $p_0$ | `0.414% [0.391, 0.437]` ($R=4$) | **`0.335% [0.311, 0.361]`** ($R_m=10$) | $-19.1\%$; fails M2 at 95% |
| `SC-d5` / `SC-d7` $p_0$ | `0.303%` / `0.442%` ($R=6$) | **`0.304%`** / **`0.488%`** ($R_m=18$) | Stable (within CIs) |
| `QT-Good-108-int` $p_0$ | *(not in Round 1)* | **`0.146% [0.111, 0.176]`** ($R_m=7$) | New provably good $d=6$; passes M0 |
| `QT-Good-128-int` $p_0$ | *(not in Round 1)* | **`0.046% [<0.02, 0.068]`** ($R_m=7$) | New provably good $d=4$; fails M0–M2 |
| `QT-144-int` / `QT-288-int` $p_0$ | `0.267%` / `0.346%` ($R=4$) | **`0.251%`** / **`0.305%`** ($R_m=8$) | $-6.0\%$ / $-11.8\%$ |
| `QT-432-int` / `QT-576-int` $p_0$ | `0.395%` / `0.419%` ($R=3$) | **`0.319%`** / **`0.328%`** ($R_m=8$) | $-19.2\%$ / $-21.7\%$ |
| `QT-648-int` / `QT-720-int` $p_0$ | `0.375%` / `0.368%` ($R=3$) | **`0.299%`** / **`0.291%`** ($R_m=8$) | $-20.3\%$ / $-20.9\%$ |
| `QT-480/864a/b/c-int` $p_0$ | `0.201%–0.211%` ($R=3$) | **`0.145%–0.188%`** ($R_m=7$) | Weight-12 cliff persists & deepens |
| `QT-576-int` M2 $P_{\mathrm{reg}}$ ($p=3\times 10^{-3}$) | `0.0309 [0.0077, 0.0803]` **PASS** ($R=3$ extrap.) | **`0.2344 [0.1582, 0.3257]` FAIL (95%)** ($R_m=8$ direct) | **REVERSED** (`(31,33)/256`, matches reviewer) |
| `HGP-400` M1 $P_{\mathrm{reg}}$ ($p=2\times 10^{-3}$) | `0.0757 [0.0405, 0.1268]` BORDERLINE | **`0.1162 [0.0704, 0.1771]` FAIL (95%)** | Now cleanly FAIL (95%) |
| `HGP-400 / QT-288-int` @ $2\times 10^{-3}$ | `16.06x [5.90, 42.36]` | **`16.74x [7.30, 37.91]`** (blk `19.86x`) | Holds sub-threshold |
| `HGP-625 / QT-576-int` @ $3\times 10^{-3}$ | `5.76x [2.86, 11.63]` | **`1.31x [0.93, 1.84]`** (blk `1.51x`) | Collapsed; per-round CIs overlap |
| `QT-576-int / BB-144` @ $3\times 10^{-3}$ | *(BB-144 vs QT-144 only)* | **`62.30x [28.99, 131.5]`** (blk `34.32x`) | `QT-576-int` trails `BB-144` by $>60\times$ |
| `QT-576-int / BB-288` @ $3\times 10^{-3}$ | `248.2x` @ $4\times 10^{-3}$ | **`163.82x [44.04, 549.4]`** @ $3\times 10^{-3}$ | Direct M2 separation |
| `QT-648-seq / QT-648-int` @ $3\times 10^{-3}$ | `132.8x [50.8, 330.0]` ($R=3$) | **`15.93x [10.69, 23.49]`** ($R_m=6$ vs $8$) | Still strong ($>10\times$), much smaller than $R=3$ |
| Stage 6 $N_{T,\max}^{\mathrm{mem}}(\epsilon=0.05)$ @ $3\times 10^{-3}$ | `BB-144`: `4.8`; QT: `0.0–0.5` | `BB-144`: **`2.9 [1.0,10.9]`**, `BB-288`: **`5.2 [0.8,411.2]`**; all 15 QT: **`0.0–0.1`** | All 15 QT blocks $\le 0.1$ at actual $R_m$ |
| Stage 7 Model A $n_{\mathrm{err}}^*$ / $n_{\mathrm{QT}}^*$ @ $10^{-3}$ | `1,158` / `797` ($p_{\mathrm{th}}=0.42\%$ vs $0.68\%$) | **`1,436` / `927`** ($p_{\mathrm{th}}=0.34\%$ vs $0.62\%$) | Shifted upward after actual-$R_m$ re-calibration |

4. **Dropped All "Zero-Extrapolation" Wording:**
   - Removed every claim of "zero-extrapolation" from `SOLUTION.md`, `README.md`, and `verify.py`. We state plainly that Stage 5B eliminates *temporal* extrapolation by simulating every block directly at $R = R_m = \lceil 104/P \rceil$, while $M > 1$ composes independent spatial blocks, Stage 6 surgery volumes are unsimulated architectural estimates, and Stage 7 values are illustrative scaling-law extrapolations from assumed thresholds.

---

## Response to Revision Round 2 — Reviewer Request 2
> *"The earlier request on the asymptotic family is still open: your audit shows that none of the 13 Quantum Tanner blocks meets the hypotheses of the theorem you cite, so none is shown to follow from a family with positive rate and relative distance. Please either compare at least one block that does, as the problem statement requires, or present these blocks as finite variants and withdraw the claim of a resolution of PC-001733."*

We addressed **both** halves of Request 2 simultaneously so there is zero remaining ambiguity:

1. **Constructed, Proved Family Membership For, Certified Exact Distances For, Scheduled, and Simulated TWO Provably Asymptotically Good QT Blocks (`QT-Good-108` & `QT-Good-128`):**
   - Invoking **Zhu, Lin, Zheng, & Wang (`arXiv:2612.26879`, Sec. 3, Lemma 3.3, Proposition 3.4, App. A.1 & B.1–B.2)** — whose formulation explicitly admits inverse-paired multisets with repeated generators and the identity — over uniform Kazhdan Property (T) congruence-quotient towers of $\mathrm{SL}_3(\mathbb{Z})$ (following Solution `#11114`), we implement and verify two uniform infinite families with proved $K/N = \Omega(1)$, $d/N = \Omega(1)$, and bounded check weight and qubit degree:
     - **`QT-Good-128`** ($[[128, 32, 4]]$, $G_2 = C_2 \subset \mathrm{SL}_3(\mathbb{Z}/4\mathbb{Z})$, counting rate $R \ge 1/4$, exact $\lambda = 0 < \rho^2/(2(\rho+4))$ with $\rho_{\mathrm{LB}} = 1/128$, exact certified $d_X = d_Z = 4$ via exhaustive MITM, $w_{\max}=12$, mean $w=7.3$, $\theta_{\mathrm{LB}}=2$).
     - **`QT-Good-108`** ($[[108, 12, 6]]$, our new $d=6$ congruence tower $\Gamma_3 \bmod 3^s$ with $G_2 = C_3 \subset \mathrm{SL}_3(\mathbb{Z}/9\mathbb{Z})$, counting rate $R \ge 1/9$, exact $\lambda = 0 < \rho^2/(2(\rho+4))$ with $\rho_{\mathrm{LB}} = 1/72$, exact certified $d_X = d_Z = 6$ via exhaustive MITM, $w_{\max}=12$, mean $w=9.0$, $\theta_{\mathrm{LB}}=3$).
   - Both receive lift-universal synchronous interleaved CSS schedules (`D_seq=24 -> D_int=13`, $P=15$, $-45.8\%$, full backward+forward symplectic checks verified in Stage 2; $13.19\times$ lower $p_L$ on `QT-Good-108` at $p=10^{-3}$) and full circuit-level evaluation at actual workload rounds $R_m=7$ across M0, M1, M2, and Stage 6 (`QT-Good-108-int` passes M0 beating `HGP-225/400` and `SC-d5`, yet trails `BB-72` by $1.43\times$ in spacetime volume and fails M1–M2; `QT-Good-128-int` fails M0–M2).

2. **Reclassified All 13 Published Lifted QT Blocks Strictly as Finite Variants and Withdrew Any Claim of Resolving PC-001733:**
   - `verify.py` Stage 1 now explicitly audits all 13 blocks from `2512.20532` and `2608.12509` against **both** Leverrier–Zémor (`2202.13641` Thms 17–18: abelian $4/13$, identity $10/13$, multiset $7/13$, asymmetric $10/13$, Ramanujan violated $4/13$, counting rate bound $0$ on $13/13$, $w$-robustness counterexamples at $w=5, 7$) **and** Zhu et al. (`2612.26879` Prop. 3.4: $\lambda_{\mathrm{norm}} \ge 0.333 > 0.20 \ge \rho^2/(\rho+4)$ on $13/13$).
   - Accordingly, `SOLUTION.md`, `README.md`, and `verify.py` classify all 13 published blocks strictly as **finite-size lifted QT variants**, keep **`## Claim` = `partial result`**, and **explicitly withdraw any claim of a full resolution of PC-001733**.

---

## Updated Public Issue Metadata

- **Proposed Updated Issue Title:** `[PC-1733] Partial result: Direct workload-round circuit-level comparison of provably good and finite lifted Quantum Tanner codes against BB, HGP, and surface codes`
  *(Replaces earlier title that overstated scope as a resolution or included unsimulated families.)*
- **Claim Status:** `partial result` (resolution of PC-001733 explicitly withdrawn; universal surgery protocols remain unsimulated architectural estimates and high-distance weight-$\le 9$ provably good blocks remain open).
- **`README.md` Sync Status:** [`README.md`](./README.md) has been rewritten from scratch and verified 100% synced with the revised [`SOLUTION.md`](./SOLUTION.md) and [`verify.py`](./verify.py) (zero stale Round-0/Round-1 numbers, zero "zero-extrapolation" claims, zero resolution overclaims).
- **Short Issue-Ready Section Character Counts (Anti-Truncation Verified on [`SOLUTION.md`](./SOLUTION.md)):**
  - `## Result`: **`3,346` body / `3,357` with heading** (limit `<= 3,400`) — **PASS**
  - `## Which open part`: **`1,366` body / `1,386` with heading** (limit `<= 1,400`) — **PASS**
  - `## Comparison with known results`: **`2,234` body / `2,268` with heading** (limit `<= 2,400`) — **PASS**
  - `## Sources`: **`2,545` body / `2,557` with heading** (limit `<= 2,700`) — **PASS**
  - Exact 7 required sections (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Sources`, `Comparison with known results`) — **PASS**
