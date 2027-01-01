# Revision Summary for PC-3247 (Issue #12796)

This revision addresses all three reviewer requests on Issue `#12796` and fixes two citation-title errors and numerical-audit items identified during independent recomputation.

---

## Request 1 — Add Simulation & Four-Point Inversion Code, Parameters, Seeds, Raw Data, and Regeneration Instructions

**Reviewer request:** Add the code that produced the finite-dimensional Brownian dynamics results and the four-point matrix inversion (`pillar_c_equilibrated_bd.py` and `pillar_d_s4_inversion_c3.py`), with run parameters, seeds, and either raw data or regeneration instructions, since `verify.py` previously re-read an embedded base64 payload.

### Actions Taken
1. **Committed complete standalone production scripts** (no embedded base64 payload anywhere):
   - `pillar_a_dmft_highstat.py` — High-statistics FDT-preserving reflecting hard-sphere DMFT ($\hat{\varphi} \in \{1.0, 2.0, 3.0, 4.0, 4.5, 5.5\}$, $\Delta\hat{t}=0.01$, $T=5.0$, $96{,}000$ traj, seeds `8101..8106`) and fine-$\Delta\hat{t}=0.0025$ nonlinear SQS DMFT ($\hat{\epsilon}=100$, $\hat{\varphi} \in \{3.5, 4.5\}$, $160{,}000$ traj, `nsub=6`, seeds `8201..8202`).
   - `pillar_c_equilibrated_bd.py` — Full 84-run equilibrated finite-$d$ BD suite across all 22 groups ($N=512$):
     - **Exp C1** (40 runs, $d=3$, $t_{\mathrm{eq}}=0.50$): WCA-24 (`dt=4e-6`, seeds `1001..1044`) and exact Brownian HS (`dt=1e-5`, seeds `1101..1144`) across $\phi_{\mathrm{eff}}\in\{0.14, 0.22, 0.30, 0.38, 0.4754\}$.
     - **Exp C2a** (12 runs, $d=5, 6$, WCA-18, `dt=5e-6`): $t_{\mathrm{eq}}=0.05$ vs $2.00$, seeds `2001..2033`.
     - **Exp C2b** (32 runs, $d=3\text{--}6$, $t_{\mathrm{eq}}=0.80, 1.00, 1.50, 2.00$): dimension-scaled WCA-$6d$ ($n=18,24,30,36$, `dt=5e-6..2.5e-6`, seeds `3001..3034`) and exact Brownian HS (`dt=1e-5`, seeds `3101..3134`).
   - `pillar_d_s4_inversion_c3.py` — Full 3D collective $(S^{(4)})^{-1}$ inversion in the unclipped 1D radial-shell (separable pair-force) subspace ($q_c = 10 \to 64$ WCA-6; $q_c = 10 \to 96$ WCA-18; $\Delta q = 0.5, 1.0$), 2D $(q_{\min}, q_{\max})$ binning + $c^{(3)}$ isolation, and exact $q_c = \infty$ high-resolution ($\Delta r = 0.001$) real-space Rogers–Young Parseval benchmarks (including exact $\mathbf{q}\ne\mathbf{0},\mathbf{k}$ zero-wavevector separation) for high-$T$-melted 3D WCA-6 ($N=256, \rho=0.95$, `dt=2e-5`, `eq_steps=25000`, 40 seeds `7100..7139`, 7,200 samples) and 3D WCA-18 ($N=256, \phi_{\mathrm{eff}}=0.4754$, `dt=5e-6`, `eq_steps=100000`, 20 seeds `7200..7219`, 2,880 samples).
2. **Generated fresh raw JSON datasets directly from the committed scripts** and verified them by SHA-256 in `verify.py`:
   - `data/pillar_a_dmft.json` (`9718fae52399f2f54266fd7942f388dddc9521128875893e280445ecd93afd7c`)
   - `data/pillar_c_bd.json` (`69804057e12f2fb421eb6d92f3da8ac1a1663061a1999a53f30ca613cde484cb`)
   - `data/pillar_d_s4.json` (`74d52f0eb9b570a5a71dcc7d3502996c80308a85e01f4ac9d7c2fe24d7a275a7`)
3. **Added live pure-NumPy/SciPy execution inside `verify.py`:** `verify.py` now runs live pure-NumPy DMFT, live pure-NumPy 3D WCA-24 BD (`pillar_c_equilibrated_bd.quick_verify_pure_numpy()`), and live pure-NumPy 3D $(S^{(4)})^{-1}$ inversion (`pillar_d_s4_inversion_c3.quick_verify_pure_numpy()`) in addition to auditing all three freshly generated raw datasets—requiring ONLY Python 3 stdlib + `numpy` + `scipy` (verified passing in `~106.5 s` even with `numba` disabled). Exact CLI regeneration commands are documented in `SOLUTION.md` (`## Verification`).

### Old vs. New Summary Numbers from Fresh Regeneration (Pillars A & C)
- **Pillar A FDT HS DMFT ($\hat{\varphi}=4.5, \hat{k}=1$):** GLE residual tightened $\sim 60\times$ from $1.70\times 10^{-4}$ to $2.69\times 10^{-6}$; $[0.01, 5.0]$ $\Omega^\dagger/\mathrm{ex}: 0.2677 \to 0.2717$, $\mathrm{mct}/\mathrm{ex}: 0.4868 \to 0.4862$, $\mathrm{mct}/\mathrm{off}: 7.275 \to 7.158$ (peak $10.13@0.63 \to 9.88@0.73$); fine SQS $\hat{\varphi}=4.5$: $M_{eb}/M_{bb}(1): 0.49788 \to 0.49112$, $M_{ee}/M_{bb}(1): 0.24825 \to 0.24451$, $\widehat{K}_{\mathrm{off}}/\widehat{K}_{\Omega^\dagger}(1): 0.25132 \to 0.26642$.
- **Pillar C Exp C1 (3D $g=2$ sign flip, $\phi = 0.14 \to 0.4754$):**
  - WCA-24 $g_{\max}$: $1.50 \to 4.34$ (old) vs. $1.400 \to 4.250$ (new); $\int K_{\mathrm{off}}/\int K_{\Omega^\dagger}(\hat{t}\le 0.06)$: $0.50, 0.70, 1.09, 1.72, 3.36$ (old) vs. $0.46, 0.69, 1.18, 1.82, 3.48$ (new); ens. $\int K_{\mathrm{mct}}/\int K_{\mathrm{off}}(\hat{t}\le 0.06)$: $1.35, 1.11, 0.96, 0.79, 0.64$ (old) vs. $1.38, 1.14, 0.89, 0.76, 0.63$ (new).
  - Exact HS $g(\sigma^+)$: $1.51 \to 5.30$ (old) vs. $1.468 \to 5.235$ (new); ens. $\int K_{\mathrm{mct}}/\int K_{\mathrm{off}}(\hat{t}\le 0.06)$: $1.30 \to 0.57$ (old) vs. $1.34, 1.20, 0.95, 0.86, 0.70$ (new, still flipping cleanly across unity right between $g=1.793$ and $g=2.470$).
- **Pillar C Exp C2b ($d = 3 \to 6$ equilibrium evolution):**
  - WCA-$6d$ $g_{\max}$: $4.138 \to 3.616$ (old) vs. $4.116 \to 3.597$ (new); $K_{\mathrm{off}}(0)/K_{\Omega^\dagger}(0)$: $2.15 \to 1.24$ (old, using noisy histogram differentiation) vs. $2.98 \to 2.18$ (new, using noise-free $d$-dim Rogers–Young OZ matched to simulated $g(\sigma^+)$); ens. $\int K_{\mathrm{mct}}/\int K_{\mathrm{ex}}(\hat{t}\le 1.44)$: $1.55 \to 1.10$ (old) vs. $1.55 \to 1.12$ (new); $R_\parallel$: $3.28 \to 1.32$ (old) vs. $3.31 \to 1.34$ (new).
  - Exact HS $g(\sigma^+)$: $5.193 \to 4.162$ (old) vs. $5.145 \to 4.135$ (new); ens. $\int K_{\mathrm{mct}}/\int K_{\mathrm{off}}(\hat{t}\le 1.44)$: $0.73 \to 1.69$ (old) vs. $0.80 \to 1.87$ (new); ens. $\int K_{\mathrm{mct}}/\int K_{\mathrm{ex}}(\hat{t}\le 1.44)$: $1.73 \to 1.42$ (old) vs. $1.65 \to 0.96$ (new); $R_\parallel$: $2.98 \to 1.25$ (old) vs. $3.23 \to 1.29$ (new).

---

## Request 2 — Show $q_c$-Convergence of Four-Point $(S^{(4)})^{-1}$ Inversion or Withdraw Quantitative Conclusions

**Reviewer request:** Show that the four-point inversion results converge with $q_c$, or withdraw the quantitative conclusions drawn from them (at $q_c = 18$, $K_{\mathrm{exact-proj}}(0) = 159.57$ vs. full $309.15$, and the static-diagonalization factor moved $0.84 \to 1.31 \to 1.43$ from $q_c = 10 \to 14 \to 18$).

### Actions Taken & Explicit Withdrawals / Narrowed Claims
1. **Explicitly withdrew all unconverged $q_c = 18$ coarse 2D-binned quantitative claims** from the earlier submission:
   - Withdrew the coarse 2D $q_c = 18$ static-diagonalization boost factors (`+43%` at $t=0$, `+87%` at $t=0.010$, `+79%` at $t=0.025$).
   - Withdrew ALL finite blowup ratios for `K_exStat_diagDyn` (`3.55x–15.96x` in WCA-6 and `4.92x` in WCA-18).
2. **Ran a complete $q_c = 10 \to 64/96$ ($\Delta q = 0.5$ and $1.0$) + exact $q_c = \infty$ real-space Parseval convergence study** in both the unclipped 1D radial-shell (collective separable pair-force subspace $\mathcal{H}_{2,\mathbf{k}}^{\mathrm{1D}} \subsetneq \mathcal{H}_{2,\mathbf{k}}^{\mathrm{full}}$) and 2D $(q_{\min}, q_{\max})$ bases on fully melted 3D WCA-6 (7,200 samples) and 3D WCA-18 (2,880 samples):
   - **Diagnosed why previous 2D $q_c = 18$ failed:** Coarse 2D bin widths ($\Delta q = 1.75\text{--}4.0$) smeared both the $2\pi/\sigma \approx 6.28$ radial pair oscillations and the intra-bin geometric factor $\hat{\mathbf{k}}\cdot\mathbf{q} = (k^2+q^2-p^2)/(2k)$ (refining 2D bins `18.0_std` $\to$ `18.0_fine` jumped $K_{\mathrm{exact-proj}}(0)$ by $+21.6\%$, $153.64 \to 186.78$), and $q_c = 18$ truncated the steep repulsive core far too early (consistent with Pihlajamaa et al. `2307.03443` App. B.3's $k_c = 83$).
   - **Obtained converged 3D WCA-6 results in the unclipped 1D radial-shell basis ($\Delta q = 0.5$, $q_c = 10 \to 64$):**
     - $K_{\mathrm{exact-proj}}(0)$ increases monotonically from $216.27\,(71.0\%)$ at $q_c=10$ to **$286.33\,(94.0\%$, 2-fold CV $285.82)$** at $q_c=64$, and Richardson $\Delta q^2 \to 0$ extrapolation gives **$297.14 = 97.5\%$** of exact $K_{\Omega^\dagger}(0) = 304.67$ (with $K_{\mathrm{exact-proj}}(t)$ matching $K_{\Omega^\dagger}(t)$ across all five time lags: e.g., $t=0.001$: $120.54$ vs $121.96$; $t=0.010$: $21.30$ vs $18.87$; $t=0.025$: $9.16$ vs $7.89$).
     - $K_{\mathrm{diag,conv}}$ converges to **$0.27\%$** between $q_c=52$ and $64$ ($852.86 \to 855.17$ RY; $766.40 \to 767.91$ $c_{\mathrm{sim}}$ at $t=0$; $62.86 \to 62.28$ RY at $t=0.010$), matching exact $q_c=\infty$ ($\Delta r = 0.001$) real-space Parseval RY to **$0.75\%$ at $t=0$** ($855.17$ vs $861.63$) and **$2.8\%$ at $t=0.010$** ($62.28$ vs $60.60$), and yielding a **converged static-diagonalization amplification of $2.68\text{--}2.99\times$ ($t=0$) and $2.88\text{--}2.93\times$ ($t=0.010$)** (exact $q_c=\infty$ RY: $861.63/304.67 = 2.828\times$ at $t=0$, $60.60/18.87 = 3.211\times$ at $t=0.010$, $27.73/7.89 = 3.512\times$ at $t=0.025$).
     - Exact $q_c = \infty$ separation of the zero-wavevector $\mathbf{q}=\mathbf{0},\mathbf{k}$ term ($k\rho\hat{c}_{\mathrm{RY}}(k)\rho_{\mathbf{k}}$) gives Pihlajamaa et al. (`2307.03443`)'s $\mathbf{q}\ne\mathbf{0},\mathbf{k}$ unorthogonalized observable ($K_{\mathrm{unorth}}^{\mathbf{q}\ne\mathbf{0},\mathbf{k}}(0) = 903.79 \equiv K_{\mathrm{orth}}(861.63) + K_{\mathrm{sing}}(42.16)$, error $1.1\times 10^{-13}$; at $t=0.010$: $147.26 = 60.60_{\mathrm{orth}} + 37.64_{\mathrm{sing}} + 49.02_{\mathrm{cross}}$; at $t=0.025$: $112.30 = 27.73_{\mathrm{orth}} + 34.08_{\mathrm{sing}} + 50.50_{\mathrm{cross}}$), accounting for the bulk of the slow shoulder in `2307.03443` Fig. 2 while confirming—consistent with `2408.11579`—that static diagonalization alone still amplifies $K_{\Omega^\dagger}$ by $2.83\text{--}3.51\times$ even after singlet orthogonalization.
   - **Pushed steeper 3D WCA-18 ($n=18$) to $q_c = 96$ and proved what does NOT converge:**
     - **`K_exStat_diagDyn` diverges under basis refinement:** Halving $\Delta q: 1.0 \to 0.5$ at the highest cutoff doubles `K_exStat_diagDyn` by **$2.05\times$ ($t=0$) and $2.30\times$ ($t=0.010$)** in WCA-6 at $q_c=64$ ($354.9 \to 727.5$ and $95.7 \to 220.4$) and **$1.98\times$ / $2.43\times$** in WCA-18 at $q_c=96$ ($910.2 \to 1803.8$ and $72.6 \to 176.4$). We derived the exact mathematical reason (Section 5 of `SOLUTION.md`): the excluded-core nullspace of $S^{(4)}$ on $r < r_{\min}$ cancels identically in the exact dynamic correlator $C(t)$ but carries strictly positive weight in the factorized diagonal correlator $C^{\mathrm{diag,fact}}(t)$, rendering any continuum limit of `K_exStat_diagDyn` ill-posed for singular repulsive cores.
     - **Steeper 3D WCA-18 ($n=18$) pushed to $q_c = 96$ ($M = 191$):** Reaches $K_{\mathrm{exact-proj}}(0) = 740.79\,(90.4\%$ of $819.48$, CV $732.19$, Richardson $\Delta q^2 \to 0 = \mathbf{772.85 = 94.3\%}$), while $K_{\mathrm{dc,RY}}(0)$ reaches $2266.56$ ($91.9\%$ of exact $q_c=\infty$ $2465.22$, drift $80\to 96$ down to $8.77\%$ vs. $19.9\%$ on $52\to 64$; ratio $3.060\times$ matching exact $3.008\times$), directly confirming $q_c^{\mathrm{conv}} \propto n$.
     - **$c^{(3)}$ isolation:** Explicitly narrowed to a low-$q$ 2D-bin diagnostic ($\mathrm{corr}(w_{c^{(3)}}, w_{\mathrm{conv}}) = 0.992\text{--}0.996$, $K_{\mathrm{diag}+c^{(3)}}/K_{\mathrm{diag,conv}} = 1.13\text{--}1.23$ across `10.0_std`–`32.0_fine` in WCA-6).

---

## Request 3 — Correct the Statement on the Gaussian-MCT Crossover vs. $g(\sigma^+) = 2$ and Derive or Withdraw the Link to the Arrest Threshold

**Reviewer request:** Correct the statement that the Gaussian-MCT crossover occurs "exactly at $d = 18$ where $g(\sigma^+)$ crosses $2$" (since HNC along $\phi_d^{\mathrm{MZ}}$ already has $g = 2.217$ at $d=15$ and $1.834$ at $d=18$), and either derive a mathematical link between the short-time ratio and the arrest threshold or withdraw that explanation.

### Actions Taken & Explicit Withdrawals / Corrections
1. **Explicitly withdrew the false statement and unsupported causal link:**
   - Withdrew the claim that $\phi_{\mathrm{mct}}^{(G)}/\phi_d^{\mathrm{MZ}} = 1$ occurs "exactly at $d = 18$ where $g(\sigma^+)$ crosses $2$".
   - Withdrew the claim that Theorem 2's short-time $g(\sigma^+) = 2$ threshold explains the finite-cage Gaussian-MCT arrest crossover.
   - Withdrew the claim that this directly explains Schmid & Schilling (`arXiv:1003.4559`) Fig. 6's $d \approx 17$ cusp (which used leading-order Mayer $c(r) = -\Theta(\sigma - r)$ where $g \equiv 1$ already).
2. **Computed exact integer ($d = 3\text{--}24$ HNC, $d = 3\text{--}20$ PY) and continuous-$d$ crossings** (with alias-free `SplitHankel` cutoff $K_{\max} = \max(130, 6d+40)$ and strict-interiority verification on $A_{\mathrm{MZ}}, A_{\mathrm{KW}}, A_{\mathrm{GMCT}}$, eliminating low-$d$ HNC $A_{\mathrm{KW}}$ lower-bound clipping):

| Crossing Condition | HNC Exact $d$ | $g_{\mathrm{HNC}}(\sigma^+)@\phi_d^{\mathrm{MZ}}$ | PY Exact $d$ | $g_{\mathrm{PY}}(\sigma^+)@\phi_d^{\mathrm{MZ}}$ |
|:---|---:|---:|---:|---:|
| $\phi_{\mathrm{KW}} / \phi_d^{\mathrm{MZ}} = 1$ (drop $1/q_A$) | **$5.7757$** | $6.640$ | $< 3$ ($1.0094$ at $d=3$) | $> 5.43$ |
| $g(\sigma^+)@\phi_d^{\mathrm{MZ}} = 2$ (Theorem 2 short-time flip) | **$16.5281$** | $2.0000$ ($\phi_{\mathrm{GMCT}}/\phi_d^{\mathrm{MZ}} = 0.9716$) | **$14.5588$** | $2.0000$ |
| $g(\sigma^+)@\phi_{\mathrm{mct}}^{(G)} = 2$ | **$16.2779$** | — | — | — |
| $\phi_{\mathrm{mct}}^{(G)} / \phi_d^{\mathrm{MZ}} = 1$ (Gaussian-MCT arrest crossover) | **$17.7296$** | **$1.8619 \ne 2$** ($\Delta d = +1.20$) | **$19.2092$** | **$1.6068 \ne 2$** ($\Delta d = +4.65$) |

3. **Derived the exact finite-cage three-factor arrest identity (`SOLUTION.md` Section 4, verified in `verify.py`):**
   $$\frac{\max_A I_{\mathrm{GMCT}}(A)}{\max_A I_{\mathrm{MZ}}(A)} \equiv \langle q_{A_{\mathrm{MZ}}}(r)\rangle_{p_{\mathrm{MZ}}} \times \left\langle \frac{1}{S(k)}\right\rangle_{p_{\mathrm{KW}}} \times \frac{\max_A I_{\mathrm{GMCT}}(A)}{I_{\mathrm{GMCT}}(A_{\mathrm{MZ}})}.$$
   - Proved that dropping $1/q_A$ gives $R_{\mathrm{flat}} = \int G^2/\int(G^2/\Phi) = 0.312329$ ($g_0^* = 3.2018 \ne 2$) even for a flat step wall, and $\langle q_A\rangle < 1$ already by $d = 5.78$ in HNC.
   - Proved that replacing $h(k)^2$ by $c(k)^2 S(k) = h(k)^2/S(k)$ introduces a large **low-$k$ incompressibility** factor $\langle 1/S(k)\rangle_{p_{\mathrm{KW}}} > 1$ ($k < k_1$ contributes $+0.964$ vs. $-0.167$ from $k \ge k_1$ at $d=3$ HNC; still $1.3361$ at $d = 17.73$ HNC and $1.3953$ at $d = 18$ PY), explaining why PY crosses $4.65$ dimensions *later* than $g_{\mathrm{PY}} = 2$ despite a smaller contact peak.
   - At $d = 17.730$ (HNC crossover): $\langle q_A\rangle = 0.6738$, $\langle 1/S\rangle = 1.3361$, and cage-width optimization $\max_A I_{\mathrm{GMCT}}/I_{\mathrm{GMCT}}(A_{\mathrm{MZ}}) = 1.1108$, multiplying to exact $1.0000$.

---

## Additional Internal Audit Fixes (Including Round-2 Independent Referee Audit)

1. **Citation & mathematical hygiene fixes** (verified directly from downloaded arXiv LaTeX sources in `work/PC-003247/papers/`):
   - `arXiv:2608.06797`: corrected title from *"Exact short-time contact dynamics of reversible Brownian hard spheres"* to exact **"*Particle Contacts Generate Fractional Density Relaxation*"** (H. Cang, Aug 2026).
   - `arXiv:2408.11579`: corrected title from *"Testing the foundations of mode-coupling theory in supercooled liquids"* to exact **"*Dissecting mode-coupling theory for supercooled liquids*"** (I. Pihlajamaa and L. M. C. Janssen, Phys. Rev. Research **6**, 043319, 2024).
   - Explicitly cited Janssen (`arXiv:1806.01369`), Ikeda & Miyazaki (`arXiv:1003.5472`), and Schmid & Schilling (`arXiv:1003.4559`) in the body of `SOLUTION.md` so every entry in `## Sources` is cited in-text; fixed the missing $i\beta$ factor in Section 1 Step 2 and clarified `dt=5e-6..2.5e-6` for `C2b` WCA-$6d$.
2. **Round-2 numerical & conceptual fixes uncovered during adversarial audit:**
   - **Fixed off-by-one $c'(r)$ table indexing + upgraded RY resolution ($\Delta r = 0.004 \to 0.001$) in `pillar_d_s4_inversion_c3.py`:** `solve_ry_wca3d` used 1-indexed `r = arange(1, Nfft+1)*dr` while `eff_forces_3d_tab` used 0-indexed `idx = r/dr`, shifting real-space $c'(r)$ inward by $\Delta r$ and causing a $5.5\%/16.5\%$ discrepancy against reciprocal-space $K_{\mathrm{dc,RY}}$ in WCA-6 (and $-19\%$ in WCA-18). Prepending $0$ at $r=0$ and refining to $\Delta r = 0.001$ brought $q_c=64$ reciprocal-space $K_{\mathrm{dc,RY}}$ into **$0.75\%$ ($t=0$) / $2.8\%$ ($t=0.010$)** agreement with exact $q_c=\infty$ real-space Parseval.
   - **Eliminated 1D radial-shell boundary hemisphere clipping & clarified collective 1D vs. 2D pair subspaces:** Removing `p_q <= qc_max` clipping in `pillar_d_s4_inversion_c3.py` eliminated a spurious singlet spike in boundary shells $q \in (q_{c,\max}-k, q_{c,\max}]$ and aligned `K_exStat_diagDyn`/`K_mct` pair masks identically with the 1D shells; `SOLUTION.md` Section 5 now explicitly contrasts self vs. collective doublet geometry ($\mathcal{H}_{2,\mathbf{k}}^{\mathrm{1D}} \subsetneq \mathcal{H}_{2,\mathbf{k}}^{\mathrm{full}}$).
   - **Exact $\mathbf{q}\ne\mathbf{0},\mathbf{k}$ zero-wavevector separation for Pihlajamaa (`2307.03443`) comparison:** Separated $k\rho\hat{c}(k)\rho_{\mathbf{k}}$ from real-space Parseval $A_{\mathbf{k}}^{\mathrm{eff}}$ to obtain the true $\mathbf{q}\ne\mathbf{0},\mathbf{k}$ unorthogonalized kernel ($147.26$ at $t=0.010$ vs. previous inflated $313.14$), sharpening the comparison with `2307.03443` Fig. 2 and `2408.11579`.
   - **Eliminated low-$d$ HNC $A_{\mathrm{KW}}$ lower-bound clipping in `SplitHankel` (`verify.py`):** Raised `K_max = max(130, 6d+40)` with matched `r`/`k` resolution and lowered `A_min`, adding strict-interiority assertions on $A_{\mathrm{MZ}}, A_{\mathrm{KW}}, A_{\mathrm{GMCT}}$ at every $(d, \text{closure})$ (shifting HNC $\phi_{\mathrm{KW}}=\phi_d^{\mathrm{MZ}}$ from clipped $5.6851$ to exact unclipped $5.7757$, while leaving all Scale-2 crossings invariant to 5 digits).
   - **High-$T$ melting & Bragg-order verification:** Kept $T_{\mathrm{melt}} = 4.0$ (WCA-6) and explicit $S_{\mathrm{Bragg}}(4,4,4) < 3.0$ checks in `pillar_d_s4_inversion_c3.py` and `verify.py`.
