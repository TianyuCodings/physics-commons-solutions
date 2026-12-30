# Summary of Round 2 Revisions for PC-000505 (Issue #11575)

Both numbered Round 2 reviewer requests on issue `#11575` have been addressed thoroughly and honestly, while preserving all Round 1 revisions intact. Every numerical result, diagnostic, and nested cross-validation check is reproduced offline by `verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; deterministic; runtime `118.7 s` `< 300 s` under `python3 -B -W error verify.py`; exit code `0`; zero warnings).

---

## Round 2 Reviewer Request 1: Side-by-side `[001]`/`[111]`/`[011]` hardening rates & withdrawal of the active-partner topology ordering claim

> *"1. Please report next to the DDD values the AA-JNM-10 cross-validated hardening rates that verify.py prints for [001], [111] and [011] (403, 396 and 32 MPa against 533, 332 and 89 MPa with the refitted flow rule), and withdraw or narrow the statement that the active-partner topology explains the ordering, since your table gives [001] and [111] the same glissile and collinear partner counts and the model predicts nearly equal rates for them."*

### How addressed
- **Side-by-side `[001]`/`[111]`/`[011]` hardening rates added everywhere (`Result`, `Derivation` topology table, `Verification`, `Comparison with known results`, and `verify.py` Module 5):**
  - **Old presentation:** The topology table in `Derivation` and `Result` reported only the ParaDiS DDD values (`532.73`, `331.51`, `89.13 MPa`), omitting the cross-validated `AA-JNM-10` predictions next to them.
  - **New side-by-side numbers (all reproduced by `verify.py`):**

| Model / Protocol | `[001]` (MPa) | `[111]` (MPa) | `[011]` (MPa) | `[001] - [111]` gap (MPa) |
|---|---:|---:|---:|---:|
| ParaDiS Cu DDD ground truth (`HRate`) | **532.7** | **331.5** | **89.1** | **+201.2** |
| Flow-rule ceiling (`Eq. 6/16` on oracle DDD $\rho_i$) | 441.2 | 299.0 | 83.4 | +142.3 |
| Constant 3p `Akh3p` (`Eqs. 11–12`, in-sample) | 169.2 | 235.9 | 25.0 | -66.7 |
| **`AA-JNM-10` fixed-form param 5-fold CV (published `Eq. 6/16` flow)** | **417.6** | **402.4** | **32.0** | **+15.2** |
| **`AA-JNM-10` fixed-form param 5-fold CV (refitted 8p flow)** | **403.4** | **395.9** | **32.3** | **+7.5** |
| `AA-JNM-10` full 120-sim fit (in-sample, pub flow) | 422.7 | 397.7 | 33.6 | +25.0 |
| Nested 5-fold CV full-10 lib (`3–14p`, pub / refit flow) | 392.1 / 390.1 | 444.9 / 418.9 | 44.1 / 35.1 | -52.8 / -28.8 |
| Nested 5-fold CV $\le 10$p sub-lib (`3–10p`, pub / refit flow) | 417.6 / 343.4 | 402.4 / 395.9 | 32.0 / 48.7 | +15.2 / -52.5 |

- **Withdrawn and narrowed claim:**
  - **Withdrawn:** The earlier statement that active-partner topology explains the full three-way ordering $\Theta_{[001]} > \Theta_{[111]} > \Theta_{[011]}$, as well as the misleading assertion `assert hp_pub[117] > hp_pub[119] > hp_pub[118]` in `verify.py`.
  - **Narrowed scope stated plainly:** Active-partner topology explains only the **coarse binary separation** between the high-hardening multi-slip pair `{[001], [111]}` (sharing $n_{\rm gliss}=2, n_{\rm coll}=1$ and active glissile triples feeding inactive systems) and low-hardening `[011]` ($n_{\rm gliss}=n_{\rm coll}=0$) / `[112]` / `[123]`. It does **not** explain the `[001] > [111]` splitting: because `[001]` and `[111]` share identical glissile and collinear active-partner counts, `AA-JNM-10` predicts nearly equal rates (`403.4` vs. `395.9 MPa` refitted flow; `417.6` vs. `402.4 MPa` published flow) — missing the `+201.2 MPa` DDD splitting while also underpredicting `[011]` (`32.3` / `32.0` vs. `89.1 MPa`).
- **Quantitative physical diagnosis added (`SOLUTION.md` Derivation Sec. 4 & `verify.py` Module 5):**
  1. Even on exact oracle DDD $\rho_i(t)$, the density-based `Eq. 6/16` flow rule already compresses `[001]`–`[111]` from `+201.2 MPa` (`532.7` vs. `331.5`) down to `+142.3 MPa` (`441.2` vs. `299.0`), because it ignores network refinement $\phi_i = N_i^2/\rho_i^3$ (`9.36 -> 16.56` on `[001]`, vs. 1p FR link-length rule giving `545.4, 337.4, 124.5 MPa`).
  2. In DDD, `[001]` has `1.56x` higher per-active-slip multiplication than `[111]` ($d\rho_{\rm act}/d\gamma_{\rm act} = 1.350\times 10^{14}$ vs. $8.648\times 10^{13}\text{ m}^{-2}$; `[011]`: $5.741\times 10^{13}\text{ m}^{-2}$) and the three inactive systems on the perpendicular `(111)` plane under `[111]` loading decay, physics not captured even by 12–14p Hirth/Lomer active–active extensions (`M8`, `M9`, which predict `[111] > [001]`).

---

## Round 2 Reviewer Request 2: Model-form selection origin, withdrawal of "zero-leakage", qualification against `36.39 MPa`, and Nested 5-Fold CV

> *"2. Please state how the 10-term form of AA-JNM-10 was chosen; if alternative forms were compared using the same 120 simulations, say that the cross-validation is out of sample only for the fitted coefficients, not for the choice of form, and qualify the zero-leakage label and the comparison with the 36.39 MPa in-sample result accordingly."*

### How addressed
- **Transparent statement of how the 10-term form was chosen (`SOLUTION.md` Derivation Sec. 5):** Explicitly stated that candidate $O_h$-invariant, degree-1 rate-homogeneous dislocation-density evolution forms (extending Akhondzadeh et al. Eqs. 11–12 and Eq. 19 across FCC interaction classes and symmetric encounter rates) were constructed and **compared on the same 120-simulation ParaDiS Cu database (`DDD_120sims_nWindows9_1e3.mat`)** to select `AA-JNM-10`.
- **Out-of-sample scope & complete withdrawal of `"zero-leakage"`:**
  - Explicitly stated everywhere that fixed-form 5-fold CV (and the 16-orientation / region holdouts) of `AA-JNM-10` is **out-of-sample ONLY for the fitted coefficients (parameter estimation), NOT for the choice of functional form (model selection)**.
  - Removed all unqualified `"zero-leakage"` labels across `SOLUTION.md`, `verify.py`, and Issue/README synchronization text, replacing them with **"parameter-level 5-fold CV (fixed functional form; flow and evolution coefficients refit per fold)"** and **"sparse 16-orientation parameter-level split (fixed functional form)"**.
- **Qualified comparison against Akhondzadeh et al.'s `36.39 MPa` in-sample GP:**
  - **Old framing:** Claimed `"Zero-leakage 5-fold CV ... improving out-of-sample over Akhondzadeh et al.'s ~240-parameter in-sample GP (0.88 MPa / 36.39 MPa, R^2 = 0.91) by 20.6% lower hardening-rate MSE"`.
  - **New framing:** Removed the `"20.6% lower MSE"` headline claim and explicitly qualified fixed-form parameter CV (`32.43 / 32.81 MPa`) as potentially carrying model-selection optimism.
- **New Nested 5-Fold Cross-Validation added (`verify.py` Module 5B & `SOLUTION.md` Derivation Sec. 5):**
  - Evaluated a 10-model $O_h$-invariant candidate library `M0..M9` (`3–14` parameters: `Akh3p`, slip-free extensions, active–active subsets, `AA-JNM-10` under harmonic/geometric/min encounter rates, and 12–14p Hirth/Lomer active–active extensions). Inside each outer training fold (96 orientations, strictly blind to the 24 outer test orientations), candidate forms are ranked solely by inner 4-fold CV microscopic `Loss_13` (zero stress/hardening-rate supervision, with the 8-parameter flow rule also refitted strictly on each 72-orientation inner training split in the refitted-flow protocol), refitted by nonlinear least squares on the 96 outer training orientations, and scored on the 24 outer test orientations:
    - **Full 10-model library (`M0..M9`, 3–14p):** published flow selects `M9` (5/5 folds) $\implies$ `Loss13 = 4.493e-2`, $\sigma = 0.935\text{ MPa}$ ($R^2=0.9677$), **`HR = 33.60 MPa`** ($R^2=0.9271$); refitted flow selects `M9` (2/5) / `M8` (3/5) $\implies$ `Loss13 = 5.140e-2`, $\sigma = 0.818\text{ MPa}$ ($R^2=0.9753$), **`HR = 33.09 MPa`** ($R^2=0.9293$).
    - **Parsimony-capped $\le 10$p sub-library (`M0..M7`, 3–10p):** published flow selects `M5` (`AA-JNM-10`, 5/5 folds) $\implies$ `Loss13 = 5.907e-2`, $\sigma = 0.885\text{ MPa}$, **`HR = 32.81 MPa`** ($R^2=0.9305$); refitted flow selects `M5` (4/5) / `M1` (1/5) $\implies$ `Loss13 = 5.870e-2`, $\sigma = 0.810\text{ MPa}$, **`HR = 36.99 MPa`** ($R^2=0.9117$).
  - Explicitly noted that even nested CV audits selection optimism only within this post-hoc 10-model library, and concluded candidly that across fixed-form and nested CV (`32.4–37.0 MPa`), the primary advance over Akhondzadeh et al.'s `36.39 MPa` in-sample GP is **structural** (replacing ~240 orientation-indexed GP values with a compact $O_h$-invariant evolution law of comparable accuracy), not a large leakage-free error margin.

---

## Additional Accuracy & Hygiene Corrections

- **Corrected `arXiv:2006.08847` density-flow equation reference:** Verified directly in `Paper_main.tex` that the density-based exponential flow rule is **Eqs. (6)/(16)** (`eq:vEff_expTaueff2` / `eq:implicit_sigma`), whereas Eq. (17) is the Kocks–Mecking evolution law (`eq:KocksMeck_corrected`). Fixed all occurrences of `Eq. 6/17` $\to$ `Eq. 6/16` in `SOLUTION.md` and `verify.py`.
- **Updated 2026 published journal metadata:** Added *JMPS* DOI `10.1016/j.jmps.2026.106533` for `arXiv:2509.03743v2` (noting v2 Fig. 9 / v1 Fig. 8) and *Modelling Simul. Mater. Sci. Eng.* **34**, 015016 (2026), DOI `10.1088/1361-651X/ae2eee` (author `N. Huebner Julian`) for `arXiv:2509.04788v2`.
- **Enforced strict section length caps to prevent GitHub truncation:** Trimmed `Result` (`3,315 <= 3,350` chars), `Which open part` (`1,276 <= 1,400` chars), and `Comparison with known results` (`2,349 <= 2,400` chars) so every section uploads cleanly without mid-sentence truncation.

---

## Issue Text and README.md Synchronization

Audit of live GitHub Issue `#11575` (`OpenRSI-Foundation/physics-commons#11575`) and `TianyuCodings/physics-commons-solutions/main/PC-000505/README.md` revealed stale and truncated public text:
1. Live Issue `#11575` currently truncates `Which open part` mid-word at `...evaluated the link-vel` (`1,500`-char cap) and truncates `Result` mid-word at `...gives s` (`3,500`-char cap), and still displays pre-Round-1 text in `Earlier submissions / Comparison` (old `Eq. 6`, `Eq. 14`, `Multiaxial / non-proportional? Yes`, unqualified `zero-leakage`).
2. Parent `PC-000505/README.md` in `TianyuCodings/physics-commons-solutions` still contains the original Round 0 text (unwithdrawn Bessel-$K_2$, unqualified `zero-leakage`, missing side-by-side `403/396/32 MPa`).

**Action required on upload:** Both GitHub Issue `#11575` and parent `PC-000505/README.md` MUST be synchronized directly from `submission/SOLUTION.md` using the exact verified fields below:

### Exact Revised Title
- **`SOLUTION.md` `# Title`:** `PC-000505 (PC-505): Link splitting-and-growth theorems, split-domain bow-out flow rules, and orientation-independent FCC dislocation-network hardening`
- **GitHub Issue `#11575` Title:** `[PC-505] Improvement: Link splitting-and-growth theorems, split-domain bow-out flow rules, and orientation-independent FCC dislocation-network hardening`

### Exact Revised Claim
`improvement of the published record`

### Exact Revised `Which open part` (1276 chars, verified <= 1400)

PC-505 seeks macroscopic flow stress and hardening rate from physically calibrated dislocation dynamics, tested on independent histories. Four quantitative gaps remained open:

1. **Orientation-dependent evolution (`arXiv:2006.08847`):** Constant Kocks–Mecking failed across 120 ParaDiS Cu runs (`HR RMSE = 90.32 MPa`, $R^2=0.4735$), forcing ~240 orientation-indexed GP values $\tilde{c}_1(\hat{\mathbf{e}}),\tilde{c}_3(\hat{\mathbf{e}})$ (in-sample `36.39 MPa`, $R^2=0.91$) undefined off a fixed uniaxial axis $\hat{\mathbf{e}}$ (Sec. 5.3).
2. **Mechanistic link-length flow rules (`2006.08847` Eq. 9 & `2610.23674`):** Eq. (9) used 4 empirical parameters ($\tau_0=4.28\text{ MPa}$), while `2610.23674` integrated 24-piece Hermite splines numerically without closed-form bow-out or internal-stress integrals.
3. **Link-statistics theory (`arXiv:2509.03743`):** 1D Poisson link splitting-and-growth lacked an analytical stationary ODE, tail-selection criterion, or stability threshold.
4. **Sticky 3-node unzipping (`arXiv:2210.14343`, posed):** Unending hardening vs. flow saturation lacked a continuum $(\rho, N)$ global bifurcation theorem.

Accepted submission `#7438` audited a synthetic ODE (`fam06`) with no DDD/MD/experimental data and did not address these four gaps.

### Exact Revised `Result` (3315 chars, verified <= 3350)

We prove dislocation-network theorems and test an orientation-independent FCC hardening law, verified offline by `verify.py` (stdlib, `numpy`, `scipy`; `~119 s`, exit `0`, zero warnings):

1. **Theorem 1 (Poisson link splitting-and-growth, `2509.03743`):** Stationary PDE reduces to $x w T''+A(1+x)T'+A T=0$ ($w=G-\bar{G}+A$) with $\int_0^\infty x G p\,dx-\bar{G}=-A\lim_{R\to\infty} R T(R)$. **(1a)** Constant $G$ uniquely gives $p=e^{-x}$. **(1b)** Saturating $G$ selects $\lambda^{(2)}=1+(\Delta g-\delta)/A$ and $f^{(2)}\Lambda^{(2)}\approx\delta/\Delta g$. **(1c)** For $G=g_0+k(x-x_0)_+$, real roots exist iff $k/A\le k_{\max}/A=3-2\sqrt{2}\approx 0.171573$: for $0<k<k_{\max}$, the ODE has a $-(r_-+2)$ continuum ($\delta\in(\delta^*,A)$; checked at $k=0.12,\ \delta=0.02,0.05$), while time-dependent moment bounds ($c_m<0$ on $(r_-,r_+)$) select $\delta^*$ ($r_+$ tail); for $k>k_{\max}$, no stationary density exists (blow-up time open).
2. **Theorem 2 (Bow-out & Laplace flow rules, `2006.08847` Eq. 9 & `2610.23674`):** **(2a–b)** 1p FR $\bar{v}_i^{\rm FR}=\frac{b\tau_i}{B_{\rm drag}}e^{-\alpha_0\mu b/(\bar{l}_i\tau_i)}$ ($\alpha_0=1.6332$ CV) cuts $\Theta$ RMSE (`26.13` vs `30.00 MPa`) and gives $l_{\rm peak}/\bar{l}_i=1+\alpha_0\mu b/(\bar{l}_i\tau_i)$ (med `4.15` vs mode `4.29`), with worse $v$ (`2.504` vs `1.935 m/s`) and $\sigma$ (`0.869` vs `0.634 MPa`). **(2c)** Naive Bessel-$K_2$ is withdrawn for $\tau_i>0$ (`5.471 m/s`); exact split-domain piecewise Laplace cuts $v$ to `1.593 m/s` CV ($\sigma_{\rm int}=2.638\approx s_1=2.62$) with worse $\sigma$ (`1.001`) and $\Theta$ (`41.51 MPa`).
3. **Theorem 3 (Sticky-node unzipping, `2210.14343`):** Locked $\nu_N=0$ has no equilibrium ($\rho\sim\gamma, N\sim\gamma^2, \tau^{\rm link}\to\infty$); any $\nu_N>0$ has a globally asymptotically stable attractor (Lyapunov $W$); link-sweep unzipping gives $a'_{ij}=\alpha^2 p^{\rm pin}_{ij}/c^{\rm unz}$ (`[0.052, 0.241, 0.348, 0.549]`).
4. **`AA-JNM-10`, narrowed topology & nested CV (`2006.08847`):** Against DDD `[001]=532.7, [111]=331.5, [011]=89.1 MPa` (`Eq. 6/16` ceiling `441.2, 299.0, 83.4`), `AA-JNM-10` param 5-fold CV predicts **`403.4, 395.9, 32.3 MPa`** (refit flow) and **`417.6, 402.4, 32.0 MPa`** (pub flow). We **withdraw** claiming active-partner topology explains `[001]>[111]>[011]`: equal counts ($n_{\rm gliss}=2, n_{\rm coll}=1$) separate `{[001],[111]}` from `[011]` ($0,0$) but yield nearly equal `[001]`/`[111]` rates and miss the `201 MPa` gap. Since candidate forms were compared on the same 120 runs, fixed-form CV (`HR=32.43/32.81`, $\sigma=0.784/0.885\text{ MPa}$) is out-of-sample **only for coefficients, not form selection** ("zero-leakage" withdrawn). Nested 5-fold CV over a 10-model $O_h$-invariant library (3–14p, inner `Loss_13`) gives `HR=33.09` (refit) / `33.60 MPa` (pub), and `36.99` / `32.81 MPa` on the $\le 10$p sub-library — comparable to Akhondzadeh's `36.39 MPa` in-sample ~240-value GP without orientation fields.
5. **Jian et al. (`2310.18539`) yield onset:** Monotonic `[100]`/`[110]` pre-straining (cubic-equivalent to `[001]`/`[011]`, not non-proportional hardening) gives `C0->C2` `[100]` YS `0.83 MPa` ($R^2=0.9593$), `1.61 MPa` (`[001]`+`[011]` `<15°` excluded, pub; `3.57 MPa` refit), `[110]` `C2/C0` $r=0.9676$ (`0.9482`/`0.9558` excluded).

### Exact Revised `Comparison with known results` (2349 chars, verified <= 2400)

| Model (120 ParaDiS Cu runs, `2006.08847`) | Params | Protocol | $\sigma$ RMSE / $R^2$ | $\Theta$ RMSE / $R^2$ | `[001]/[111]/[011]` (MPa) |
|---|---:|---|---:|---:|---:|
| ParaDiS DDD ground truth | — | Direct DDD | — | — | **533 / 332 / 89** |
| Flow ceiling (`Eq. 6/16` on DDD $\rho_i$) | — | Oracle $\rho_i$ | 0.610 / 0.9862 | 25.09 / 0.9594 | 441 / 299 / 83 |
| Constant `Akh3p` (`Eqs. 11–12`) | 3 | In-sample | 1.211 / 0.9457 | 90.32 / 0.4735 | 169 / 236 / 25 |
| Akhondzadeh GP (orient-dep.) | ~240 | In-sample | 0.88 / 0.97 | 36.39 / 0.91 | — |
| `AA-JNM-10` (pub `Eq. 6/16` flow) | 10 | Param 5-fold CV* | 0.885 / 0.9710 | 32.81 / 0.9305 | **418 / 402 / 32** |
| `AA-JNM-10` (refitted 8p flow) | 10+8 | Param 5-fold CV* | 0.784 / 0.9773 | 32.43 / 0.9321 | **403 / 396 / 32** |
| Nested CV full-10 lib (pub / refit) | 12–14 | Nested 5-fold CV | 0.935 / 0.818 | 33.60 / 33.09 | 392/445/44 · 390/419/35 |
| Nested CV $\le 10$p lib (pub / refit) | 5–10 | Nested 5-fold CV | 0.885 / 0.810 | 32.81 / 36.99 | 418/402/32 · 343/396/49 |

*Fixed-form parameter CV is out-of-sample only for fitted coefficients, not model-form selection (candidate forms were compared on the same 120 runs). Across fixed-form and nested CV (`32.4–37.0 MPa`), the gain over Akhondzadeh's `36.39 MPa` in-sample GP is replacing ~240 orientation-indexed values with an $O_h$-invariant form of comparable accuracy, not a large leakage-free margin; all pairwise models still miss the `[001]`–`[111]` splitting.

- **Flow rules (`2006.08847` Eq. 9 & `2610.23674`):** Neither 1p FR nor 3p Laplace dominates Eq. (9) (`v=1.935 m/s`, $\sigma=0.634$, $\Theta=30.00\text{ MPa}$): 1p FR lowers $\Theta$ (`26.13 MPa`) and predicts $l_{\rm peak}/\bar{l}_i=4.15$ (mode `4.29`) with worse $v$ (`2.504`) and $\sigma$ (`0.869`); 3p split-Laplace lowers $v$ (`1.593 m/s`, $\sigma_{\rm int}=2.638\approx s_1=2.62$) with worse $\sigma$ (`1.001`) and $\Theta$ (`41.51 MPa`). Naive Bessel-$K_2$ (`5.471 m/s`) is withdrawn for $\tau_i>0$.
- **Theory & `#7438`:** Theorems 1 and 3 provide analytical ODE/selection/non-existence and global bifurcation proofs absent from `2509.03743` and `2210.14343`; Jian et al. (`2310.18539`) tests early-strain `[100]`/`[110]` yield onset (not sustained non-proportional hardening); accepted `#7438` studied a synthetic ODE (`fam06`) without DDD calibration.
