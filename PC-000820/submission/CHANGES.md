# Revision Round 2 Changes for PC-000820 (Issue #11612)

This revision addresses every Round 2 reviewer request on GitHub Issue `#11612`, updates [`SOLUTION.md`](SOLUTION.md), [`verify.py`](verify.py), and [`README.md`](README.md), and preserves full offline deterministic reproducibility (`python3 -W error verify.py` exits `0` in **131.9 s**, stdlib + `numpy` + `scipy` only, zero network access).

---

## Request 1: Correct the account of Han et al. (`arXiv:2506.11206`) and address their multiplicative-noise runs

**Reviewer's point:**
> "1. Please correct the account of Han et al. (arXiv:2506.11206) and address their multiplicative-noise runs: their tabulated self-sustained sweep has no B, but Section 4 reports extra Self-sustained 3 runs with B = 1.0 and b_T = 0.05 (results not shown) that could not reproduce high skewness, so please say this and explain why SS_opt2 and SS_opt3 reach skewness 0.74 to 0.79 (for example seasonality, or noise amplitudes and F1 outside the ranges in their Table 3)."

**How addressed:**
1. **Verified the accepted `v2` manuscript directly (`arXiv:2506.11206v2`, TeX source `ENSO.tex`, accepted *Journal of Climate* 2026):**
   - Previous rounds had consulted `v1` (served by `ar5iv`), which lacked the Section 4 `B = 1.0, b_T = 0.05` paragraph and used an earlier Table 2/3 case numbering (`Self-sustained 1–4`).
   - Updated every section of `SOLUTION.md`, `README.md`, and `verify.py` to remove all inaccurate statements claiming Han et al. omitted $B$ altogether or never tested multiplicative noise in self-sustained runs, and aligned Table 2/3 case labels with `arXiv:2506.11206v2` (`Table 2: Self-sustained 1` = noisy $BJ = +0.05\text{ mo}^{-1}$, `Self-sustained 2` = normalized WT25; `Table 3: Self-sustained 3` = parameter sweep with $(R-\varepsilon)/2 > 0$).
   - Explicitly stated that while Han et al.'s tabulated Table 3 sweep omits $B$, $b_T$, $b_h$, and $R_a$, Section 4 of `arXiv:2506.11206v2` explicitly reports additional `Self-sustained 3` runs adding $B = 1.0$ and $b_T = 0.05$ (results not shown; still with $R_a = b_h = 0$) that could not reproduce high skewness (e.g., $0.9$).
2. **Quantitatively reproduced Han et al.'s Section 4 `Self-sustained 3` + ($B = 1.0, b_T = 0.05$) runs (`verify.py` Section 2G-1):**
   - Sampled $n = 2000$ random parameter combinations across all $97{,}200$ grid points of Han et al.'s Table 3 ($R, \varepsilon \in \{0.00, 0.02, \dots, 0.30\}$ with $R > \varepsilon$, $F_1, F_2 \in \{0.15, 0.20, 0.25\}$, $c_T \in \{0.02, \dots, 0.20\}$, $\sigma_T, \sigma_h \in \{0.15, 0.20, 0.25\}$; $1492$ oscillatory combos).
   - *Baseline Table 3 ($B = 0, b_T = 0$):* oscillatory mean/median $\mathrm{skew} = -0.004/-0.002$, $\mathrm{kurt} = 1.78/1.76$, $P(\mathrm{kurt} \ge 2.8) = 0.000$.
   - *Section 4 extra ($B = 1.0, b_T = 0.05$):* oscillatory mean/median $\mathrm{skew}$ rises only to **$+0.368/+0.348$** (90th pct $+0.591$) and $\mathrm{kurt}$ only to **$2.28/2.21$** ($P(\mathrm{kurt} \ge 2.8) = 0.115$); among realistic-period, $\mathrm{std} \in [0.7, 0.9]\text{ K}$ runs ($n = 307$), $\mathrm{skew} = +0.367$ (med $+0.357$, **$P(\mathrm{skew} \ge 0.90) = 0.000$**).
   - *Why their sweep stayed low:* (a) Table 3's uniform $(R, \varepsilon)$ grid with $R > \varepsilon$ is heavily skewed toward strongly supercritical systems (mean $BJ = +0.0577\text{ mo}^{-1} = +0.69\text{ yr}^{-1}$, only $22.8\%$ have $BJ \le 0.02\text{ mo}^{-1}$; for $BJ > 0.05\text{ mo}^{-1}$, mean skew is $+0.307$, kurt $2.02$); (b) omitting $R_a$ and $b_h$ while capping $\sigma_T, \sigma_h \le 0.25$ holds even the $BJ = 0.01\text{ mo}^{-1}$ slice average to $\mathrm{skew} = +0.477$, $\mathrm{kurt} = 2.75$. At the single most favorable weakly supercritical corner on Han et al.'s Table 3 grid ($R = 0.08, \varepsilon = 0.06, F_1 = F_2 = 0.15, c_T = 0.06, \sigma_T = 0.25, \sigma_h = 0.15, B = 1.0, b_T = 0.05, R_a = b_h = 0$), exact 2D FP PDE already reaches $\mathrm{std} = 0.78\text{ K}$, $\mathrm{skew} = +0.735$, $\mathrm{kurt} = 3.405$ (still below $0.90$ and lacking seasonal phase locking and rapid autocorrelation decay).
3. **Explicit parameter-range comparison & common-random-number leave-one-out ablation explaining `SS_opt2` ($\mathrm{skew} = +0.74$) and `SS_opt3` ($\mathrm{skew} = +0.79$) (`verify.py` Sections 2G-2 & 2G-3):**
   - Explicitly compared every parameter of `SS_opt2` and `SS_opt3` against Han et al.'s Table 3 and Table 6 (`SOLUTION.md` Section `Verification 2G`): flagged $R_a = 0.17$ (omitted in Table 3, inside Table 6), $b_h = 0.07$ (omitted in Table 3, above Table 6 max $0.05$), $\sigma_T = 0.30\text{--}0.32$ and $\sigma_h = 0.28$ (above Table 3 max $0.25$; $\sigma_T$ above Table 6 max $0.28$), and $F_1 = 0.14$ (just $0.01$ below Table 3 min $0.15$, equal to Table 6 optimal).
   - Quantified each factor's exact contribution on shared Wiener paths ($200 \times 50\text{ yr}$):
     - **$B$ ($0.90/0.95$):** largest driver ($\Delta\mathrm{skew} = -0.29 / -0.33$, $\Delta\mathrm{kurt} = -0.96 / -1.11$ when set to $0$).
     - **$b_h$ ($0.07$):** *second* largest driver ($\Delta\mathrm{skew} = -0.20 / -0.21$, $\Delta\mathrm{kurt} = -0.37 / -0.43$ when set to $0$; clamping to Table 6 max $0.05$ reduces `SS_opt2`/`SS_opt3` by $-0.06/-0.07$ in skew and $-0.14/-0.19$ in kurt). Proved analytically (Eqs. 7, 16) and verified via 2D FP PDE (`Section 2G-3`) the **cubic mean-rectification skewness sign reversal**: whereas $b_h > 0$ induces *negative* $T$-skewness in Han et al.'s near-linear damped RO ($c_T = 0.001, b_h = 0.015 \implies \mathrm{skew} = -0.221$), in cubic-saturated ROs ($c_T = 0.075\text{--}0.095$) the negative mean shift $\mu_T \approx -0.35$ / $-0.34$ generates an induced positive anomaly-frame quadratic term $-3c_T\mu_T \tilde{T}^2$ ($+0.0789$ / $+0.0967\text{ mo}^{-1}$), lifting $\tilde{b}_T = b_T - 3c_T\mu_T$ to $+0.1089$ / $+0.1317\text{ mo}^{-1}$.
     - **$b_T$ ($0.030/0.035$):** $\Delta\mathrm{skew} = -0.10 / -0.09$, $\Delta\mathrm{kurt} = -0.25 / -0.27$.
     - **$(\sigma_T, \sigma_h)$ above Table 3's $0.25$:** clamping to $(0.25, 0.25)$ gives $\Delta\mathrm{skew} = -0.06 / -0.08$, $\Delta\mathrm{kurt} = -0.20 / -0.32$.
     - **Seasonality $R_a = 0.17$:** $\Delta\mathrm{skew} = -0.05 / -0.04$, $\Delta\mathrm{kurt} = -0.25 / -0.23$ (and collapses $s_{\max}/s_{\min}$ to $1.01$).
     - **$F_1 = 0.14$ vs. $0.15$:** negligible ($\Delta\mathrm{skew} = -0.01 / -0.01$, $\Delta\mathrm{kurt} = -0.04 / -0.04$).
     - Clamping ALL parameters simultaneously to Table 3 + Section 4 extra ($R_a = b_h = 0, F_1 = 0.15, \sigma_T = \sigma_h = 0.25, B = 1.0, b_T = 0.05$) drops `SS_opt2`/`SS_opt3` from $(+0.74, 3.41)$ / $(+0.79, 3.50)$ to $(+0.63, 2.95)$ / $(+0.57, 2.78)$.
4. **Constructed and verified Table 3 + Table 6 grid counterexample `SS_T3_strict` (`verify.py` Section 2F):**
   - With every self-sustained parameter an exact grid point of Han et al.'s Table 3 ($R_0 = 0.08, \varepsilon = 0.06, F_1 = F_2 = 0.15, c_T = 0.06, \sigma_T = \sigma_h = 0.25$) and every added seasonal/asymmetry parameter an exact grid point of Table 6 ($R_a = 0.16, B = 1.0, b_T = 0.05, b_h = 0.05$), `SS_T3_strict` has exact Floquet exponent $\gamma_F = +0.1200\text{ yr}^{-1}$, noise-free limit-cycle $\mathrm{std} = 0.444$, and still achieves $\mathrm{std} = 0.83\text{ K}$, $\mathrm{skew} = +0.74$, $\mathrm{kurt} = 3.44$ (50-yr median deseasonalized $3.20$), $s_{\max}/s_{\min} = 1.76$, AC RMSE $= 0.064$ (matching Han's damped optimum $0.066$), durations $7.2/11.6\text{ mo}$, and transitions $65\%/57\%/45\%/27\%$.
   - Also harmonized variance-deseasonalized kurtosis reporting in Sections 2F & 2G-2 to consistent 50-yr realization medians (resolving the prior pooled-vs-median discrepancy where `Han26 Opt Damped` showed `4.19 (4.89)` instead of `4.19 (3.44)`).

---

## Request 2: Withdraw or restrict the multi-century near-Hopf identifiability barrier

**Reviewer's point:**
> "2. Please withdraw or restrict the multi-century near-Hopf identifiability barrier stated for noisy cubic ROs with |gamma| from 0.095 to 0.24 per year of either sign, because your own Section 4 table gives only 35.2 years (42.7 with the full cubic basis) for the Han-like WeakDamp case at -0.24 per year, shorter than the 46.5-year record, so the 336 to 1227 year figures hold only for the particular parameter sets you computed."

**How addressed:**
1. **Completely withdrew** any universal claim of a "multi-century near-Hopf identifiability barrier" over $|\gamma| \in [0.095, 0.24]\text{ yr}^{-1}$ across `## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`, and `README.md`.
2. **Restricted the `336–1227 yr` (`430–1572 yr` FullCubic) figures explicitly** to the specific high-noise, strongly cubic-saturated parameter sets computed (`WT25_SS`, `SS_T3_strict`, `SS_opt2`, `SS_opt3`, and their sign-flipped damped twins), hardened the 2D Fokker–Planck PDE domains to asymmetric warm-tail boxes with enforced boundary mass $\mathrm{bdry} < 10^{-5}$ for the heavy-tailed small-$c_T$ damped models (refining `Han26 Opt Damped` from $13.6/17.1$ to converged $12.9/15.4\text{ yr}$, `Han-like WeakDamp` at $-0.24\text{ yr}^{-1}$ from $35.2/42.7$ to converged $34.5/41.9\text{ yr}$, and `Bridge-1` from $43.6/74.6$ to converged $32.6/61.6\text{ yr}$), and contrasted them directly in `## Result`, `## Which open part`, `## Derivation`, and `## Verification` with:
   - `Han-like WeakDamp` at $\gamma = -0.240\text{ yr}^{-1}$ ($c_T = 0.001, B = 0.4, \sigma_T = \sigma_h = 0.125, \mathrm{std} = 0.808$): **$T_{\min}^{\mathrm{NRO}} = 34.5\text{ yr}$, $T_{\min}^{\mathrm{FullCubic}} = 41.9\text{ yr}$ — both shorter than the 46.5-year NOAA record** (and $79.3 / 99.2\text{ yr}$ at $\gamma = -0.120\text{ yr}^{-1}$);
   - `LowNoise SS` at $\gamma = +0.240\text{ yr}^{-1}$ ($c_T = 0.04, B = 0, \sigma_T = \sigma_h = 0.08, \mathrm{std} = 0.826$): **$T_{\min}^{\mathrm{NRO}} = 20.2\text{ yr}$** ($56.3\text{ yr}$ FullCubic; unrealistic $\mathrm{kurt} = 1.81$), and $65.1 / 171.1\text{ yr}$ at $+0.120\text{ yr}^{-1}$.
3. **Proved mathematically what controls $T_{\min}$ (Theorem 3, Eqs. 23–24, verified to $< 10^{-11}$ in `verify.py` Section 4):**
   - Established the exact FDT–Cramér–Rao identity for additive-noise nonlinear Itô ROs:
     $$\sigma_{\mathrm{CR, lin}}^2 = \frac{1}{4}\operatorname{tr}(\Sigma_0^{-1}\bar{Q}) \equiv |\gamma_{\mathrm{eff}}^{\mathrm{LRO}}|, \qquad T_{\min}^{\mathrm{NRO}} = (z_\alpha + z_\beta)^2\,\frac{|\gamma_{\mathrm{eff}}^{\mathrm{LRO}}|}{\gamma^2}\,\bigl[f_T\,\mathrm{VIF}_{\mathrm{NRO}}^{(c)} + (1 - f_T)\bigr],$$
     (with $B > 0$ adding $1.01\text{--}1.23\times$ warm-tail downweighting).
   - Switched the reported diagnostic $\mathrm{VIF}_{\mathrm{NRO}}^{(c)}$ baseline from uncentered `[T, h]` to centered `[1, T, h]` so the exact identity holds cleanly (zero change to any $\sigma_{\mathrm{CR}}$, $T_{\min}^{\mathrm{NRO}}$, or $T_{\min}^{\mathrm{FullCubic}}$ value!).
   - Added a **3-step causal bridge at fixed $\gamma = -0.240\text{ yr}^{-1}$** (`verify.py` Section 4C): `Han-like WeakDamp` ($34.5\text{ yr}$, $|\gamma_{\mathrm{eff}}^{\mathrm{LRO}}| = 0.217$) $\to$ raise $(\sigma_T, \sigma_h) \to (0.32, 0.28)$ alone ($32.6\text{ yr}$, $\mathrm{std} = 2.359$, $|\gamma_{\mathrm{eff}}^{\mathrm{LRO}}| = 0.123$) $\to$ restore $\mathrm{std} = 0.781$ via $c_T = 0.095$ (**$311.4\text{ yr}$**, $|\gamma_{\mathrm{eff}}^{\mathrm{LRO}}| = 1.075$, a $9.6\times$ jump) $\to$ raise $B \to 0.95$ (**$388.5\text{ yr}$**, matching `SS_opt3 swap` $394.9\text{ yr}$ and `SS_opt3` $336.4\text{ yr}$).
   - Old vs. new framing:
     - *Old:* Claimed a universal "symmetric multi-century near-Hopf identifiability barrier ($336\text{--}1227\text{ yr}$ for noisy cubic ROs at $|\gamma| \in [0.095, 0.24]\text{ yr}^{-1}$, regardless of sign)".
     - *New:* No universal multi-century barrier over $|\gamma| \in [0.095, 0.24]\text{ yr}^{-1}$; $T_{\min}$ scales as $\mathrm{VIF}_{\mathrm{NRO}}^{(c)} \cdot |\gamma_{\mathrm{eff}}^{\mathrm{LRO}}|/\gamma^2$, yielding $20.2\text{--}41.9\text{ yr}$ ($< 46.5\text{ yr}$) for near-linear damped or low-noise supercritical ROs at $|\gamma| = 0.24\text{ yr}^{-1}$, and $336.4\text{--}1226.6\text{ yr}$ NRO ($429.6\text{--}1571.5\text{ yr}$ FullCubic; plus $810.1\text{--}921.1\text{ yr}$ for `SS_T3_strict`) specifically for the high-noise, strongly cubic-saturated parameter sets where $|\gamma_{\mathrm{eff}}^{\mathrm{LRO}}| \gg |\gamma|$.

---

## Ready-to-Apply GitHub Issue & README Updates

The live GitHub Issue `#11612` still had stale, truncated Round 0 text in its Title, `Which open part`, and `Earlier submissions` fields. Replace `PC-000820/README.md` with `README.md`, and apply the exact drop-in replacements below (all sized under GitHub form caps and 100% consistent with revised `SOLUTION.md` and `README.md`):

### Issue Title

```text
[PC-820] Solution: ENSO recharge oscillator: bias-corrected estimators, kurtosis/skewness counterexamples, parameter-dependent Cramér–Rao bounds, and finite-record non-discrimination
```

### `### Which open part does this address?`

```markdown
PC-820 asks whether observed ENSO is linearly damped or self-sustained: *"to discriminate the two regimes from the finite record and the predictions of coupled models."* Two 2025–2026 studies clashed: Weeks & Tziperman (`arXiv:2504.05513`) showed numerically that monthly RO regression underestimates growth rates on self-sustained runs (without an analytical bias theory, debiased estimator, or Cramér–Rao bounds); Han, Fedorov & Vialard (`arXiv:2506.11206v2`) argued Niño kurtosis and skewness rule out self-sustained ROs using their non-seasonal, additive-noise `Self-sustained 3` sweep (Table 3) plus extra Section 4 runs adding $B=1.0, b_T=0.05$ ($R_a=b_h=0$, results not shown) that could not reach skewness $\approx 0.9$.

Within the RO paradigm, we: (i) prove universal negativity of LRO/LIM fits and decompose six biases; (ii) prove the $3\pi/4$ additive-noise kurtosis ceiling, reproduce Han's Section 4 $B=1.0, b_T=0.05$ sweep, decompose why `SS_opt2`/`SS_opt3` reach skewness $+0.74\text{--}+0.79$ (incl. cubic-rectified $b_h$), and build `SS_T3_strict` on Han's closed Table 3+6 grids; (iii) construct `SeasTrapz-IV` and prove the FDT–Cramér–Rao law (no universal barrier: $34.5/41.9\text{ yr} < 46.5\text{ yr}$ for `WeakDamp` at $-0.24\text{ yr}^{-1}$ vs. $336\text{--}1227\text{ yr}$ only for our high-noise cubic sets); and (iv) show via model-based Monte Carlo tests that the 46.5-yr NOAA record does not reliably discriminate the regimes. Observed ENSO's regime remains open.
```

### `### Earlier submissions this builds on`

```markdown
None. (GitHub search of `OpenRSI-Foundation/physics-commons` for `[PC-820]` and `PC-000820` on 2026-12-30 confirms `#11612` is the sole submission for this problem; this revision updates `#11612` in response to Round 1 and Round 2 reviews.)
```

### `### Result`

```markdown
Within the stochastic, nonlinear, seasonally modulated Recharge Oscillator (RO) framework for ENSO, we clarify the methodological clash between Weeks & Tziperman (2025, `arXiv:2504.05513`) and Han, Fedorov & Vialard (2026, `arXiv:2506.11206v2`), prove exact analytical identities for linear regression bias, additive-noise kurtosis, and continuous-time Fisher/Cramér–Rao record lengths, construct a debiased estimator, and evaluate the 46.5-yr 1980–2026 NOAA record:

1. **Universal Negativity of Linear Fits & Six-Source Bias Theory (Theorem 1):** Every non-constant stationary bivariate process obeys $\hat{\gamma}_{\mathrm{LRO}} = -\frac{1}{4\Delta t}\mathbb{E}[\|\Sigma_0^{-1/2}(X_{n+1}-X_n)\|^2] < 0$, $\hat{\gamma}_{\mathrm{LIM}} \le 0$, and continuous-time $\gamma_{\mathrm{eff}}^{\mathrm{LRO}} = -\frac{1}{4}\operatorname{tr}(\Sigma_0^{-1}\bar{Q}) < 0$. We decompose all six monthly NRO OLS biases, including nonlinear mean-state rectification ($\Delta\gamma_{\mathrm{rect}} = \frac{1}{2}(2b_T\mu_T - 3c_T\mu_T^2)$ up to $-0.35\text{ yr}^{-1}$; $\tilde{b}_T = b_T - 3c_T\mu_T$).
2. **Exact $3\pi/4$ Kurtosis Ceiling, Han et al. Sec. 4 Reproduction & Counterexamples (Theorem 2):** Symmetric additive-noise cubic ROs obey $\operatorname{Kurt}_{\mathrm{avg}}(\Lambda) \le 3\pi/4 \approx 2.3562$ for $\gamma \ge 0$ (tightened by finite $c_T/\omega$). Reproducing Han et al.'s Sec. 4 `Self-sustained 3` runs ($B=1.0, b_T=0.05, R_a=b_h=0$) confirms low mean/median skew ($+0.368/+0.348$) and kurt ($2.28/2.21$) across Table 3's strongly supercritical grid. Leave-one-out ablation decomposes why `SS_opt2`/`SS_opt3` reach skew $+0.74/+0.79$ ($B$: $-0.29/-0.33$; cubic-rectified $b_h$: $-0.20/-0.21$; $b_T$: $-0.10/-0.09$; $\sigma$: $-0.06/-0.08$; $R_a$: $-0.05/-0.04$; $F_1$: $-0.01$). Crucially, `SS_T3_strict`—on exact grid points of Han's closed Table 3+6 grids ($\gamma_F = +0.1200\text{ yr}^{-1}$)—matches Niño3 $\mathrm{std}=0.83\text{ K}$, $\mathrm{skew}=+0.74$, $\mathrm{kurt}=3.44$ (deseas. $3.20$), $s_{\max}/s_{\min}=1.76$, and AC RMSE $= 0.064$ (vs. Han damped $0.066$).
3. **Debiased `SeasTrapz-IV` Estimator:** Trapezoidal quadrature + lag-$\ge 2$ IVs + noise-free fixed-point Jacobian removes all six biases across $\gamma \in [-0.80, +0.80]\text{ yr}^{-1}$.
4. **Exact FDT–Cramér–Rao Law (No Universal Barrier) & 1980–2026 NOAA Evaluation (Theorem 3):** Additive-noise nonlinear ROs obey $T_{\min}^{\mathrm{NRO}} = (z_\alpha+z_\beta)^2(|\gamma_{\mathrm{eff}}^{\mathrm{LRO}}|/\gamma^2)[f_T\mathrm{VIF}_{\mathrm{NRO}}^{(c)} + (1-f_T)]$ ($B>0$ adds $1.01\text{--}1.23\times$). There is **no** sign asymmetry and **no** universal multi-century barrier over $|\gamma|\in[0.095,0.24]\text{ yr}^{-1}$: `WeakDamp` ($-0.24\text{ yr}^{-1}$) needs $34.5\text{ yr}$ ($41.9\text{ yr}$ FullCubic $< 46.5\text{ yr}$) and `LowNoise SS` ($+0.24\text{ yr}^{-1}$) needs $20.2\text{ yr}$, whereas $336\text{--}1227\text{ yr}$ NRO ($430\text{--}1572\text{ yr}$ FullCubic) holds specifically for our high-noise cubic sets (`WT25_SS`, `SS_T3_strict`, `SS_opt2`, `SS_opt3`, damped twins) with $|\gamma_{\mathrm{eff}}^{\mathrm{LRO}}| \gg |\gamma|$. Model-based 46.5-yr MC tests across all four ERSSTv5 + PMEL WWV pairs show the NOAA record does not reliably separate damped from realistic seasonal, multiplicative-noise self-sustained ROs (FullCubic $p \ge 0.068$ for `Han26`, `SS_opt2`, `SS_opt3` on all 4 pairs). Details in `SOLUTION.md`.
```
