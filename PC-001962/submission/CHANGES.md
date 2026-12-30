# Changes in Response to Issue #11686 Revision Round 2 Reviewer Requests (PC-001962)

This document itemizes each of the three Revision Round 2 reviewer requests on Physics Commons issue `#11686` (`<!-- pc-intake:revision-2 -->`) verbatim, details the analytical, electromagnetic, numerical, and presentation revisions implemented in [`SOLUTION.md`](SOLUTION.md) and [`verify.py`](verify.py), and provides a complete Before (Round 1) vs. After (Round 2, settled $12.4\text{ nm}$ $\pm$ remaining uncertainty) comparison table.

---

## Request 1: Model Fabricable Mechanical Supports for Headline Structures and Withdraw Unsupported / Hand-Zeroed Claims

> *"Last round's request for a buildable structure is not yet met for the headline results: the 700 nm design (43.6% transport) is computed as silicon pillars with no substrate, posts or membrane, and when we reran your code adding the 800 nm SiO2 posts and substrate used in your other lateral cases, the vertical dipole alpha_yI went from 0 to about -0.096 and transport fell to 0.0%, so please model a support that can be fabricated and report what survives, or withdraw the buildable and transport claims for this design; similarly, the 45.2% lateral-DBR figure sets the computed vertical dipole to zero by hand (the full field gives 0.0%) and should not be presented as a device result."*

### Actions Taken
1. **Withdrew the unsupported free-floating `700 nm` (`43.6%`) structure and verified the reviewer's negative control live in `verify.py`:**
   - Removed the unsupported free-floating `700 nm` pillar array from all buildable/headline claims in `SOLUTION.md` and `verify.py`.
   - Added the reviewer's negative control directly in `verify.py` (`L4_700_bot_posts`: straight $h = 700\text{ nm}$ dual Si pillars on bottom-only $800\text{ nm}$ $\mathrm{SiO}_2$ posts + $\mathrm{SiO}_2$ substrate), confirming $\alpha_{y,I} = -0.0980$ and `0.0% ± 0.0%` transport (`[Sep]` and `[Full3D]`), with `assert b1["L4_700_bot_posts_3d"] == 0.0`.
2. **Withdrew the hand-zeroed `45.2%` lateral-DBR (`[Lat-only]`) figure completely:**
   - Deleted all `[Lat-only]` / hand-zeroed $\alpha_{y,I} = 0$ tracking rows from `verify.py` and `SOLUTION.md`.
   - Benchmark 3 now reports **full-field 3D transport only** for Shiloh 2021 (`N_DBR = 0` and `N_DBR = 3`) and Chlouba 2023 (actual TOP illumination), honestly giving `0.0% ± 0.0%` on monolithic bulk Si in the tight vertical aperture due to bulk-Si upward vertical diffraction ($\alpha_{y,I} = -0.1356$ on Shiloh `N_DBR = 3`) and downward traveling-wave flux ($\alpha_{y,I} = +1.1501$ on Chlouba TOP).
3. **Replaced the unsupported `700 nm` pillars with TWO genuinely fabricable, physically supported straight-pillar architectures (plus retuned Architectures 2 and 3, all with full physical supports included in $\varepsilon(x,y,z)$ and zero hand-zeroed dipoles):**
   - **Architecture 1A — Wafer-Bonded Symmetric SOI `750 nm` Straight Single-Etch Dual Si Pillars on Top & Bottom `800 nm` $\mathrm{SiO}_2$ Posts + $\mathrm{SiO}_2$ Wafers (Dual-Sided LATERAL; Peralta-2013-style $\mathrm{SiO}_2$ wafer bonding):**
     - Settled ($12.4\text{ nm}$ $\pm$ grid unc): $|e_0|/E_L = 0.3457$, $\eta_y = -0.0796 \pm 0.0017$, $\chi_x = -0.0222 \pm 0.0007$, $\alpha_{y,I} = 0.0000 \pm 0.0000$ (by physical top/bottom mirror symmetry), 6D Full3D acceptance $(151.15 \pm 10.82)\times 10^{-5}$ (`103.9x` Hyp-1, `6.99x` Ell), Niedermayer 2020 Full3D accelerating transport **`35.4% ± 0.3% (grid) ± 1.0% (MC)`** (`Sep = 36.0% ± 0.2% ± 1.0%`, `M11x = +0.60, M11y = -1.18`).
     - Fabrication asymmetry tolerance check (`1A_sym750_as20`, bottom `800 nm` vs top `820 nm` post mismatch, $20.0\text{ nm}$ grid): $\alpha_{y,I} = +0.0006$, Full3D transport **`35.2% ± 1.0%`** (`Sep = 35.0% ± 1.0%`).
   - **Architecture 1B — Monolithic Single-Wafer Backside-Etched `50 nm` $\mathrm{SiO}_2$ Membrane + Unstripped `80 nm` $\mathrm{SiO}_2$ Hard-Mask Cap on Straight `700 nm` Dual Si Pillars (Dual-Sided LATERAL; zero wafer bonding, single lithography mask):**
     - Settled ($12.4\text{ nm}$ $\pm$ grid unc): $y^* = -16.8\text{ nm}$, $|e_0|/E_L = 0.2271$, $\eta_y = -0.0581 \pm 0.0013$, $\chi_x = -0.0488 \pm 0.0010$, $\alpha_{y,I} = +0.0088 \pm 0.0002$ (retained in full-field tracking, never zeroed), 6D Full3D acceptance $(176.58 \pm 13.16)\times 10^{-5}$ (`121.4x` Hyp-1, `8.16x` Ell), Niedermayer 2020 Full3D transport **`33.3% ± 0.4% (grid) ± 0.9% (MC)`** (`Sep = 34.6% ± 0.3% ± 1.0%`, `M11x = -0.51, M11y = +0.42`).
     - Zero-cap tolerance check (`1B_mem50c0_nz31`, bare $50\text{ nm}$ $\mathrm{SiO}_2$ membrane with hard-mask cap stripped, $20.0\text{ nm}$ grid): $\alpha_{y,I} = +0.0115$, Full3D transport **`27.9% ± 0.9%`** (`Sep = 29.6% ± 0.9%`).

---

## Request 2: True Multi-Grid Refinement Until Dipole, Curvature & Transport Settle, With Remaining Uncertainties

> *"The stated O(Delta^2) grid convergence and the nulled dipole of the C-bow design are not supported: your table shows alpha_yI changing sign between grids and the 3-layer chi_x moving from -0.041 to -0.033, and rerunning the C-bow case at about 15.1 nm instead of 24.8 nm gave alpha_yI = -0.0087 (not +0.0004) and lowered transport from 31.3% to 11.8% full-field (41.5% to 17.2% separable), so please refine each headline structure until the dipole, curvature and transport values settle and quote them with the remaining uncertainty."*

### Actions Taken
1. **Diagnosed and eliminated the numerical causes of Round 1's grid jitter and sign flips:**
   - Round 1 snapped the vertical multipole evaluation origin to the nearest integer Yee grid index `iy` (causing random $\pm\Delta/2$ position jumps up to $\pm 12.4\text{ nm}$ and $\pm 0.005$ jumps in $\alpha_{y,I}$) and used coarse 3-point subpixeling that aliased planar DBR/layer heights and sub-grid $z$-offsets ($15\text{ nm}$ C-bow, $25\text{ nm}$ 3-layer).
   - Replaced both in `verify.py` with: (i) **analytic $y$-overlap** for all planar layers/DBRs/membranes/3-layer step boundaries and **analytic periodic $z$-chord overlap** for elliptical pillar cross-sections (`make_eps_3d`), and (ii) **continuous sub-grid peak finding $y^*$** (5-point quartic fit + 2 Newton refinements on the modified-Helmholtz multipole fit until $|\tilde{\alpha}_{y,R}(y^*)| < 10^{-6}$, `extract_continuous_metrics`).
2. **Honestly reproduced Round 1's fine-grid degradation in `verify.py` Section 4C & Section 6:**
   - Round 1's C-bow ($y_v = 357\text{ nm}$) at $\Delta = 15.1\text{ nm}$ (`3_cbow357_nz41`) gives $\alpha_{y,I} = -0.0066$ and `15.3% ± 0.7%` Full3D (`23.0% ± 0.8%` Sep), confirming the reviewer's finding (`-0.0087` / `11.8%` Full3D with integer `iy` grid snapping).
   - Round 1's symmetric 3-layer (`+25, 0, +25 nm`) at $\Delta = 15.1\text{ nm}$ (`2_3lay_sym_nz41`) gives $\chi_x = -0.03527, \alpha_{y,I} = -0.0050$, and `14.2% ± 0.7%` Full3D (`18.4% ± 0.8%` Sep), down from Round 1's coarse-grid `20.1%`.
3. **Retuned Architectures 2 and 3 at converged resolution and executed a LIVE 4-grid refinement study ($\Delta = 24.8 \to 20.0 \to 15.1 \to 12.4\text{ nm}$) inside `verify.py` Section 4B for ALL FOUR headline architectures:**
   - Verified monotonic $\mathcal{O}(\Delta^2)$ decay of the 4th-order modified-Helmholtz PDE residual $h_{\mathrm{res}}$ across all four grids (`1.1–1.2e-2 -> 7.3–7.7e-3 -> 4.1–4.4e-3 -> 2.8–2.9e-3`, enforced by `assert`) and consistent sign of $\alpha_{y,I}$ across all 4 grids for every headline structure.
   - **Arch 2 upgraded to asymmetric 3-layer offset `(+23, 0, +27 nm)` (`layer_dz = 25 nm, layer_dz_asym = +2 nm`):** settles at $12.4\text{ nm}$ to $\eta_y = -0.1341 \pm 0.0035$, $\chi_x = -0.0337 \pm 0.0029$, $\alpha_{y,I} = +0.0028 \pm 0.0032$, Full3D transport **`26.0% ± 0.6% (grid) ± 0.9% (MC)`** (with separable grid swing honestly reported as `23.6% ± 5.6% (grid) ± 0.8% (MC)`).
   - **Arch 3 retuned to vertex $y_v = 352\text{ nm}$:** settles at $12.4\text{ nm}$ to $\eta_y = -0.1547 \pm 0.0007$, $\chi_x = -0.0348 \pm 0.0028$, $\alpha_{y,I} = +0.0009 \pm 0.0009$ (sequence across 4 grids: `+0.00290 -> +0.00076 -> +0.00005 -> +0.00092`, never flipping sign), Full3D transport **`38.3% ± 0.9% (grid) ± 1.0% (MC)`** (`Sep = 39.2% ± 0.3% ± 1.0%`). Also explicitly quantified the $+1\text{ nm}$ vertex sensitivity (`y_v = 353 nm`, $20.0\text{ nm}$ grid: $\alpha_{y,I} = -0.0006$, `36.0% ± 1.0%` Full3D; $|\partial\alpha_{y,I}/\partial y_v| \approx 0.0013\text{ nm}^{-1}$, highlighting its tight $\pm 2\text{–}3\text{ nm}$ fabrication tolerance relative to Architectures 1A/1B).
   - Quoted every settled headline dipole, curvature, and transport figure in `SOLUTION.md` and `CHANGES.md` at $\Delta = 12.4\text{ nm}$ together with conservative remaining grid uncertainty $\sigma_{\mathrm{grid}} = \max(|v_{12.4} - v_{15.1}|, |v_{15.1} - v_{20.0}|)$ and binomial MC standard error $\sigma_{\mathrm{MC}}$ ($N = 2{,}500$).

---

## Request 3: Withdraw Invalid Propagating-Wave Lateral DBR Bounds and Derive Evanescent-Field Theory Including Relative Phase

> *"The extension of Theorem 2 to single-sided lateral DBR chips by axis exchange does not follow, because Eq. (16) uses propagating waves exp(+-iku), which require negative curvature along that axis, while the lateral field has eta_x of about +1 and is evanescent; your own result |alpha_xI| = 1.79 with no reflector also exceeds the value of about 1.0 that the formula gives at zero reflectivity, so please withdraw the lateral bounds (42.11% and 65.22%) or derive them for the evanescent field, including the relative phase of the two sides."*

### Actions Taken
1. **Withdrew the invalid propagating-wave lateral bounds (`42.11%` and `65.22%`) and restricted Theorem 2A strictly to propagating axes ($\eta_y < 0$, top-pumped vertical stacks only):**
   - Removed the axis-exchange claim from Theorem 2 (now **Theorem 2A**, strictly $\eta_y < 0$: $R_{\min}(\text{wall}) = 94.93\%$, $R_{\min}(50\%) = 97.43\%$ at $\eta_y = -0.1545$; $81.92\% / 90.51\%$ at $\eta_y = -0.4457$).
2. **Derived and numerically verified Theorem 2B (Exact Evanescent-Channel Two-Wall Dipole, Relative-Phase & Lossless Symmetric 2-Port Lateral-DBR Scattering Theory for $\eta_x = \kappa_x^2 > 0$):**
   - **Exact two-wall identity** (Eqs. 22–24 of `SOLUTION.md`): for $(\partial_{\tilde{x}}^2 - \kappa_x^2)f = 0$ on $[-\tilde{a}_x, +\tilde{a}_x]$ with wall ratio $\rho = A_R/A_L = |\rho|e^{i\Delta\phi}$:
     $$\tilde{\alpha}_x(0) = \kappa_x\coth(\kappa_x\tilde{a}_x)\,\frac{\rho - 1}{\rho + 1}, \quad \tilde{\alpha}_{x,R} = \kappa_x\coth(\kappa_x\tilde{a}_x)\,\frac{|\rho|^2 - 1}{|\rho|^2 + 2|\rho|\cos\Delta\phi + 1}, \quad \tilde{\alpha}_{x,I} = \kappa_x\coth(\kappa_x\tilde{a}_x)\,\frac{2|\rho|\sin\Delta\phi}{|\rho|^2 + 2|\rho|\cos\Delta\phi + 1}.$$
   - **Explains $|\tilde{\alpha}_{x,I}^{(0)}| > 1$ with no reflector:** $\coth(\kappa_x\tilde{a}_x) = 1.2586 > 1$ AND one-way propagation phase lag across the two Si pillar rows yields $\Delta\phi = -94.0^\circ$ ($\cos\Delta\phi < 0$, $|\rho| = 0.836$), giving $\tilde{\alpha}_{x,I}^{(0)} = -1.6681$ (2D-slice FDTD) and $-1.7986$ (3D bulk-Si FDTD).
   - **Exact closed orbit with simultaneous $(\tilde{\alpha}_{x,R}, \tilde{\alpha}_{x,I})$** (Eq. 26): $\tilde{x}_{\mathrm{co}}(0) = -\tilde{\alpha}_{x,R}/\eta_x - \frac{12\,\tilde{\alpha}_{x,I}\cot\varphi_0}{\eta_x^2\theta_0^2(1+3f_d)}\mathcal{F}_{\mathrm{co}}(\theta_x; f_d)$, verified in `verify.py` Section 3B[1] against inhomogeneous $2\times 2$ transfer matrices to `0.00e+00–1.78e-15`.
   - **Dual-sided lateral relative-phase tolerance** ($|\rho| = 1$, $\eta_x = 1, \tilde{a}_x = 1.0836, \theta_0 = 1.30$): $|\Delta\phi|_{\max}(\text{wall}) = 19.63^\circ$, $|\Delta\phi|_{\max}(50\%) = 9.89^\circ$.
   - **Exact lossless symmetric 2-port lateral-DBR scattering law** (Eqs. 29–34): $\tilde{\alpha}_x(r_D) = \tilde{\alpha}_x^{(0)}\frac{1 - r_D S_e}{1 - r_D S_o}$ and $\tilde{\alpha}_{x,I}(r_D) = \tilde{\alpha}_{x,I}^{(0)}\frac{1 - |r_D|^2}{1 - 2|r_D|\cos(\phi_D + \theta_o) + |r_D|^2}$, verified live against 2D-slice Maxwell FDTD across 9 configurations ($N_{\mathrm{DBR}} \in \{0,1,2,3\}$, gaps $250\text{–}950\text{ nm}$; `|r_p|^2 + |t_p|^2 = 0.999985`, `arg(t_p/r_p) = -90.01 deg`, `phase_chk = -180.00 deg`), including the odd-mode Fabry–Pérot pole at `gap = 450 nm` where $\tilde{\alpha}_{x,R} = +39.5660$ crashes the beam into the wall even at $R_D = 99.76\%$.
   - **New derived evanescent lateral-DBR reflectivity bounds** (replacing withdrawn `42.11% / 65.22%`):
     - Phase-optimized floor ($\phi_D + \theta_o = \pi$): **$R_{D,\min}(\text{wall}) = 59.14\%$**, **$R_{D,\min}(50\%) = 76.99\%$**.
     - Amplitude-balanced symmetric tuning ($\phi_D + \theta_e = 0$, $\tilde{\alpha}_{x,R}\to 0$): **$R_{D,\min}(\text{wall}) = 60.12\%$**, **$R_{D,\min}(50\%) = 77.62\%$**.

---

## Before (Round 1) vs. After (Round 2) Summary Comparison Table

| Quantity / Architecture / Bound | Before (Revision Round 1 — Coarse $24.8\text{ nm}$ / Old Claims) | After (Revision Round 2 — Settled $12.4\text{ nm}$ $\pm$ Unc. / Derived Evanescent Theory) |
|---|---|---|
| Straight `700 nm` unsupported free pillars | Claimed buildable: $\chi_x=-0.0448, \alpha_{y,I}=0$, `43.6%` Full3D | **Withdrawn** as a buildable claim; negative control with bottom `800 nm` $\mathrm{SiO}_2$ posts + substrate confirms $\alpha_{y,I}=-0.0980$, **`0.0% ± 0.0%`** Full3D |
| **Arch 1A:** Wafer-bonded sym `750 nm` SOI posts + wafers *(new)* | Not modeled | Settled ($12.4\text{ nm}$): $\eta_y=-0.0796\pm 0.0017$, $\chi_x=-0.0222\pm 0.0007$, $\alpha_{y,I}=0.0000\pm 0.0000$, **`35.4% ± 0.3% (grid) ± 1.0% (MC)`** Full3D (`103.9x` Hyp-1); `20 nm` post asym: **`35.2% ± 1.0%`** |
| **Arch 1B:** Monolithic `50 nm` $\mathrm{SiO}_2$ mem + `80 nm` cap `700 nm` *(new)* | Not modeled | Settled ($12.4\text{ nm}$): $\eta_y=-0.0581\pm 0.0013$, $\chi_x=-0.0488\pm 0.0010$, $\alpha_{y,I}=+0.0088\pm 0.0002$, **`33.3% ± 0.4% (grid) ± 0.9% (MC)`** Full3D (`121.4x` Hyp-1); bare `50 nm` mem (`t_cap=0`): **`27.9% ± 0.9%`** |
| **Arch 2:** Planar 3-layer `440 nm` SOI on bottom `800 nm` posts | Sym `(+25,0,+25 nm)` at $24.8\text{ nm}$: $\chi_x=-0.0398, \alpha_{y,I}=-0.0047$, `20.1%` Full3D (drops to `14.2% ± 0.7%` at $15.1\text{ nm}$) | Retuned asym `(+23,0,+27 nm)`, settled ($12.4\text{ nm}$): $\eta_y=-0.1341\pm 0.0035$, $\chi_x=-0.0337\pm 0.0029$, $\alpha_{y,I}=+0.0028\pm 0.0032$, **`26.0% ± 0.6% (grid) ± 0.9% (MC)`** Full3D (`Sep = 23.6% ± 5.6% ± 0.8%`, `55.1x` Hyp-1) |
| **Arch 3:** Top 3-pair DBR + C-bow `600 nm` | $y_v=357\text{ nm}$ at $24.8\text{ nm}$: $\alpha_{y,I}=+0.0004$, `31.3%` Full3D (drops to $\alpha_{y,I}=-0.0066$, `15.3% ± 0.7%` at $15.1\text{ nm}$) | Retuned $y_v=352\text{ nm}$, settled ($12.4\text{ nm}$): $\eta_y=-0.1547\pm 0.0007$, $\chi_x=-0.0348\pm 0.0028$, $\alpha_{y,I}=+0.0009\pm 0.0009$, **`38.3% ± 0.9% (grid) ± 1.0% (MC)`** Full3D (`Sep = 39.2% ± 0.3% ± 1.0%`, `40.9x` Hyp-1); `+1 nm` tol (`353 nm`): `36.0% ± 1.0%` |
| Lateral-DBR benchmark (`N_DBR = 3` on bulk Si) | Misattributed to Chlouba 2023; hand-zeroed `[Lat-only]` `45.2%` | Correctly attributed to **Shiloh 2021 / Yousefi 2019**; hand-zeroed `45.2%` **withdrawn**; Full3D only: **`0.0% ± 0.0%`** ($\alpha_{x,I}=-0.0046$, $\alpha_{y,I}=-0.1356$) |
| Chlouba 2023 (*Nature* 622) illumination | Modeled as lateral + DBR | Corrected to actual **single-beam TOP illumination** ($h=2.0\,\mu\text{m}$, elliptic $240\times 225\text{ nm}$, no lateral DBR): $\alpha_{x,I}=0, \alpha_{y,I}=+1.1501$, **`0.0% ± 0.0%`** Full3D |
| Single-sided lateral DBR reflectivity bound ($\eta_x > 0$) | Invalid propagating axis-exchange: `42.11%` (wall) / `65.22%` (50%) | **Withdrawn**; replaced by **Theorem 2B** (evanescent 2-port scattering): **`59.14% / 76.99%`** (phase-optimized $\delta_o=\pi$) and **`60.12% / 77.62%`** (amplitude-balanced $\delta_e=0$), plus dual-sided phase tolerance $\lvert\Delta\phi\rvert_{\max} = 19.63^\circ / 9.89^\circ$ and odd-mode Fabry–Pérot pole (`gap=450 nm`) |

---

## Additional Audit Improvements & Prior Round Note
- **Primary-source illumination correction:** Opening Chlouba et al. (*Nature* 622, 476–480, 2023) and Shiloh et al. (*Nature* 597, 498–502, 2021, `arXiv:2107.02222`) verbatim showed that Yousefi (2019) and Shiloh (2021) used single-sided lateral illumination + etched in-plane lateral DBR ($h = 3.0\,\mu\text{m}$), whereas Chlouba (2023) switched to single-beam top illumination ($h = 2.0\,\mu\text{m}$, no lateral DBR). Both geometries are now modeled distinctly in `verify.py` and tabulated accurately in `SOLUTION.md`.
- **Verification suite runtime & hygiene:** `verify.py` runs 39 live 3D FDTD simulations (including the 4-grid convergence study across all 4 headline architectures) plus 9 live 2D-slice FDTD scattering runs and all 6D relativistic symplectic tracking benchmarks standalone from `/tmp` under `python3 -I -W error` in **`97.2 s`** (default) and **`98.2 s`** (`OPENBLAS_CORETYPE=Nehalem`), both exit code `0` with zero warnings (stdlib + `numpy` + `scipy` only, zero network calls; cache-friendly 2-buffer 3D Yee FDTD + contiguous 1D-ravel periodic $z$-differences + parallelized 2D scattering & Section 6 tracking + cgroup-aware worker cap up to 16; all 39 3D-FDTD runs, all 4-grid tables, all 4 headline 6D acceptances, and all 41 Section 6 transport rows match identically across both BLAS kernels, with only $10^{-15}$ transfer-matrix rounding diffs and a 1-particle MC boundary shift on non-headline free `220 nm` `[Sep]` `7.25 -> 7.18` vs `±0.67` SE).
- **Public-copy synchronization:** Added a cleanly synchronized `README.md` matching `SOLUTION.md` verbatim (plus `## Reproduce` and `## Provenance` sections) and the drop-in updated GitHub Issue `#11686` metadata below replacing all stale Round-0/1 title and body fields.
- **Note on Revision Round 1 (`<!-- pc-intake:revision-1 -->`):** All Round 1 improvements remain intact — the 2D gapless slab remains permanently retired, all four published illumination families are solved in 3D vector Maxwell FDTD, Broaddus 2024 DLA70/DLA100 widths remain corrected to $420 / 400\text{ nm}$, and postulated analytical reference fields (`5A`) remain strictly separated from realizable supported 3D-Maxwell devices (`5B`).

---

## Drop-In Updated GitHub Issue #11686 Metadata

Below are self-contained, intake-sized replacement fields for Physics Commons Issue `#11686` (strictly within the GitHub form limits of `1500` / `2500` / `3500` characters so nothing truncates mid-sentence), removing all stale Round-0/1 text and withdrawn numbers (`43.6%`, `45.2%`, `42.11%`, `65.22%`, `15.8%`, `34.2%`, `53.2%–63.8%`, and the Round-1 Chlouba lateral-DBR misattribution). Full derivations, 4-grid tables, and complete 12-entry bibliography live in `SOLUTION.md` and `README.md`.

### Updated Issue Title

`[PC-1962] Solution: Four Maxwell-Floquet theorems and grid-converged 3D-Maxwell supported architectures for 3D optical confinement in alternating-phase-focusing dielectric laser accelerators`

### `### Which open part does this address?`

Problem **PC-001962** (García de Abajo et al., *ACS Photonics* 2025, `arXiv:2503.14678`, Sec. 15.3.2, p. 47) asks whether a **fabricated** dielectric laser accelerator (DLA) can use its optical fields to keep a subrelativistic input beam confined in **both** transverse coordinates throughout an accelerating section, with experimental evidence of optical restoring action in each transverse direction.

- **What remains open (experimental construction):** Physical nanofabrication of a 3D-confining DLA chip (e.g. Architectures 1A, 1B, 2, or 3) and laboratory SEM/TEM measurement of simultaneous $(x,y)$ optical restoring action with net acceleration remain open and cannot be completed in silico.
- **Open theoretical, electromagnetic, and design-physics parts resolved here:** Prior 3D APF designs (Niedermayer *PRL* 2020; *PRApplied* 2021) assumed real-curvature standing waves ($\chi=0, \alpha_{y,I}=0$) without general complex-harmonic stability ceilings, evanescent vs. propagating single-sided DBR bounds, or nonlinear 3D dynamic-aperture laws. We prove Theorems 1, 2A, 2B, and 3, solve 3D vector Maxwell FDTD on mechanically supported dual-pillar + substrate/membrane/DBR geometries under each benchmark's verified stated illumination (correcting Shiloh 2021 vs. Chlouba 2023), establish live 4-grid convergence ($\Delta = 24.8 \to 12.4\text{ nm}$) for four fabricable architectures (`26.0%–38.3%` Full3D transport), and specify experimental restoring-action signatures.

### `### Earlier submissions this builds on`

Earlier issues: `#9642` (`not-accepted`; analytical 1D/2D APF bounds without a 3D Maxwell solve of fabricable structures) and Revision Rounds 0–1 of this issue `#11686`.

- **Niedermayer et al. (*PRL* 2020; *PRApplied* 2021):** Analyzed real-curvature ($\chi=0$) 220 nm SOI lateral dual-pillar designs and noted $\eta_y \approx -0.44$ weakens confinement. We extend Floquet stability to complex harmonics ($\chi \neq 0$, Theorem 1), derive the $S_{\mathrm{saddle}}$/6D acceptance scaling (Theorem 3), and show in 3D FDTD that realistic 220 nm SOI with bottom posts/substrate suffers bulk vertical dipole drift (`1.8% ± 0.3%` Full3D), whereas supported Arch 1A/1B/2/3 raise Full3D transport to **`26.0%–38.3%`** (`40.9–121.4x` Hyp-1 6D acceptance).
- **Broaddus et al. (*PRApplied* 2024, `arXiv:2402.07855`):** Demonstrated 1D lateral APF on monolithic bulk-Si dual pillars ($h=2\,\mu\text{m}$, $420/400\text{ nm}$ widths) without vertical confinement. 3D FDTD reproduces their vertical dipole loss ($\alpha_{y,I}=-0.1753/-0.1235$, `0.0%` in tight vertical aperture) and shows Arch 1A/1B/2/3 restore simultaneous $(x,y)$ confinement.
- **Yousefi et al. (*Opt. Lett.* 2019), Shiloh et al. (*Nature* 2021, `arXiv:2107.02222`), Chlouba et al. (*Nature* 2023):** Corrected primary-source illumination attribution: Yousefi/Shiloh used single-sided lateral illumination + etched in-plane lateral DBR ($h=3\,\mu\text{m}$), whereas Chlouba switched to single-beam top illumination ($h=2\,\mu\text{m}$, no lateral DBR). Withdrew Round 1's hand-zeroed `45.2%` lateral-DBR figure; full-field 3D FDTD gives `0.0%` in tight vertical aperture on both bulk-Si chips, and **Theorem 2B** derives the true evanescent 2-port lateral-DBR reflectivity bounds (`59.14% / 76.99%` phase-optimized, `60.12% / 77.62%` amplitude-balanced, plus the `gap=450 nm` odd-mode Fabry–Pérot pole) replacing the withdrawn propagating bounds (`42.11% / 65.22%`).
- **Round 1 $\to$ Round 2 retractions:** Withdrew unsupported free `700 nm` pillars (`43.6%`; adding bottom `800 nm` $\mathrm{SiO}_2$ posts + substrate yields $\alpha_{y,I}=-0.0980$, `0.0%`), hand-zeroed `45.2%`, and invalid lateral propagating bounds (`42.11% / 65.22%`); replaced coarse-grid Arch 2/3 estimates with live 4-grid converged ($\Delta=12.4\text{ nm}$) supported designs and uncertainties.

### `### Result`

We prove four Maxwell–Floquet theorems and validate four fabricable, mechanically supported 3D-Maxwell silicon DLA architectures via live 4-grid Yee FDTD convergence ($\Delta = 24.8 \to 12.4\text{ nm}$) and 6D relativistic symplectic tracking (`verify.py`, 39 live 3D FDTD + 9 live 2D FDTD runs, `97.2 s`, exit `0`, zero warnings):

1. **Theorem 1 (Complex-Harmonic Asymmetric 3D APF Stability):** Exact ceilings $\theta_0^2 \le \theta_{\max}^2(f_d)/(1+3f_d)$ ($\theta_{\max}(0)=1.875104$) and asymmetric window $\chi \in [\chi_{\min}^-, \chi_{\max}^+]$ showing $\chi_x < 0$ stabilizes the weak vertical axis ($-0.25647 \le \chi \le 0$ at $\eta_y=0$).
2. **Theorem 2A (Propagating Vertical DBR Bound, strictly $\eta_y < 0$):** Top-pumped vertical stacks require $R_{\min}(\text{wall}) = 94.93\%$ ($97.43\%$ for $50\%$ aperture) at $\eta_y = -0.1545$ ($81.92\% / 90.51\%$ at $\eta_y = -0.4457$).
3. **Theorem 2B (Evanescent Lateral Dipole, Relative Phase & 2-Port DBR Scattering, $\eta_x > 0$):** Exact two-wall dipole $\tilde{\alpha}_x(0) = \kappa_x\coth(\kappa_x\tilde{a}_x)(\rho-1)/(\rho+1)$ explains bare $|\tilde{\alpha}_{x,I}^{(0)}| = 1.67\text{–}1.80 > 1$, yields dual-sided phase tolerance $|\Delta\phi|_{\max} = 19.63^\circ / 9.89^\circ$, and derives the lossless symmetric 2-port DBR law $\tilde{\alpha}_x(r_D) = \tilde{\alpha}_x^{(0)}(1-r_D S_e)/(1-r_D S_o)$ (verified across 9 live 2D-FDTD runs including the `gap = 450 nm` odd-mode pole $\tilde{\alpha}_{x,R} = +39.57$), yielding **$R_{D,\min} = 59.14\% / 76.99\%$** (phase-optimized $\delta_o=\pi$) and **$60.12\% / 77.62\%$** (amplitude-balanced $\delta_e=0$).
4. **Theorem 3 (Nonlinear 3D Saddle-Ridge & 6D Acceptance Law):** Analytical saddle-barrier collapse for hyperbolic $\eta_y < 0$ explains the `40.9–121.4x` Full3D 6D acceptance gain over postulated $\eta_y=-1$ SOI.
5. **Four Fabricable Supported 3D-Maxwell Architectures (Settled $\Delta = 12.4\text{ nm}$ $\pm$ grid $\pm$ MC unc.; Niedermayer 2020 Full3D accelerating transport $16.75\to 70.8\text{ keV}$, zero hand-zeroed dipoles):**
   - **Arch 1A (Wafer-bonded sym `750 nm` SOI on top & bottom `800 nm` $\mathrm{SiO}_2$ posts + wafers):** $\eta_y=-0.0796\pm 0.0017$, $\chi_x=-0.0222\pm 0.0007$, $\alpha_{y,I}=0.0000\pm 0.0000$, Full3D **`35.4% ± 0.3% ± 1.0%`** (`103.9x` Hyp-1; `20 nm` post asym: `35.2% ± 1.0%`).
   - **Arch 1B (Monolithic `50 nm` $\mathrm{SiO}_2$ bottom membrane + `80 nm` cap on `700 nm` pillars, $223\text{ nm}$ clearance):** $\eta_y=-0.0581\pm 0.0013$, $\chi_x=-0.0488\pm 0.0010$, $\alpha_{y,I}=+0.0088\pm 0.0002$, Full3D **`33.3% ± 0.4% ± 0.9%`** (`121.4x` Hyp-1; bare `50 nm` mem: `27.9% ± 0.9%`).
   - **Arch 2 (Planar asym 3-layer `440 nm` SOI `(+23,0,+27 nm)` on bottom `800 nm` posts + substrate):** $\eta_y=-0.1341\pm 0.0035$, $\chi_x=-0.0337\pm 0.0029$, $\alpha_{y,I}=+0.0028\pm 0.0032$, Full3D **`26.0% ± 0.6% ± 0.9%`** (`Sep = 23.6% ± 5.6% ± 0.8%`, `55.1x` Hyp-1).
   - **Arch 3 (Top-pumped 3-pair DBR + C-bow $y_v=352\text{ nm}$):** $\eta_y=-0.1547\pm 0.0007$, $\chi_x=-0.0348\pm 0.0028$, $\alpha_{y,I}=+0.0009\pm 0.0009$, Full3D **`38.3% ± 0.9% ± 1.0%`** (`40.9x` Hyp-1; `+1 nm` tol `353 nm`: `36.0% ± 1.0%`).
   - **Negative controls & published chips (Full3D):** Unsupported free `700 nm` withdrawn (`+800 nm` bottom posts: $\alpha_{y,I}=-0.0980$, `0.0%`); Shiloh 2021 `N_DBR=3` (`0.0%`), Chlouba 2023 TOP (`0.0%`), Broaddus 2024 (`0.0%`), Niedermayer 2020 Full SOI (`1.8% ± 0.3%`).

### `### Claim`

partial result

### `### Sources used`

See the complete verified 12-entry `## Sources` bibliography in `SOLUTION.md` (and `README.md`).
