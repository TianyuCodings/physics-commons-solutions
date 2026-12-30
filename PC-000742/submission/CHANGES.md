# Revision Round 2 Summary (`CHANGES.md`) — PC-000742 (Issue #11580)

This revision (Round 2) addresses both numbered reviewer requests on GitHub issue `#11580`, synchronizes `README.md` byte-for-byte with the revised `SOLUTION.md`, provides clean drop-in replacement text for every public GitHub issue field (`Title`, `Which open part does this address?`, `Earlier submissions this builds on`, `Claim`, `Result`, and `Sources used`), extends the variable-$N(z)$ tropopause 3D Boussinesq PDE simulations to full mesoscale equilibration ($11.5\text{--}19.1$ inertial periods across two grids and two random seeds), reports all mesoscale spectral slopes, and narrows the tropopause claim accordingly. All 6 verification suites in `verify.py` (including a live $48^2\times 36$ tropopause simulation to $t=60.0$ [$9.5$ inertial periods] and independent offline audits of all 13 archived `exp1_*` and `exp2b_*` JSON files) pass cleanly on a single CPU core under `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -W error verify.py` in `241.50 s` (`< 300 s` limit, exit code `0`, zero warnings).

---

## Round-2 Reviewer Request 1: Synchronize Issue `#11580` Public Fields (`Which open part`, `Earlier submissions this builds on`, `Title`, `Result`, `Sources used`, `README.md`)

**Reviewer request (verbatim):**
> 1. Please update the issue's 'Which open part' and 'Earlier submissions this builds on' fields to match the revised SOLUTION.md, which completes the first earlier request: they still say that Proposition 1 proves a negative linear S3(r) < 0, quote superseded figures such as 60–106% and 1.91–2.07, and offer δu_R as a divergence-free estimator of the flux, whereas SOLUTION.md now limits Proposition 1 to the mixed rotational–wave function and says δu_R isolates only the rotational advective part.

**Audit of stale public text removed from GitHub issue `#11580` and `README.md`:**

| Stale Field / Claim on Live Issue `#11580` (Old — Removed) | Revised Synchronized Text (New) |
|---|---|
| **Issue Title:** `[PC-742] Solution: Exact fixed-altitude Karman-Howarth-Monin identity and Boussinesq simulations for the atmospheric mesoscale -5/3 spectrum` | `[PC-742] Partial result: Fixed-altitude 3D KHM decomposition, weak-Doppler validity audit, and 3D Boussinesq simulations of atmospheric mesoscale dynamics` |
| **Proposition 1 scope (`Which open part` & `Earlier submissions`):** Claimed Proposition 1 proves analytically a negative linear total $S_3(r)<0$ | Explicitly restricted to the **mixed rotational–wave structure function** $\langle\delta U_{G,L}(|\delta\mathbf{u}_W|^2+(\delta b_W)^2/N^2)\rangle = -2\varepsilon_W r$ under horizontal isotropy and an assumed constant downscale catalytic flux $\varepsilon_W > 0$; negative total $S_3(r)$ rests on our 3D Boussinesq simulations |
| **$\delta u_{R,L}$ role (`Which open part`):** Offered $\delta u_{R,L}$ as "a divergence-free estimator of the flux" | Explicitly limited: replacing $\delta u_L$ by $\delta u_{R,L}$ isolates **only the rotational horizontal advective part** $\Pi_{S_3,R}$ (with $\mathcal{T}_{\mathrm{div}}\equiv 0$), omitting divergent horizontal advection and vertical-shear transfer |
| **Deusebio et al. (2014) attribution (`Earlier submissions`):** Described them only as observing a $\sim 2\times$ overestimate numerically | Explicitly credits Deusebio, Augier & Lindborg (2014, JFM 755, 294–313, Eqs. 1.7–1.8) for already attributing the $\sim 2\times$ overestimate of $\Pi_K$ to the vertical-derivative term, framing Theorem 1 as a fixed-$z$ **two-term decomposition** ($\mathcal{T}_{\mathrm{div}} + \mathcal{T}_{\mathrm{vert}}$) of their explanation |
| **Superseded numerical figures (`Earlier submissions`):** $S_3^{GWW}/S_3^{\mathrm{tot}} = 60\text{--}106\%$; $\Pi_{S_3}/\Pi_K = 1.91\text{--}2.07$ (Regime B), $1.43\text{--}1.81$ (UT tropopause), $1.04$ (Regime C) | Updated to audited `exp1_*` and equilibrated `exp2b_*` figures: $S_3^{GWW}/S_3^{\mathrm{tot}} = 61\text{--}112\%$ (`exp1_*`); $\Pi_{S_3}/\Pi_K = 1.83\text{--}2.00$ in Regime B on $[5,9]$ ($1.71$ on $[8,16]$), $0.94\text{--}1.21$ in Regime C, and $1.15\text{--}1.45$ in equilibrated UT tropopause runs ($1.81$ only in the start-up transient) |
| **Truncated issue fields & local paths:** `Which open part`, `Earlier submissions`, and `Result` were truncated mid-sentence; `Earlier submissions` and `Sources used` contained `/workspace/work/...` container paths; `Sources used` still listed withdrawn `arXiv:2408.05734` and omitted Deusebio et al. (2014) | Complete untruncated drop-in replacements provided below; all `/workspace/` paths removed from `SOLUTION.md`, `README.md`, and public issue text; withdrawn `arXiv:2408.05734` removed and Deusebio et al. (2014, HAL `hal-01392587`) added |
| **`README.md`:** Missing/out-of-sync with `SOLUTION.md` | `README.md` in the submission directory is now byte-for-byte identical to the revised `SOLUTION.md` (`# PC-742: ...` H1 heading + exact 7 sections) |

---

## Round-2 Reviewer Request 2: Revisit Variable-$N(z)$ Tropopause Runs (Equilibration Audit, Spectral Slopes, and Narrowed Claim)

**Reviewer request (verbatim):**
> 2. Please revisit the tropopause runs behind the claim of reproducing the upper-troposphere to lower-stratosphere transition: they start from rest, average only t = 7.2–9.9 in units of 1/f (the whole run is about 1.6 inertial periods), and their k = 5–10 spectral slopes (about −3.1 to −5.7 in the 64×64×48 run) are not reported. Rerunning your 48×48×36 case with only the spin-up lengthened to t = 25.2 keeps the contrast in E_D/E_R but raises upper-tropospheric k = 5–10 kinetic energy about 2.4 times, changes the E_R slope from −3.8 to −2.8 (upper troposphere) and from −5.7 to −3.0 (lower stratosphere), and lowers tropopause-layer E_D/E_R from 8.3 to 3.0. Please either show that the reported quantities have levelled off and state the slopes, or present these as start-up transient results and narrow the claim.

**Changes made & exact old-vs-new numbers:**

1. **Exact reproduction of the reviewer's $t = 25.2$ diagnostic and confirmation that Round-1 $t\in(7.2, 9.9]$ was a start-up transient:**
   - In both live Suite 5 (`verify.py`) and archived `exp2b_48x48x36.json` ($48^2\times 36$, `seed=77`), comparing $(7.2, 9.9]$ vs. $(25.2, 27.9]$ reproduces every figure reported by the reviewer:
     - UT $\mathrm{KE}_{[5,10]}$ increases from $0.00264$ to $0.00643$ (**$2.44\times$**).
     - UT $s_R[5,10]$ changes from **$-3.81 \to -2.82$**; LS $s_R[5,10]$ changes from **$-5.68 \to -2.96$**.
     - TP $R_{\mathrm{meso}} = E_D/E_R$ drops from **$8.288 \to 3.029$**; LS $R_{\mathrm{meso}}$ drops from **$14.020 \to 9.545$**.
   - On `exp2b_64x64x48.json` ($64^2\times 48$, `seed=77`), the Round-1 transient $(7.2, 9.9]$ likewise had steep slopes ($-3.14$ to $-5.72$ across $E_R, E_D, E_P, E_K$) and underdeveloped UT $\mathrm{KE}_{[5,10]} = 0.00123$, which increases $7.8\times$ to $0.00954$ in the equilibrated window $(40, 72]$.

2. **Extended integrations to statistical equilibration across two resolutions and two seeds (`verify.py` Suite 5 & `run_highres.py` / Suite 6B):**
   - Optimized `Boussinesq3D` IFRK4 step (cached integrating factors, stacked `rfftn`/`irfftn` with preallocated work buffers; $1.63\times$ speedup with bit-for-bit `0.00` agreement on `exp1_*_48x48x32.json`), allowing **live Suite 5** in `verify.py` to integrate $48^2\times 36$ to $T_{\mathrm{end}} = 60.0$ ($9.5$ inertial periods) within the `< 300 s` single-core budget (`174.0 s` for Suite 5; `241.50 s` total for all 6 suites).
   - Generated and archived three long-time production JSONs via `run_highres.py --trop-only` (independently audited in Suite 6B, with bit-for-bit `rel_diff < 1e-12` match confirmed between live Suite 5 [$t\le 60$] and archived `exp2b_48x48x36.json`):
     - `exp2b_48x48x36.json` ($48^2\times 36$, `seed=77`, $T_{\mathrm{end}}=120.0$ = **$19.1$ inertial periods**)
     - `exp2b_48x48x36_seed177.json` ($48^2\times 36$, `seed=177`, $T_{\mathrm{end}}=120.0$ = **$19.1$ inertial periods**)
     - `exp2b_64x64x48.json` ($64^2\times 48$, `seed=77`, $T_{\mathrm{end}}=72.0$ = **$11.5$ inertial periods**)

3. **Direct Old (Round-1 Transient) vs. New (Equilibrated) Tropopause Comparison:**

| Quantity (Mesoscale $k\in[5,10]$) | Old $48^2\times 36$ Transient $(7.2, 9.9]$ | New $48^2\times 36$ `seed=77` Eq. $(60, 120]$ (consec. $(60,90] \to (90,120]$) | New $48^2\times 36$ `seed=177` Eq. $(60, 120]$ | Old $64^2\times 48$ Transient $(7.2, 9.9]$ | New $64^2\times 48$ `seed=77` Eq. $(40, 72]$ (consec. $(40,56] \to (56,72]$) |
|---|---|---|---|---|---|
| **UT $\mathrm{KE}_{\mathrm{tot}}$ / $\mathrm{KE}_{[5,10]}$** | $0.07216$ / $0.00264$ | $0.12962$ / $0.00961$ ($0.13031\to 0.12892$) | $0.11516$ / $0.01014$ | $0.04262$ / $0.00123$ | $0.11392$ / $0.00954$ ($0.11329\to 0.11454$) |
| **UT $R = E_D/E_R$** | $0.564$ | $0.444$ ($0.445\to 0.444$) | $0.396$ | $0.691$ | $0.426$ ($0.444\to 0.411$) |
| **UT slopes $s_{[5,10]}(R,D,P,K)$** | $(-3.81,-2.90,-2.82,-3.48)$ *(unreported)* | $(-2.51,-1.73,-1.98,-2.27)$ | $(-2.82,-1.79,-2.15,-2.54)$ | $(-4.38,-3.16,-3.14,-3.91)$ *(unreported)* | $(-2.54,-1.57,-1.85,-2.26)$; $[6,14]$: $(-2.43,-1.51,-1.78,-2.12)$ |
| **UT $\Pi_K(5)$ / $\Pi_R(5)$ / $\mathrm{VFC}$** | $+1.60\times 10^{-3}$ / $-8.86\times 10^{-6}$ / $-1.09\times 10^{-3}$ | $+6.30\times 10^{-3}$ / $-1.01\times 10^{-3}$ / $-2.62\times 10^{-3}$ | $+5.45\times 10^{-3}$ / $-9.52\times 10^{-4}$ / $-2.15\times 10^{-3}$ | $+6.14\times 10^{-4}$ / $+2.28\times 10^{-4}$ / $-4.66\times 10^{-4}$ | $+5.97\times 10^{-3}$ / $-6.75\times 10^{-4}$ / $-2.31\times 10^{-3}$ |
| **UT $\mathrm{Ro}$ / $\Pi_{S_3}/\Pi_K$ ($\frac{\Delta\Pi_{\mathrm{div}}}{\Pi_K}, \frac{\Delta\Pi_{\mathrm{vert}}}{\Pi_K}$)** | $0.97$ / $1.81$ $(-0.83, +0.02)$ | $1.30$ / $1.31$ $(-0.59, +0.28)$ | $1.22$ / $1.45$ $(-0.64, +0.19)$ | $0.74$ / $1.81$ $(-0.64, -0.17)$ | $1.22$ / $1.15$ $(-0.48, +0.32)$ |
| **TP $R = E_D/E_R$** | $8.288$ | $1.943$ ($2.013\to 1.876$) | $1.774$ | $6.469$ | $2.409$ ($2.411\to 2.409$) |
| **TP slopes $s_{[5,10]}(R,D,P,K)$** | $(-4.28,-3.58,-3.46,-3.66)$ *(unreported)* | $(-2.29,-2.01,-1.94,-2.10)$ | $(-2.26,-2.00,-1.95,-2.10)$ | $(-4.54,-4.01,-3.85,-4.09)$ *(unreported)* | $(-1.77,-1.83,-1.67,-1.81)$; $[6,14]$: $(-2.14,-1.88,-1.75,-1.95)$ |
| **LS $\mathrm{KE}_{[5,10]}$** | $0.00024$ | $0.00055$ ($0.00055\to 0.00056$) | $0.00043$ ($0.00044\to 0.00042$) | $0.00022$ | $0.00063$ ($0.00063\to 0.00063$) |
| **LS $R = E_D/E_R$ (ratio to UT)** | $14.020$ ($24.8\times$) | $6.856$ ($15.4\times$) ($7.106\to 6.621$) | $6.704$ ($16.9\times$) | $12.158$ ($17.6\times$) | $7.880$ ($18.5\times$) ($8.144\to 7.652$) |
| **LS $E_P/E_K$ vs. lin $(R-1)/(R+1)$** | $0.889$ vs. $0.867$ | $0.827$ vs. $0.745$ | $0.821$ vs. $0.740$ | $0.861$ vs. $0.848$ | $0.820$ vs. $0.775$ |
| **LS slopes $s_{[5,10]}(R,D,P,K)$** | $(-5.68,-4.83,-4.72,-4.89)$ *(unreported)* | $(-2.45,-2.46,-2.38,-2.46)$ | $(-2.46,-2.51,-2.43,-2.50)$ | $(-5.72,-4.76,-4.64,-4.84)$ *(unreported)* | $(-2.37,-2.15,-2.01,-2.18)$; $[6,14]$: $(-2.35,-2.07,-1.94,-2.10)$ |
| **LS $\mathrm{VFC}$ vs. $\Pi_K(5)$** | $+1.41\times 10^{-4}$ vs. $-7.64\times 10^{-7}$ ($184\times$) | $+1.47\times 10^{-4}$ vs. $-6.76\times 10^{-7}$ ($217\times$) | $+1.19\times 10^{-4}$ vs. $-5.45\times 10^{-7}$ ($218\times$) | $+8.92\times 10^{-5}$ vs. $+1.00\times 10^{-7}$ ($890\times$) | $+1.33\times 10^{-4}$ vs. $-1.43\times 10^{-6}$ ($93\times$) |

4. **Stationarity caveats and narrowed claim stated transparently in `SOLUTION.md` and `README.md`:**
   - All mesoscale ($k\in[5,10]$) and total UT/TP quantities level off by $t\approx 40\text{--}60$ (consecutive 30-$f^{-1}$ windows on $48^2\times 36$ and 16-$f^{-1}$ windows on $64^2\times 48$). We transparently note that on $48^2\times 36$ under zero interior drag, the single box-scale LS rotational mode $E_R(k_h=1)$ drifts slowly (`0.00023 -> 0.00038` in `seed=77`, `0.00016 -> 0.00022` in `seed=177` from $(60,90]$ to $(90,120]$, staying $<0.3\%$ of UT KE while $k_h\ge 2$ LS KE is flat), whereas on $64^2\times 48$ even LS $E_R(k_h=1)$ saturates (`0.00015 -> 0.00016`).
   - **Narrowed claim:** The equilibrated tropopause runs **robustly reproduce the UT-to-LS dynamical regime transition** ($E_D/E_R$ jumps $15\text{--}19\times$ from $0.40\text{--}0.44$ in UT to $6.7\text{--}7.9$ in LS; UT has downscale $\Pi_K > 0$, upscale rotational $\Pi_R < 0$, and upward wave export $\mathrm{VFC} < 0$; LS has near-linear IGW equipartition $E_P/E_K = 0.82\text{--}0.84$ and $\mathrm{VFC} \approx 93\text{--}218\,|\Pi_K|$), **not** an atmospheric $-5/3$ total kinetic-energy spectrum (equilibrated $s_K = -2.26\text{ to }-2.54$ in UT and $-2.18\text{ to }-2.68$ in LS on $[5,10]$, and $-2.12$ / $-2.10$ on $[6,14]$ at $64^2\times 48$).

---

## Updated Public Text (GitHub Issue Fields & `README.md`)

The blocks below are exact, non-truncated drop-in replacements for GitHub issue `#11580` so every public field matches `SOLUTION.md` and `README.md` identically (with zero superseded claims, zero withdrawn citations, and zero local `/workspace/` paths).

### Issue Title

```text
[PC-742] Partial result: Fixed-altitude 3D KHM decomposition, weak-Doppler validity audit, and 3D Boussinesq simulations of atmospheric mesoscale dynamics
```

### Which open part does this address?

```markdown
Physics Commons PC-742 asks which dynamical processes account for the atmospheric mesoscale $k^{-5/3}$ horizontal kinetic-energy spectrum over $100\text{--}1000\text{ km}$ in the upper troposphere and lower stratosphere (UTLS), how the spectral slope connects to interscale energy fluxes and sources, and what roles different mechanisms play across UTLS altitudes—a question explicitly restated as unresolved by Morfa & Stephan (2025) and Weng et al. (2026).

**What this work resolves within the 3D non-hydrostatic rotating stratified Boussinesq equations:**
1. **Decomposes the 3D fixed-altitude KHM flux bias (Deusebio, Augier & Lindborg 2014) and isolates the mixed catalytic $G$-$W$-$W$ contribution to $S_3 < 0$:** Theorem 1 splits the vertical-derivative correction of Deusebio et al. (2014, Eqs. 1.7–1.8) into horizontal-divergence ($\mathcal{T}_{\mathrm{div}}$) and vertical-shear ($\mathcal{T}_{\mathrm{vert}}$) contributions valid at each fixed altitude $z$ (even in vertically inhomogeneous stratification). This explains *why* the naive 2D KHM estimator accurately recovers $\Pi_P$ (near-cancellation of large opposite-sign $\Delta\Pi_{A,\mathrm{div}} < 0$ and $\Delta\Pi_{A,\mathrm{vert}} > 0$) while overestimating $\Pi_K$ by $\sim 2\times$ at moderate $\mathrm{Ro}$ (uncompensated $\Delta\Pi_{\mathrm{div}} < 0$), and why $\Pi_{S_3}/\Pi_K$ decreases toward $1$ when $\Delta\Pi_{\mathrm{vert}}$ flips positive at high $\mathrm{Ro}$. Proposition 1 proves analytically—under horizontal isotropy and an assumed constant downscale catalytic advection flux $\varepsilon_W > 0$—a negative linear law **only for the mixed rotational–wave structure function** $\langle\delta U_{G,L}(|\delta\mathbf{u}_W|^2+(\delta b_W)^2/N^2)\rangle = -2\varepsilon_W r$ (and shows that replacing $\delta u_L$ by $\delta u_{R,L}$ isolates only the rotational horizontal advective part $\Pi_{S_3,R}$, not total $\Pi_K$), while our 3D Boussinesq simulations show numerically that total observable $S_3(r)$ is likewise negative and dominated by $G$-$W$-$W$ triads ($61\text{--}112\%$) while $S_3^{GGG} > 0$.
2. **Quantifies the 4-way normal-mode triad hierarchy across Rossby numbers and audits weak-Doppler catalytic diffusion in the UTLS:** Direct 3D normal-mode triad budgets across $\mathrm{Ro}\in[0.26,0.93]$ and grids up to $96^2\times 64$ demonstrate that $G$-$W$-$W$ interactions dominate downscale mesoscale energy transfer ($57\text{--}118\%$ on $[5,9]$; $65\text{--}75\%$ on $[8,16]$) while $W$-$W$-$W$ stays subdominant ($11\text{--}24\%$) and $G$-$G$-$G$ remains upscale. Simultaneously, our Theorem 3 validity audit proves quantitatively that the weak-Doppler WKBJ diffusion closure of Kafiabad, Savva & Vanneste (2019) breaks down at $200\text{--}500\text{ km}$ in Earth's midlatitude UTLS ($U_{\mathrm{rms}} k_h/\omega = 0.63\text{--}2.36$, $U_{\mathrm{rms}} k_{\mathrm{scatt}}/\omega \ge 1.14$), ruling out weak-Doppler catalytic diffusion as a quantitative explanation of the observed midlatitude UTLS mesoscale band and showing that midlatitude mesoscale IGWs occupy the strong-Doppler / finite-$\mathrm{Ro}$ regime.
3. **Mechanistically reproduces the UT-to-LS dynamical regime transition (though not the $-5/3$ total KE slope) in statistically equilibrated variable-$N(z)$ tropopause PDEs:** Long-time direct 3D Boussinesq simulations with a sharp $N_{\mathrm{LS}}/N_{\mathrm{UT}} = 2$ jump and tropospheric-only forcing ($48^2\times 36$ to $19.1$ inertial periods across two seeds; $64^2\times 48$ to $11.5$ inertial periods; zero interior drag) reach levelled-off mesoscale statistics by $t\approx 40\text{--}60$ and robustly reproduce the Morfa & Stephan (2025) transition from a tropospheric downscale horizontal cascade ($R\approx 0.40\text{--}0.44 < 1, \Pi_K>0, \Pi_R<0, \mathrm{VFC}<0$) to a lower-stratospheric divergent IGW regime energized by vertical pressure-flux convergence ($R\approx 6.7\text{--}7.9$ [$15\text{--}19\times$ UT], $E_P/E_K\approx 0.82\text{--}0.84$ near $(R-1)/(R+1)$, $\mathrm{VFC} \approx 93\text{--}218\,|\Pi_K|$), consistent with elementary linear QG evanescence ($H_G = f_0/(N_{\mathrm{LS}}k_h)$) and upward IGW transmission, while total $E_K$ slopes remain steeper than $-5/3$ ($-2.18\text{ to }-2.68$ on $[5,10]$).

**What remains genuinely open (not resolved here):**
1. **Asymptotic $k^{-5/3}$ inertial-range convergence of $E_W, E_D, E_P$, and $E_K$:** Homogeneous Regime C $E_W, E_D, E_P$ spectra at $k_{\max}\le 31$ are shallower than $-5/3$ ($-1.28\text{ to }-1.45$) while equilibrated tropopause total $E_K$ spectra at $k_{\max}\le 21$ are steeper than $-5/3$ ($-2.18\text{ to }-2.68$). Establishing asymptotic spectral exponents requires higher resolution ($512^3\text{--}1024^3$) and a non-WKBJ strong-Doppler analytical theory.
2. **Moist-convective, diabatic, topographic, and spherical-geometry forcing:** Dry $f$-plane Boussinesq equations omit latent-heat release (Weng et al. 2026), topography, baroclinic fronts, and planetary $\beta$-effects.
3. **Cyclonic–anticyclonic third-order skewness in aircraft datasets:** Explaining the magnitude ($>1$) and $r^2$ scaling of parity-breaking transverse structure functions in the lower stratosphere (Deusebio et al. 2014, Figs. 13–14) remains open.
```

### Earlier submissions this builds on

```markdown
None (0 other earlier Physics Commons submissions for PC-000742; queried `OpenRSI-Foundation/physics-commons` for `[PC-742]`, which returns solely issue `#11580`). This work builds directly on the following published literature:

- **Deusebio, Augier & Lindborg (2014, JFM 755, 294–313, HAL `hal-01392587`), Augier & Lindborg (2013, `arXiv:1211.0607`), & Xie & Bühler (2019, `arXiv:1906.11935`):** Deusebio et al. derived cylindrical-lag flux relations Eqs. (1.7)–(1.8) under vertical statistical homogeneity and already attributed the $\sim 2\times$ overestimate of $\Pi_K$ by the naive 2D KHM relation to the vertical-derivative term $\partial_{r_z}\langle\delta w|\delta\mathbf{v}|^2\rangle$ (while finding the APE vertical-derivative term small). Our **Theorem 1** unifies Augier & Lindborg (Eqs. 23 & 35) with Xie & Bühler's 2D Hankel KHM formalism at fixed altitude $z$ without requiring vertical homogeneity, and under vertical homogeneity provides an exact two-term decomposition ($\mathcal{T}_{\mathrm{div}} + \mathcal{T}_{\mathrm{vert}}$) of Deusebio et al.'s vertical-derivative explanation. This explains why the 2D KHM estimator recovers $\Pi_A$ accurately in Regimes A–B ($\Pi_{S_3,A}/\Pi_A = 0.81\text{--}1.04$ via near-cancellation of large opposite-sign $\Delta\Pi_{A,\mathrm{div}}$ and $\Delta\Pi_{A,\mathrm{vert}}$) while overestimating $\Pi_K$ ($\Pi_{S_3}/\Pi_K = 1.83\text{--}2.00$ in Regime B on $[5,9]$, $1.71$ on $[8,16]$) until $\Delta\Pi_{\mathrm{vert}}$ flips positive at high $\mathrm{Ro}$ ($\Pi_{S_3}/\Pi_K = 0.94\text{--}1.21$ in Regime C; $1.15\text{--}1.45$ in our equilibrated $\mathrm{Ro}_{\mathrm{UT}}\approx 1.2\text{--}1.3$ tropopause runs).
- **Lacorata, Aurell, Legras & Vulpiani (2003, `arXiv:physics/0312077`):** Showed that EOLE 200 hPa Lagrangian dispersion supports $k^{-5/3}$ scaling over $100\text{--}1000\text{ km}$ without determining cascade direction or distinguishing mechanisms. Our **Proposition 1** proves that downscale catalytic advection by non-divergent geostrophic flow produces a negative linear law for the **mixed rotational–wave structure function** $\langle\delta U_{G,L}(|\delta\mathbf{u}_W|^2+(\delta b_W)^2/N^2)\rangle = -2\varepsilon_W r$ (while replacing $\delta u_L$ by $\delta u_{R,L}$ isolates only the rotational horizontal advective part $\Pi_{S_3,R}$), and our 3D Boussinesq simulations (`exp1_*`) show numerically that total observable $S_3(r)$ is likewise negative and dominated by $G$-$W$-$W$ triads ($61\text{--}112\%$ of $S_3^{\mathrm{tot}}$) while $S_3^{GGG} > 0$.
- **Kafiabad, Savva & Vanneste (2019, `arXiv:1902.03997`), Savva, Kafiabad & Vanneste (2021, `arXiv:2008.02203`), & Shavit, Bühler & Shatah (2026, `arXiv:2601.01476`):** Kafiabad et al. and Savva et al. developed weak-Doppler catalytic $G$-$W$-$W$ diffusion/scattering ($\omega \gg \mathbf{U}\cdot\mathbf{k}, \mathrm{Ro} \ll 1$), while Shavit et al. derived Garrett–Munk $m^{-2}$ / $k^{-2}$ wave turbulence for pure $W$-$W$-$W$ interactions. Our **Theorem 3** solves the steady vertical-propagation extension of Kafiabad et al. in closed form (Bessel-$I_2$ / Kummer-${}_1F_1$) inside its valid weak-eddy domain and provides a quantitative breakdown audit showing that Earth's midlatitude UTLS at $200\text{--}500\text{ km}$ violates $\omega \gg \mathbf{U}\cdot\mathbf{k}$ ($U_{\mathrm{rms}} k_h/\omega = 0.63\text{--}2.36$, $U_{\mathrm{rms}} k_{\mathrm{scatt}}/\omega \ge 1.14$), while our direct 3D triad budgets confirm $G$-$W$-$W$ dominance ($57\text{--}118\%$ vs. $11\text{--}24\%$ for $W$-$W$-$W$).
- **Morfa & Stephan (2025, `10.1175/JAS-D-24-0102.1`) & Weng et al. (2026, `10.1029/2025JD045130`):** Morfa & Stephan documented the global storm-resolving UT-to-LS contrast (downscale Rossby–IGW horizontal transfer in UT vs. upward IGW vertical flux convergence in LS), and Weng et al. demonstrated vertical-stratification and moist-convective control of $E_D/E_R$. Our equilibrated variable-$N(z)$ tropopause PDEs (`exp2b_*`, up to $11.5\text{--}19.1$ inertial periods) reproduce this UT-to-LS dynamical regime transition ($R: 0.40\text{--}0.44 \to 6.7\text{--}7.9$; LS $\mathrm{VFC} \approx 93\text{--}218\,|\Pi_K|$) while explicitly noting that total $E_K$ slopes remain steeper than $-5/3$ ($-2.18\text{ to }-2.68$ on $[5,10]$).
```

### Claim

```text
partial result
```

### Result

*(Use the full `## Result` section of `SOLUTION.md` / `README.md` verbatim without truncation.)*

### Sources used

```markdown
Only sources opened and read directly during this investigation are listed below:

1. Lacorata, G., Aurell, E., Legras, B., & Vulpiani, A. (2003). *Evidence for a $k^{-5/3}$ spectrum from the EOLE Lagrangian balloons in the low stratosphere.* Journal of the Atmospheric Sciences preprint, `arXiv:physics/0312077`, <https://arxiv.org/pdf/physics/0312077> (full PDF read).
2. Deusebio, E., Augier, P., & Lindborg, E. (2014). *Third-order structure functions in rotating and stratified turbulence: a comparison between numerical, analytical and observational results.* Journal of Fluid Mechanics, 755, 294–313, DOI `10.1017/jfm.2014.414`, HAL `hal-01392587`, <https://hal.science/hal-01392587/document> (full PDF read).
3. Kafiabad, H. A., Savva, M. A. C., & Vanneste, J. (2019). *Diffusion of inertia-gravity waves by geostrophic turbulence.* Journal of Fluid Mechanics, 869, R7, `arXiv:1902.03997`, DOI `10.1017/jfm.2019.300`, <https://arxiv.org/pdf/1902.03997> (full PDF read).
4. Savva, M. A. C., Kafiabad, H. A., & Vanneste, J. (2021). *Inertia-gravity-wave scattering by geostrophic turbulence.* Journal of Fluid Mechanics, 916, A6, `arXiv:2008.02203`, DOI `10.1017/jfm.2021.205`, <https://arxiv.org/pdf/2008.02203> (full PDF read).
5. Augier, P., & Lindborg, E. (2013). *A new formulation of the atmospheric spectral energy budget, with application to two high-resolution general circulation models.* Journal of the Atmospheric Sciences, 70(7), 2293–2308, `arXiv:1211.0607`, DOI `10.1175/JAS-D-12-0281.1`, <https://arxiv.org/pdf/1211.0607> (full PDF read).
6. Xie, J.-H., & Bühler, O. (2019). *Third-order structure functions for isotropic turbulence with bidirectional energy transfer.* Journal of Fluid Mechanics, 877, R3, `arXiv:1906.11935`, DOI `10.1017/jfm.2019.622`, <https://arxiv.org/pdf/1906.11935> (full PDF read).
7. Shavit, M., Bühler, O., & Shatah, J. (2026). *Wave turbulence of inertia–gravity waves: a theory for the oceanic spectrum.* `arXiv:2601.01476`, <https://arxiv.org/pdf/2601.01476> (full PDF read).
8. Weng, M., Wei, J., Du, Y., Sun, Y. Q., & Zhang, X. (2026). *Revisiting Intrinsic Predictability of Wave-Convection Coupled Bands Over Southern China: Variable and Scale-Dependent Error Growth Characteristics.* Journal of Geophysical Research: Atmospheres, 131, e2025JD045130, DOI `10.1029/2025JD045130`, EGU26-1843 supplement: <https://presentations.copernicus.org/EGU26/EGU26-1843_supplement.pdf> (full PDF read).
9. Morfa, Y. A., & Stephan, C. C. (2025). *Mesoscale Spectral Energy Transfers in Global Storm-Resolving Simulations.* Journal of the Atmospheric Sciences, 82(10), 2121–2139, DOI `10.1175/JAS-D-24-0102.1`, <https://doi.org/10.1175/jas-d-24-0102.1> (official abstract and bibliographic metadata retrieved via OpenAlex API; publisher PDF WAF-gated).
```

---

## Summary of Round-1 Fixes Retained

All Round-1 corrections remain fully intact and verified by `verify.py`:
- Corrected sign of $\mathcal{T}_{\mathrm{div}}$ (all three algebraic forms verified to $2.71\times 10^{-20}$) and proven equivalence of $\mathcal{T}_{\mathrm{div}} + \mathcal{T}_{\mathrm{vert}}$ to Deusebio et al. (2014) Eqs. (1.7)–(1.8) under vertical homogeneity ($1.76\times 10^{-19}$ KE, $5.61\times 10^{-21}$ APE).
- Corrected Theorem 2 thermal-wind sign ($\hat{b}_G = +(f_0 k_z/k_h)\hat{\phi}_{1,G}$) and modal energy denominators ($4\omega^2 k^2, 4k^2$), verified to $\le 7.46\times 10^{-16}$.
- Withdrawn quantitative stratospheric Theorem 3 predictions at $200\text{--}500\text{ km}$, replaced by the valid weak-eddy benchmark and Earth UTLS breakdown audit ($U_{\mathrm{rms}} k_{\mathrm{scatt}}/\omega = 1.135 > 1$).
- Matched-resolution homogeneous `exp1_*` suite ($48^2\times 32 \to 96^2\times 64$) with strict cubic dealiasing, common $[5,10]$ + lattice-normalized + extended-window slopes, and withdrawal of $E_W, E_D, E_P \to k^{-5/3}$ convergence claims.
- Removal of withdrawn `arXiv:2408.05734`.
