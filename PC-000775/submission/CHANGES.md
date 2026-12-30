# Summary of Revisions for PC-000775 (Response to Issue #11598 Round-2 Review)

This Round-2 revision addresses both expert reviewer requests on Physics Commons Issue `#11598` (`https://github.com/OpenRSI-Foundation/physics-commons/issues/11598`, review comment by `Schuture` on 2026-12-29T16:03:54Z), adds a thorough comparison with concurrent Physics Commons submission `#14738` (`xiaohuang-6`, 2026-12-30), and provides exact GitHub issue synchronization text to replace stale pre-Round-1 fields in `issue_11598.json`. Every numerical result below is reproduced verbatim by `verify.py` (Python 3 standard library + `numpy` + `scipy` only, zero network calls, exit code `0`, runtime `22.7 s` standard / `24.0 s` under `python3 -W error` on 8 workers, zero warnings, bit-identical output).

---

## Round-2 Reviewer Request 1: Correct the Kinney et al. Baseline (`KinIn/C` vs. `KinTot/C`), Diagnose Spikes, & Withdraw Invalid Fig. 5(b) Reproduction Claim

**Reviewer critique (verbatim summary):** Correct the statement that `KinIn/C` is Kinney et al.'s method and reproduces their Fig. 5(b): Round-1 `verify.py` built `KinIn/C` from our unitary elastic term (on `smooth_n3`) plus first-order inelastic terms (on `strict_fc`), whereas Kinney et al.'s Eq. (2) with their stated $T$-matrix orders gives a first-order elastic and interference part; either compare against a consistent baseline of that kind (explaining its large spikes and whether they come from resolving resonances more finely than Kinney et al. did) or withdraw the reproduction claim and the `+45.8% to +2.8%` comparison with their sawtooth.

**Exact changes made:**
1. **Withdrew `KinIn/C`, the Fig. 5(b) reproduction claim, and the `+45.8% to +2.8%` sawtooth comparison everywhere:**
   - Removed the hybrid `(rk["w_inel"] + ru["w_el"]) / w_c` (`KinIn/C`) column completely from `verify.py` and `SOLUTION.md`, explicitly noting that it mixed unitary elastic scattering (`smooth_n3`) with first-order DW inelastic scattering (`strict_fc`) and was not Kinney et al.'s Eq. (2).
   - Withdrew the claim that our perturbative baseline reproduces Kinney et al.'s Fig. 5(b) sawtooth and removed the `+45.8% to +2.8%` comparison throughout `SOLUTION.md`.
2. **Replaced with a fully consistent $\mathcal{O}(V^2)$ Kinney et al. Eq. (2) baseline on both adaptive (`KinDW_ad/C`) and fixed (`KinDW_fg/C`) energy grids (`verify.py` & `SOLUTION.md` Table 3):**
   - Made diagonal elastic+interference in `mode_calc="kinney_dw"` integrate bare $\hat{V}$ (`dV0_ext_w`, `Y2_2p2p_w`) on the same extended radial grid ($R_{\text{ext}} = \max(4 R_{\text{WS}}, 70)\,a_0$) used by off-diagonal quadrupole and by the Coulomb reference `_compute_b3_coulomb_width`, ensuring 100% consistency with Kinney et al. Eq. (2) + Eq. (4) (at $\rho = 0.40\text{ g/cm}^3$, `KinDW_ad/C = 0.597`, matching Kinney et al. Fig. 5(b)'s $\sim 0.60$).
   - Added `_compute_b3_kinney_dw_fixed_grid(aa, n_E=150, lmax_p=11)` evaluating the **exact same** consistent $\mathcal{O}(V^2)$ Eq. (2) formula on a non-adaptive 150-point logarithmic energy grid (`KinDW_fg/C`) to test grid-resolution sensitivity directly.
3. **Exact physical and numerical diagnosis of the spikes in `KinDW_ad/C` vs. Kinney et al. Fig. 5(b):**
   - Corrected the Round-1 mislabeling of `rho = 0.0008`: the dominant spike is the **$6g$ ($\ell=4$) shape resonance** at $E_r = 0.0065\text{ eV}, \Gamma_{\text{tun}} = 1.04\times 10^{-8}\text{ eV}$ (plus $6h$ at $0.0932\text{ eV}, \Gamma_{\text{tun}} = 1.89\times 10^{-5}\text{ eV}$).
   - Demonstrated that all three spikes in `KinDW_ad/C` originate from the **$1/\Gamma_{\text{tun}}$ unitarity divergence** of the long-range $2p$ quadrupole ($Y^{(2)}_{2p,2p}(r) \sim \langle r_{2p}^2\rangle / r^3$) inside the consistent $\mathcal{O}(V^2)$ elastic-difference term (Sec. 3.1):
     - $\rho = 0.0008\text{ g/cm}^3$ ($6g$, $\Gamma_{\text{tun}} = 1.04\times 10^{-8}\text{ eV}$): `KinDW_ad/C = 11957.118` vs. fixed-grid `KinDW_fg/C = 0.984` (the fixed log grid completely steps over the $10\text{ neV}$ resonance!).
     - $\rho = 0.0100\text{ g/cm}^3$ ($4d$, $\Gamma_{\text{tun}} = 1.61\times 10^{-3}\text{ eV}$): `KinDW_ad/C = 4.513` vs. fixed-grid `KinDW_fg/C = 2.762` (strong grid-resolution attenuation; cf. Kinney et al. Fig. 3(a,d) where only broader $6f$ appears in elastic cross sections at $\rho = 10^{-3}\text{ g/cm}^3$).
     - $\rho = 0.0520\text{ g/cm}^3$ ($3d$, $\Gamma_{\text{tun}} = 3.50\times 10^{-2}\text{ eV}$): `KinDW_ad/C = 2.631` ($3.35\times$ jump from $0.786$) vs. fixed-grid `KinDW_fg/C = 2.357` (broad enough to be resolved even on a 150-point log grid, explaining why finite peaks in Kinney et al. Fig. 5(b) also reflect their discrete $\sim 10$ points/decade density sampling stepping past the narrowest threshold region — e.g. at $\rho = 0.0010, 0.0130, 0.0640, 0.0800\text{ g/cm}^3$, `KinDW_ad/C` naturally drops to $1.144, 1.056, 1.194, 1.096$ — and/or implementation details of their elastic-interference quadrature).

---

## Round-2 Reviewer Request 2: Include Coherent $S_{11}$–Upper-State Elastic Interference in `UniFull/C`

**Reviewer critique (verbatim summary):** Include in `UniFull/C` the coherent interference between the resonant lower-state amplitude ($S_{11}$) and the upper-state elastic amplitude, which was lost because recapture and elastic terms were added as separate squares, and update the table (reviewer check: changes the ratio by up to $\sim 5\%$ near $0.010\text{ g/cm}^3$ and leaves the smoothing at $n = 3$ largely intact).

**Exact changes made:**
1. **Analytical derivation (`SOLUTION.md` Sec. 3.3) & Check 0 machine-precision verification (`verify.py`):**
   - Derived from Baranger's exact $LS$-coupled $2p - 2s$ formula ($L_u = 1, L_l = 0, s_a = 1/2$, weight $\frac{2J_L+1}{3}\frac{2S+1}{4}$) the exact coherent decomposition with $S_l = e^{2i\delta_L^{(2s)}}\tilde{S}_{11}^{(L,S)}$, $S_u^{\text{el}} = e^{2i\delta_{L, J_L}^{(2p)}}$, and $\Delta\delta_{L,J_L} = \delta_{L,J_L}^{(2p)} - \delta_L^{(2s)}$:
     $$\mathrm{Re}\!\left[1 - e^{2i\Delta\delta}\tilde{S}_{11}^*\right] = 2\sin^2(\Delta\delta) + \frac{1}{2}|S_{21}|^2 + \frac{1}{2}|1 - \tilde{S}_{11}|^2 + \underbrace{\left[(\cos 2\Delta\delta - 1)\,\mathrm{Re}(1 - \tilde{S}_{11}) + \sin 2\Delta\delta\,\mathrm{Im}(1 - \tilde{S}_{11})\right]}_{\Delta_{\text{coh}}}.$$
   - Verified in Check 0 to **`8.88e-16`** pointwise error and **`0.0`** violation of the Baranger unitarity bound $0 \le \mathrm{Re}[1 - e^{2i\Delta\delta}\tilde{S}_{11}^*] \le 2$ (whereas adding separate squares reaches `2.542` at $\Delta\delta = 0.55\text{ rad}$ and `3.223` at $\Delta\delta = 0.90\text{ rad}$, violating $\le 2$!), and verified the exact isolated-resonance integral $\int\{\mathrm{Re}[1 - e^{2i\Delta\delta}\tilde{S}_{11}^*] - 2\sin^2\Delta\delta\}\,dE = \pi\Gamma_{\text{AI}}\cos(2\Delta\delta)$ (`+0.712507` at $0.55\text{ rad}$ and `-0.356888` at $0.90\text{ rad}$).
2. **Implementation in Benchmark 2E (`verify.py` `_compute_b3_aa_total_width`) & convergence audit (Check 4):**
   - Computed $J_L$-averaged elastic phase factors $\bar{c}_L(E_0) = \sum_{J_L}\frac{2J_L+1}{3(2L+1)}\cos(2\Delta\delta_{L,J_L})$ and $\bar{s}_L(E_0) = \sum_{J_L}\frac{2J_L+1}{3(2L+1)}\sin(2\Delta\delta_{L,J_L})$ and included the exact coherent cross-term `w_coh` across all four lower-state pieces (open-channel resonant, closed-channel resonant wing, open-channel non-resonant, and below-threshold bound Feshbach DC).
   - Included incoming shape-resonance energy grid points (`res_by_l[L][0]`) inside the quadrature grid of broad/low-energy Feshbach DC states so both `ker_dc` and `ker_coh_dc` share the same resonance-resolved grid (eliminating quadrature error on overlapping $3d/3p$ and $4f/3d$ resonances; verified in Check 4 to **$0.15\%$** at $0.010\text{ g/cm}^3$ and **$0.34\%$** at $0.052\text{ g/cm}^3$ under $2\times$ DC grid refinement, and **$1.26\%$** under $\ell_{\max} = 11 \to 14$).
3. **Round-1 vs. Round-2 Benchmark 2E comparison (key densities):**

| $\rho$ (g/cm$^3$) | Round-1 `UniFull/C` (incoh.) | Round-2 `UniFull/C` (coherent) | `coh%` ($w_{\text{coh}}/w_{\text{incoh}}$) | Total change vs. Round 1 | Consistent `KinDW_ad/C` (fixed `KinDW_fg/C`) |
|---|---|---|---|---|---|
| 0.0008 ($6g, 6h$) | 1.307 | **1.297** | $-0.57\%$ | $-0.78\%$ | 11957.118 (0.984) |
| 0.0010 ($6f$) | 1.332 | **1.308** | $-0.77\%$ | $-1.77\%$ | 1.144 (1.156) |
| 0.0080 (pre-$n=4$) | 0.983 | **0.968** | $-0.53\%$ | $-1.51\%$ | 0.915 (0.901) |
| **0.0100 ($4d, 4f$)** | 1.154 | **1.097** | **$-4.63\%$** | **$-4.95\%$** | 4.513 (2.762) |
| 0.0130 ($4p$) | 1.245 | **1.204** | $-2.93\%$ | $-3.33\%$ | 1.056 (1.047) |
| 0.0445 (pre-$3d$) | 0.927 | **0.923** | $-0.47\%$ | $-0.47\%$ | 0.788 (0.776) |
| 0.0460 (post-$3d$) | 0.937 | **0.931** | $-0.55\%$ | $-0.63\%$ | 0.786 (0.774) |
| **0.0520 ($3d$)** | 0.953 | **0.923** | **$-3.03\%$** | **$-3.18\%$** | 2.631 (2.357) |
| 0.0640 ($\rho_*$) | 0.945 | **0.942** | $-0.03\%$ | $-0.28\%$ | 1.194 (1.182) |
| 0.0800 ($3p$) | 0.897 | **0.892** | $-0.39\%$ | $-0.48\%$ | 1.096 (1.084) |
| 0.4000 (high-$\rho$) | 0.486 | **0.485** | $-0.12\%$ | $-0.12\%$ | 0.597 (0.588) |

   - Exactly matching the reviewer's independent check: coherent $S_{11}$–elastic interference reduces `UniFull/C` by **$-4.63\%$** (`-4.95%` vs. Round-1 `1.154`, to `1.097`) at $\rho = 0.0100\text{ g/cm}^3$ (where bound $(2p\,3d)$ overlaps the $4f$ elastic shape resonance) and by **$-3.03\%$** at $\rho = 0.0520\text{ g/cm}^3$ (where $(2p\,3p)$'s $L=2$ wing overlaps the $3d$ elastic shape resonance, restoring $\mathrm{Re}[1 - S_u S_l^*] \le 2$), while leaving the smoothing across $n = 3$ completely intact (**$0.923 \to 0.931 \to 0.923 \to 0.942 \to 0.892$**, maximum shoulder rise $+2.1\%$ vs. the $3.35\times$ consistent perturbative spike in `KinDW_ad/C`).

---

## Comparison with Concurrent Submission `#14738` & Literature Audit
- Added an explicit comparison with concurrent Physics Commons submission **`#14738`** (`xiaohuang-6`, 2026-12-30) in `SOLUTION.md` `## Comparison with known results` and `## Sources`, documenting both quantitative cross-validations (identical Baranger coherent integral `0.712507` at $\Delta\delta = 0.55\text{ rad}$, large adaptive-grid spikes in consistent $\mathcal{O}(V^2)$ Eq. (2) B III widths, strictly negative coherent interference shifts, and mild $+4\text{--}8\%$ dynamic RPA anti-screening in Al) and key complementary strengths (our INFERNO Si $3p\to 3d / 4s / 2p\to 3s$ benchmarks, extended-grid B III integrals + below-threshold Feshbach DC resonances, and full screened-AA vs. Coulomb continuum 3BR wavefunction calculation in Al).
- Re-downloaded and read all 8 cited arXiv papers directly from arXiv PDFs/LaTeX sources (`2311.15418`, `2602.22064`, `2607.00875`, `2411.18357`, `2212.06229`, `2601.19538`, `2603.05865`, `2608.00797`) and archived verified literature notes.

---

## GitHub Issue & Materials Sync Instructions (for Publisher)

Inspection of `issue_11598.json` revealed that Round 1 updated `### Result` (truncated mid-paragraph at the char limit) and `### Materials`, leaving the **Title**, `### Which open part does this address?`, `### Earlier submissions this builds on`, and `### Sources used` stale from the initial pre-Round-1 submission (including the withdrawn phrase `"unexplained 20–30% discontinuous upward sawtooth jumps"`, `"0 earlier issues found"`, and two unopened arXiv IDs `2309.06898`, `2102.00318`). When updating GitHub Issue `#11598`, please apply all of the following:

1. **Updated Issue Title** (matches `Claim: partial result`):
   > `[PC-775] Partial result: Unified spectral-operator and coherent unitary K-matrix treatment of electron-impact processes in pressure-ionized dense plasmas`

2. **Drop-in replacement for `### Which open part does this address?` (1,472 chars, fits under 1,500-char limit without truncation):**
```markdown
This partial result addresses the core open questions across all three problem-card sources within the spherical Kohn-Sham AA + unitary $K$-matrix / homogeneous-gas RPA framework:

1. **Piron (arXiv:2311.15418, Sec. VI; arXiv:2411.18357, Sec. 5.4):** Derives a double-counting-free spectral collision operator when continuum electrons already enter $V_{\text{AA}}$, proves channel-sum continuity ($\ell \ge 1$) vs. individual continuity ($\ell = 0$) and Fermi-Dirac detailed balance across pressure ionization (Si CE $\leftrightarrow$ CI and DC/AI $\leftrightarrow$ CE/CD), and extends AA rates to degenerate CI and 3BR.
2. **Kinney et al. (arXiv:2602.22064, Sec. III–IV):** Kinney et al. attribute the sharp sawtooth rises in B III $w_{\text{AA}}/w_{\text{Coul}}$ to pressure ionization of $n = 7, 6, 5, 4, 3$ shells and leave open (i) wavefunction vs. interaction screening, (ii) non-unitary $T$-matrices and exchange, (iii) resonance lifetimes, and (iv) binary-collision breakdown. We address (i)–(iii) via dynamic RPA, unitary pole $K$-matrices, coherent Baranger $S_u S_l^*$ interference, and consistent $\mathcal{O}(V^2)$ Eq. (2) adaptive vs. fixed-grid baselines; (iv) remains open.
3. **Ansia et al. (arXiv:2607.00875, Sec. IV–V):** Supplies a DFT AA + dynamic-RPA mechanism for solid-density Al $2p$ 3BR suppression ($3.54\times\text{--}8.86\times$, $\tau_{\text{3BR}} = 42.16\text{--}45.54\text{ fs}$) via Wigner threshold suppression without ad hoc IPD scaling.
```

3. **Drop-in replacement for `### Earlier submissions this builds on` (2,233 chars, fits under 2,500-char limit without truncation):**
```markdown
This Round-2 revision updates prior rounds of **#11598** (`TianyuCodings`, reviewed by `Schuture`) and compares against concurrent independent submission **#14738** (`xiaohuang-6`, 2026-12-30).

- **Round-1 & Round-2 updates to #11598:** Round 1 replaced the invalid $K_{11}=K_{22}=0$ ansatz with the exact multichannel resonance-pole $K$-matrix, applied unitary $2\times 2$/$3\times 3$ $S$-matrices directly to B III and Si, fixed a factor-of-2 HWHM prefactor bug, corrected the characterization of Kinney et al., and computed total B III AA widths across $n = 6, 4, 3$. Round 2 resolves both rev-2 critiques: (1) withdrawing the invalid hybrid `KinIn/C` column, its Fig. 5(b) reproduction claim, and the `+45.8% to +2.8%` comparison, replacing them with consistent $\mathcal{O}(V^2)$ Eq. (2) adaptive (`KinDW_ad/C`) and fixed-grid (`KinDW_fg/C`) baselines that diagnose the $1/\Gamma_{\text{tun}}$ quadrupole spikes (`11957` at $0.0008$, `4.51` at $0.010$, `2.63` at $0.052$ vs. fixed-grid `0.984, 2.76, 2.36`); and (2) incorporating exact coherent Baranger $S_{11}$–elastic interference (`w_coh`) into `UniFull/C`, shifting `UniFull/C` by $-4.63\%$ at $0.010\text{ g/cm}^3$ ($1.154\to 1.097$) and $-3.03\%$ at $0.052\text{ g/cm}^3$ ($0.953\to 0.923$) while keeping the $n = 3$ crossover smooth ($0.923\to 0.931\to 0.923\to 0.942\to 0.892$, max rise $+2.1\%$).
- **Comparison with #14738 (`xiaohuang-6`):** Both independently confirm the Baranger coherent identity and integral $\pi\Gamma_1\cos(2\Delta\delta)$ (`0.712507` at $\Delta\delta=0.55\text{ rad}$), large adaptive-grid Eq. (2) spikes at narrow thresholds, strictly negative coherent interference shifts, and mild $+4\text{--}8\%$ dynamic RPA anti-screening in Al. Complementing `#14738`'s 80-dps Arb/square-well checks and $R_{\text{WS}}$-truncated C++17 B III solver, our work tests $\ell \ge 1$ vs. $\ell = 0$ crossovers directly in INFERNO Si, integrates extended B III orbitals ($R_{\text{ext}}\ge 70\,a_0$, matching $w_{\text{Coul}}$ and `KinDW_ad/C=0.597` at $0.40\text{ g/cm}^3$) with below-threshold Feshbach DC resonances, and computes full screened-AA vs. Coulomb continuum 3BR wavefunctions in Al ($3.54\times\text{--}8.86\times$ Wigner threshold suppression).
```

4. **Concise untruncated drop-in for `### Result` (`3,481` chars `< 3,500`; full 18-density Table 3 & derivations in `submission/SOLUTION.md`):**
```markdown
We construct a double-counting-free, unitary average-atom (AA) electron-impact collision formalism across pressure ionization, verified on Si ($T=20$ eV), B III ($T=10.6$ eV, $\rho=8\times 10^{-4}\text{–}0.40\text{ g/cm}^3$), and solid-density Al ($T=2\text{–}13$ eV):

1. **Exact Partitioning & Dynamic-RPA Collision Operator:** Subtracting the Kohn-Sham static mean field $\hat{V}_{\text{AA}}$ from the exact interaction yields $\Delta\hat{V} = \hat{v}_{\text{eff}}(\omega) - [\hat{V}_{\text{AA}} - \hat{V}_{\text{ion}}]$ with zero double counting; all rates use one self-consistent spectral density $\rho_\ell(\varepsilon)$ and dynamic RPA $\epsilon_e^{\text{RPA}}(q,\omega)$, obeying Fermi-Dirac detailed balance to $1.9\times 10^{-16}\text{–}2.7\times 10^{-15}$.
2. **Channel-Sum Continuity ($\ell\ge 1$) vs. Individual Continuity ($\ell=0$):** For $\ell\ge 1$, centrifugal barrier narrowing makes bound CE and continuum resonant CI exchange weight smoothly across $\rho_{\text{PI}}$ (INFERNO Si $3p\to 3d$ at $\rho_{\text{PI}}=0.391\text{ g/cm}^3$: sum jump $0.008\%$ vs. $100\%$ individual jump; $2p\to 3s$ $\ell=0$ stays individually smooth to $0.27\%$).
3. **Exact Resonance-Pole $K$-Matrix & Coherent Baranger $S_u S_l^*$ Interference:** Retaining full diagonal/off-diagonal pole terms $\mathbf{K}(E)=\mathbf{K}^{\text{bg}}+\boldsymbol{\gamma}\boldsymbol{\gamma}^T/(E_0-E)$ preserves unitarity ($1.33\times 10^{-15}$) and the exact channel-1 optical sum $2\pi\Gamma_{\text{AI}}$ across $\rho_{\text{PI}}$. Coupling resonant $S_{11}$ coherently with the $J_L$-resolved $2p$ elastic amplitude $e^{2i\delta^{(2p)}}$ adds $\Delta_{\text{coh}}=(\cos 2\Delta\delta-1)\mathrm{Re}(1-\tilde{S}_{11})+\sin 2\Delta\delta\,\mathrm{Im}(1-\tilde{S}_{11})$ (Check 0 err $8.88\times 10^{-16}$, $[0,2]$ unitarity violation $0.0$, isolated integral $\pi\Gamma_{\text{AI}}\cos 2\Delta\delta=+0.712507$ at $0.55$ rad, $-0.356888$ at $0.90$ rad).
4. **B III $2p-2s$ Total Line Widths Across $n=6,4,3$ (Consistent Eq. 2 Baseline vs. Coherent Unitary AA):**
   - We withdraw the Round-1 hybrid `KinIn/C` column, its Fig. 5(b) reproduction claim, and the `+45.8% to +2.8%` comparison. A consistent $\mathcal{O}(V^2)$ Kinney et al. Eq. (2) baseline on `strict_fc` exposes $1/\Gamma_{\text{tun}}$ quadrupole elastic spikes on an adaptive grid (`KinDW_ad/C`: `11957` at $0.0008$ [$6g$], `4.513` at $0.0100$ [$4d$], `2.631` [$3.35\times$ jump from `0.786`] at $0.0520$ [$3d$], dropping to `0.597` at $0.40\text{ g/cm}^3$); a fixed 150-pt log grid (`KinDW_fg/C`) steps over $6g$ (`0.984`) and damps $4d$ (`2.762`) while still spiking at $3d$ (`2.357`).
   - Full coherent unitary `UniFull/C` eliminates all $1/\Gamma_{\text{tun}}$ spikes: coherent $S_{11}$–elastic interference shifts `UniFull/C` strictly downward, peaking at **`-4.63%`** (`1.154 -> 1.097`) at $0.0100\text{ g/cm}^3$ ($4f/3d$ overlap) and **`-3.03%`** (`0.953 -> 0.923`) at $0.0520\text{ g/cm}^3$ ($3d/3p$ overlap), while keeping the $n=3$ crossover smooth (**`0.923 -> 0.931 -> 0.923 -> 0.942 -> 0.892`**, max rise `+2.1%`, converging to `0.485` at $0.40\text{ g/cm}^3$).
5. **Solid-Density Al $2p$ Degenerate 3BR (Ansia et al. `2607.00875`):** Screened AA continuum Wigner threshold suppression + dynamic RPA anti-screening ($+3.8\%\text{–}+7.9\%$) suppresses 3BR by **$8.86\times\text{–}3.54\times$** vs. Coulomb+IPD ($\tau_{\text{3BR}}=45.54\text{–}42.16\text{ fs}$ at $T=2\text{–}13$ eV). Full tables: `submission/SOLUTION.md`.
```

5. **Also sync `### Claim` (`partial result`), `### Sources used` (exact 8 opened arXiv IDs + Issues `#11598` and `#14738`, removing unopened `2309.06898` and `2102.00318`), `### Materials` (pinned Round-2 commit), and `PC-000775/README.md` (replace stale pre-Round-2 text with revised `submission/SOLUTION.md` or a pointer to `submission/SOLUTION.md`).**

---

## Summary of Preserved Round-1 Fixes (from Previous Revision)
- Corrected Sec. 3.2 resonance-pole $K$-matrix derivation retaining diagonal/off-diagonal pole terms and background $\mathbf{K}^{\text{bg}}$ via Sherman-Morrison (`|S21|^2 = 0.007955`, ch.1 sum `3.141591 = 2pi*Gai`, ch.2 sum `0.006283 = 2pi*Gt`, unitarity err `1.33e-15`).
- Applied exact unitary $2\times 2$ and $3\times 3$ $LS$ $S$-matrices directly to B III (Benchmark 2C, fixing the $\pi/8 \to \pi/4$ HWHM factor-of-2 prefactor bug) and Si (Benchmark 1C), separating true excitation (`U_EX`) from resonant recapture (`U_RECAP`).
- Corrected characterization of Kinney et al. (who explicitly attribute sharp upward width increases to pressure ionization) and implemented total partial-wave-summed B III AA widths across $n = 6, 4, 3$ (Benchmark 2E).
- Accelerated `verify.py` losslessly with batched Numerov, precomputed Slater potentials, and 8-worker `ProcessPoolExecutor` parallelism.
