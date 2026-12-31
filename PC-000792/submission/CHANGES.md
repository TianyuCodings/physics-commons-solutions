# Revision Summary (`CHANGES.md`) — PC-000792 (Issue #11884, Revision Round 2)

This Revision Round 2 addresses the reviewer's request on issue #11884 (`pc-intake:revision-2`). All updated calculations, matched-condition numerical master-equation checks (upgraded from RK2 to RK4 for $<10^{-9}$ step-size convergence), LNA zero-crossings, observable-matched comparisons, and all previously accepted Blocks 2–5 analyses are reproduced deterministically offline by [verify.py](verify.py) (runtime ~62 s, exit code 0).

---

## Revision Round 2 — Point 1: Correcting the noise-signature amplification factor (`26.8x` / `39.8x` / `27–40x`) and reporting slopes at clearly stated matched conditions

### What was requested
> 1. Please correct the noise-signature amplification factor (Result item 2, Verification Block 1, and the '27-40x' in 'Comparison with known results'): 26.8x and 39.8x compare the reset case at M=60, rho=2 with half partitioning at M=120, rho=1, so they are not the effect of changing m(0) alone. Changing only f with your exact_me_moments (kappa set as in verify.py) gives about 141x at M=60, rho=2, and about -11x at M=120, rho=1 (the reset slope is slightly negative); reporting slopes at clearly stated matched conditions, or dropping the single factor, would settle it.

### Diagnosis of the error
In the previous submission's Block 1 of `verify.py` and `SOLUTION.md`, the quoted amplification factors (`26.8x` deterministic, `39.8x` binomial, summarized as `27–40x`) divided the direct master-equation (ME) secant slopes of physical half-partitioning ($f=0.5$) evaluated at **$(M=120, \rho=1.0)$** (`+0.00825` det, `+0.01223` binom) by the reset ($f=0$) slope evaluated at a **different parameter point $(M=60, \rho=2.0)$** (`+0.00030`). That comparison conflated changing $m(0)$ ($f$) with simultaneously changing $(M, \rho)$—and did not even match the deterministic slope $\alpha$ ($\alpha(2, 0) = -0.400$ vs. $\alpha(1, 0.5) = -0.500$).

Moreover, an analytical study of Theorem 2 shows why **no single dimensionless slope ratio** is well-defined across $(\rho, M)$:
- With $\kappa = (1+\rho)M\frac{1 - f 2^{-\rho}}{2 - 2^{-\rho}}$ normalizing deterministic $S_d^*(1)=2$, differentiating $\ln\mathrm{CV}_\Delta^2(s_b)$ at $s_b=1$ yields $\frac{d\ln\mathrm{CV}_\Delta^2}{ds_b}\big|_1 = \frac{d\ln\operatorname{Var}(S_d\mid s_b)}{ds_b}\big|_1 - 2\alpha(\rho, f)$, where larger-born cells have smaller $\operatorname{Var}(S_d\mid s_b)$ ($<0$) while shrinking $\Delta(s_b)$ raises $1/\Delta^2$ ($-2\alpha > 0$).
- Because Nieto et al.'s reset ($f=0$) suppresses $|\alpha|$ by $2.5\text{--}3.6\times$, the variance decrease dominates below $\rho \approx 2$: the $M$-independent LNA $[0.7, 1.3]$ secant slope is **negative** for $0 < \rho < \rho^*_{\text{sec}} = 1.9843$ (local slope at $s_b=1$ negative up to $\rho^*_{\text{loc}} = 2.2796$) and passes through zero near $\rho \approx 2$.
- Consequently, changing only $f$ produces a ratio that changes sign and blows up near the $f=0$ zero-crossing (reproducing the reviewer's RK2 numbers of $+141.1\times$ at $M=60, \rho=2$ and $-11.3\times$ at $M=120, \rho=1$ for deterministic $f=0.5$; upgrading `exact_me_moments` from RK2 to RK4 for $<10^{-9}$ convergence refines the near-zero reset slope at $M=60, \rho=2$ from `+0.000308` to `+0.000302`, yielding $+143.6\times$ and $-11.3\times$).

### Changes made
1. **Dropped the single amplification factor everywhere:** Removed every occurrence of `26.8x`, `39.8x`, and `27–40x` across [SOLUTION.md](SOLUTION.md) (`Result` item 2, `Verification` Block 1, `Comparison with known results`) and [verify.py](verify.py) (Block 1).
2. **Reported closed-form LNA & RK4-converged direct ME slopes at clearly stated matched conditions** (all with $\kappa = (1+\rho)M(1 - f 2^{-\rho})/(2 - 2^{-\rho})$ preserving $S_d^*(1)=2$, secant slope over $s_b \in [0.7, 1.3]$):
   - **Matched $(M=60, \rho=2.0)$** (varying only $f$):
     - Reset ($f=0$, det; $\kappa=102.86$, $\alpha=-0.400$): LNA `[0.0314, 0.0327, 0.0315]` (`+0.0001`), Direct ME `[0.0297, 0.0308, 0.0299]` (**`+0.0003`**, 6-dec `+0.000302`, near zero-crossing), max rel. err `6.07%`.
     - Half ($f=0.5$, det; $\kappa=90.00$, $\alpha=-0.750$): LNA `[0.0450, 0.0646, 0.0763]` (`+0.0522`), Direct ME `[0.0455, 0.0631, 0.0716]` (**`+0.0434`**, 6-dec `+0.043406`; $+143.6\times$ vs. near-zero reset), max rel. err `6.55%`.
     - Half ($f=0.5$, binom; $\kappa=90.00$, $\alpha=-0.750$): LNA `[0.0452, 0.0656, 0.0792]` (`+0.0568`), Direct ME `[0.0461, 0.0653, 0.0761]` (**`+0.0499`**, 6-dec `+0.049913`; $+165.1\times$), max rel. err `4.13%`.
   - **Matched $(M=120, \rho=1.0)$** (varying only $f$):
     - Reset ($f=0$, det; $\kappa=160.00$, $\alpha=-0.200$): LNA `[0.0121, 0.0120, 0.0117]` (`-0.0008`), Direct ME `[0.0120, 0.0119, 0.0116]` (**`-0.0007`**, 6-dec `-0.000732`, strictly negative), max rel. err `1.07%`.
     - Half ($f=0.5$, det; $\kappa=120.00$, $\alpha=-0.500$): LNA `[0.0248, 0.0292, 0.0303]` (`+0.0091`), Direct ME `[0.0248, 0.0288, 0.0298]` (**`+0.0082`**, 6-dec `+0.008250`; sign-reversed ratio $-11.3\times$), max rel. err `1.78%`.
     - Half ($f=0.5$, binom; $\kappa=120.00$, $\alpha=-0.500$): LNA `[0.0257, 0.0312, 0.0336]` (`+0.0131`), Direct ME `[0.0259, 0.0312, 0.0333]` (**`+0.0122`**, 6-dec `+0.012231`; sign-reversed ratio $-16.7\times$), max rel. err `0.88%`.
   - **Matched $(M=120, \rho=0.25)$** (Männik 2018 basal+pulse regime):
     - Reset ($f=0$, det; $\kappa=129.41$, $\alpha=-0.049$): ME `[0.0092, 0.0092, 0.0091]` (**`-0.0002`**), max rel. err `0.15%`.
     - Männik ($f=0.39$, binom; $\kappa=86.97$, $\alpha=-0.121$): ME `[0.0203, 0.0207, 0.0207]` (**`+0.0006`**), max rel. err `0.13%`.
   - **Observable-matched slow-growth comparison** ($S_d^*(1)=2$, matched $\alpha \in \{-0.35, -0.40, -0.50\}$, matched baseline $\mathrm{CV}_\Delta^2(1)\approx 0.030$):
     - $\alpha = -0.35$: Reset ($M=60, \rho=1.744, f=0$) ME slope **`-0.0005`** vs. Half det ($M=106, \rho=0.621$) **`+0.0027`** and Half binom ($M=120, \rho=0.621$) **`+0.0062`**.
     - $\alpha = -0.40$: Reset ($M=66, \rho=2.000, f=0$) ME slope **`+0.0003`** vs. Half det ($M=110, \rho=0.737$) **`+0.0044`** and Half binom ($M=122, \rho=0.737$) **`+0.0079`**.
     - $\alpha = -0.50$: Reset ($M=76, \rho=2.538, f=0$) ME slope **`+0.0025`** vs. Half det ($M=116, \rho=1.000$) **`+0.0085`** and Half binom ($M=126, \rho=1.000$) **`+0.0117`**.
3. **Updated `Derivation` (Theorem 2) and LNA error bounds:**
   - Added the closed-form derivation of the $\frac{d\ln\operatorname{Var}}{ds_b} - 2\alpha(\rho,f)$ competition, closed-form rational LNA local slopes at $\rho=1$ ($M\cdot d\mathrm{CV}_\Delta^2/ds_b\big|_{1} = -72/625 = -0.1152$ for $f=0$, $+1$ for $f=1/2$ det, $+3/2$ for $f=1/2$ binom), and the $M$-independent LNA zero-crossings ($\rho^*_{\text{sec}} = 1.9843$, $\rho^*_{\text{loc}} = 2.2796$ for $f=0$; $\rho^*_{\text{sec}} = 0.3978$, $\rho^*_{\text{loc}} = 0.4565$ for $f=0.5$ det; strictly positive for all $\rho>0$ for $f=0.5$ binom).
   - Updated the LNA relative-error summary in `Result` item 2 so it matches every row of the expanded Block 1 table (`0.13–1.78%` at $M=120, \rho\le 1$ across $f\in[0, 0.5]$; `4.13–6.55%` at the smaller-threshold, high-degradation point $M=60, \rho=2$).
4. **Updated [verify.py](verify.py) Block 1 & Block 3 master-equation integrators and fixed bibliographic metadata:**
   - Replaced the mismatched ratio check with explicit matched-condition evaluations and assertions for $(M=60,\rho=2)$, $(M=120,\rho=1)$, $(M=120,\rho=0.25)$, closed-form $\rho=1$ LNA derivatives, LNA zero-crossings, and observable-matched slow-growth regimes; upgraded both `exact_me_moments` and `eval_exact_me_fz_FZ` from RK2 to RK4 (`n_sb=60` in Block 3, refining `Str6` direct ME $\Delta\mathrm{LL}_{\text{deg}}$ from `+20.46` to `+20.42`, $p=1.66\times 10^{-10}$).
   - Corrected bibliographic metadata in `## Sources` (Männik et al. 2024 article `9948`; Micali et al. 2018 four-author list), ensured all 12/12 sources (including Taheri-Araghi et al. 2015 and Tiruvadi-Krishnan et al. 2022) are cited in prose, replaced unverified `Eq. FD4/FD5` labels with the exact STAR Methods section of Si et al. (2019), and restricted `"exact"` to literal mathematical identities.

### Sections changed in `SOLUTION.md`
- `## Result` (items 1–3)
- `## Which open part`
- `## Derivation` (Sections 1–4)
- `## Verification` (intro runtime and Blocks 1–4)
- `## Sources` (entries #4 and #5)
- `## Comparison with known results`

---

## Summary of Previous Revision Round 1 Changes (Retained Intact)
All three Revision Round 1 fixes remain intact and verified in Blocks 2–5 of [verify.py](verify.py) and [SOLUTION.md](SOLUTION.md):
1. Full filtered, unfiltered (`RAW`), and gentle $3.5\sigma$-trimmed multi-start MLE/AIC/BIC tables across `Str1`–`Str7` with explicit statement that marginal $(S_b,S_d)$ ranking between `AND4` and `Com(4)` depends on outlier filtering, plus refutation of the overlapping-vs.-non-overlapping explanation of Nieto et al.'s Fig. 4d size boundary ($\langle S_b\rangle < 2.3\,\mu\text{m}$) via `Si19_Str4` ($k=1, p_H=0.95$).
2. Narrowing Theorem 4 strictly to the two-lognormal $c^{-1}$ surrogate, reporting the full $(\sigma_Z,\sigma_R)\in[0.10,0.40]^2$ log-slope sweep ($1.3796\text{--}3.1242$, $\sigma_{\text{crit}}=0.8840$) and genuine Hill-proteolysis countercheck ($n_H=1.5$), and dropping any claim that $n_H>2.38$ or `ftsZ` buffering is strictly required.
3. Correcting the $37\,^\circ\text{C}$ FtsZ turnover doubling-time span for the 9 conditions with $\Delta\mathrm{LL}_{\text{deg}}>2$ to **42.1–184.1 min** (**4.4-fold**, $4.37\times$), explicitly noting the exclusion of `Si19_Str1` ($29.4\text{ min}, \Delta\mathrm{LL}_{\text{deg}}=+0.7$).
