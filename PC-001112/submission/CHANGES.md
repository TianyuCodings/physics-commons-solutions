# Changes Addressing Reviewer Requests on Issue #11638

## Request 1: Cell-Presentation Invariance, Verification Assertions, and Table Regeneration

### Root Causes Diagnosed in Previous `crystal_physics.py`
Running a 150-crystal invariance audit on the previous `crystal_physics.py` reproduced the reviewer's exact findings:
- **GdPt2Ge rotation error:** $4.68 \times 10^{-5}$ (caused by `cKDTree.query(..., k=18)` slicing through an equidistant neighbor shell under different floating-point rounding).
- **150-crystal audit (`>1e-9` on `Psi0_core`):** `rot` $46/150$ ($30.7\%$), `tr` $48/150$ ($32.0\%$), `skew` $49/150$ ($32.7\%$), `sup211` $43/150$ ($28.7\%$), with $\max|\Delta\Psi_{0,\text{core}}| = 0.2877 = \ln(4/3)$.
- **Six distinct bugs identified and fixed:**
  1. **Fixed-$k$ shell slicing:** `k_q = 18` for bond orders / Einstein tensor $K_i$ / cleavage bonds and `ds[:16]` for Hoppe ECoN sliced equidistant symmetry shells arbitrarily. *Fix:* Adaptive complete Euclidean-ball neighbor search guaranteeing every atom's 12-neighbor raw shell, 12-neighbor reduced shell, $2.5 d_{\min}$ Hoppe shell, and $C^2$ quintic-smoothstep finite-support bond cutoffs lie strictly inside the periodic ball (removing the silent `reps <= 6` cap).
  2. **Species tie-break in `rho_min`:** `rho_min_list[i] = rho[0]` indexed the first raw-distance neighbor rather than $\min_j \rho_{ij}$, jumping by up to $0.095$ on equidistant mixed-species shells (e.g., `mp-1187038`, `mp-2863`). *Fix:* True $\min_j \rho_{ij}$ over the complete ball.
  3. **Discontinuous `pdd_tagged` rounding and mixed-species $K=12$ truncation:** `np.lexsort((nbr_Z, np.round(ds, 3)))` jumped whenever a distance crossed `.xxx5` Å, splitting orbits and shifting $\ln\bar{m}$ by $\ln(4/3) = 0.2877$. *Fix:* Replaced by continuous, tie-free species-resolved sorted distances $\mathbf{d}_i^{(s)}$ (clamped continuously at crystal-invariant $r_{\text{sym}}$) intersected with the thermal graph $E_{\text{th}}$, so $0 \le I_{\text{split}}^{\text{th}} \le I_{\text{split}}$ now holds mathematically without clamping.
  4. **Non-exact primitive-cell basis and first-atom merging:** `reduce_to_primitive` tested raw `df - np.round(df)` before lattice reduction, formed $L_{\text{prim}}$ from noisy raw translations ($L L_{\text{prim}}^{-1} \notin \mathbb{Z}^{3\times 3}$, causing origin-shift wrap errors on DFT-relaxed cells like `mp-1175271`), and kept the first site index. *Fix:* LLL ($\delta=0.99$) + greedy 3D Minkowski reduction tracking exact `int64` unimodular $U, U^{-1} \in GL(3,\mathbb{Z})$; exact rational subgroup $G \le (\frac{1}{m}\mathbb{Z}/\mathbb{Z})^3$ verified via 27-shift minimum-image distances; exact $3\times 3$ integer Hermite Normal Form ($T = L_{\text{red}} L_{\text{prim}}^{-1} \in \mathbb{Z}^{3\times 3}$); and permutation/shift-invariant circular (Fréchet) mean orbit merging.
  5. **Basis-dependent cleavage directions and hard bond cutoffs:** `compute_cleavage_surface_energy` searched a basis-dependent `[-2, 2]^3` box, truncated `cand[:13]` through tied reciprocal shells, used hard bond cutoffs (`w_bo > 0.03`, `ds <= 1.45 r_sum + 0.4`), and had wrap ambiguity near $t=0,1$. *Fix:* Exact Cauchy–Schwarz reciprocal-sphere enumeration $\|\mathbf{G}\| \le 1.25\,G_{(13)}$, $C^2$-smooth radial facet weighting $f_c(\|\mathbf{G}\|; 0.95 G_{(13)}, 1.25 G_{(13)})$, $C^2$-smooth cleavage bond weights, and exact planar-cut evaluation at all distinct inter-atomic gap midpoints on $S^1 = \mathbb{R}/\mathbb{Z}$.
  6. **Large-cell primitive inconsistency:** `verify.py` previously toggled `do_primitive=(len(Z) <= 160)`; now `do_primitive=True` is applied uniformly across all $130{,}418$ crystals (max $N = 140$).

### Verification After Fix & Full Table Regeneration
- **Regenerated `data/mp_benchmark_130418.npz`** directly from upstream Zenodo `24925791` (`mp.parquet`, exact 1-to-1 match on all $130{,}418$ valid crystals, $0$ `None`/`NaN`/`Inf`).
- **Upgraded `verify.py` Suite 1** to test all 150 audit crystals individually under `rot`, `tr`, `skew`, and `sup211`, plus `GdPt2Ge` under 7 transformations (including improper reflection, non-diagonal supercell, and atom permutation) and all 5 analytical identities (including Einstein tensor trace and unclamped thermal coarsening).
- **Invariance results (old vs. new):**
  - `GdPt2Ge` max error across all 38 invariants: old `4.68e-5` (rot, failed `verify.py` assertion on Python 3.10) $\to$ new **`4.62e-14`** across all 7 transformations (`rot=3.20e-14`, `refl=4.62e-14`, `trans=1.42e-14`, `GL(3,Z)=2.84e-14`, `2x1x1=1.42e-14`, `non-diag sup=2.84e-14`, `perm=7.11e-15`).
  - 150-crystal audit (`>1e-9` count on 18 stored features & $\Psi_{0,\text{core}}/\Psi_{0,\text{full}}/\Psi_{0,\text{loc}}$): old `43–49/150 (28.7–32.7%)`, max `0.2877` $\to$ new **`0/150 (0.0%)`** on all 4 transformations (`max|d_feat| <= 2.84e-14`, `max|d_Psi0| <= 7.55e-15`).
  - 500-crystal live audit vs regenerated table (Suite 2): old `10/500` mismatched by up to `0.05` on rerun $\to$ new **`0/500`**, `max|live - table| = 0.00e+00` (and `0/673` jumps $>10^{-10}$, max rel diff `3.66e-12` under $10^{-14}$ synthetic coordinate/lattice noise).
  - Additional 2,000-crystal random MP stress test: `0/2,000` failures $>10^{-9}$.
- **`verify.py` completes with all assertions enabled** under `python3 -W error` in `63.8 s` (exit 0), CWD-independent.
- **Exactness wording calibrated:** Replaced loose "exact invariance" claims with machine-precision invariance bounds and explicitly noted that discrete orbit-clustering thresholds ($\delta_{\text{prim}} = 0.01\text{ \AA}$, $\varepsilon_{\text{sym}} = 0.02\text{ \AA}$, $\varepsilon_{\text{th}} = 0.08$) remain step functions near a threshold.

---

## Request 2: Calibrating 'Markedly Better than $-E_{\text{hull}}$' and Removing False 'Blind' Claims

1. **Removed all false "blind" / "100% blind" claims** from `SOLUTION.md` and `verify.py`:
   - Materials Project ($N = 130{,}418$) is explicitly described as the development dataset evaluated via 5-fold chemsys-grouped CV, 80-element LOEO CV, and chronological ICSD deposition-order splits (noting that while $\Psi_0$ has no fitted numerical weights, its functional form and descriptors were selected on MP).
   - Hamlin et al. (Nov 2026, $N = 34$) is explicitly described as an external transfer evaluation with zero weights fitted on Hamlin, disclosing that Hamlin outcomes were inspected during development prior to the final write-up.
2. **Restricted comparative claims strictly to what the data show** (explicitly foregrounded in `## Result`, `## Claim`, and `## Comparison with known results`):
   - Explicitly stated where structure-only $\Psi_0$ **ties or trails** $-E_{\text{hull}}$: Full MP overall tie ($\Psi_{0,\text{core}}$ `0.7546` vs `0.7484`, $p = 0.25$; $\Psi_{0,\text{full}}$ `0.7530`, $p = 0.37$), worse within space group (`W-SG`: `0.6351` / `0.6467` / `0.6444` vs `0.7048`), worse on same-composition polymorph pairs (`63.29%` / `65.02%` vs `71.42%` / `72.09%`), and trailing signed DFT hull depth on Hamlin (`Psi0_core` `0.5962`, `Psi0_full` `0.6827`, `Psi0_loc` `0.7163` vs `-hull_rest_meV` `0.8221`).
   - Clearly separated regimes where structure-only $\Psi_0$ **clearly outperforms** $-E_{\text{hull}}$: On-Hull (`0.6878` vs `0.5000`), Gray Zone (`0.7669` vs `0.6834`, $+0.0835$), Metastable $>0.10\text{ eV/atom}$ (`0.7423` vs `0.4624`, $+0.2799$), and Clean Prospective ICSD $q = 0.8$ (`0.7812` vs `0.7024`, $+0.0788$).
   - Accurately bounded combined $\Psi_0 + E_{\text{hull}}$ gains: $\approx +0.06$ AUROC overall (`0.8101` / `0.8111` vs `0.7484`), modest `+2.45` / `+2.94 pp` on same-composition polymorph pairs (`73.87%` / `75.04%` vs `71.42%` / `72.09%`), and modest point gains on Hamlin $N = 34$ (`0.8413` / `0.8510` vs `0.8221`, explicitly reporting paired stratified bootstrap 95% CIs spanning zero: `[-0.043, +0.091]` and `[-0.024, +0.096]`).
3. **Additional documentation and citation fixes:**
   - Reconciled every formula in `## Derivation` line-by-line against `crystal_physics.py` and `verify.py` (fixing prior prose/code discrepancies in $w_{ij}$, $c_{\text{strain}}$, $d_{\text{cage}}$, $d_{\text{ECoN}}$, $h_2(f_A)$, $\alpha_{\text{Wolf}} = 0.25\text{ \AA}^{-1}$, $R_c = 7.5\text{ \AA}$, and $\hat{\gamma}_W$).
   - Corrected three arXiv titles (`2510.19251v2`, `2411.12011`, `2407.07016`) and the full Hamlin (`2611.09671v2`) author list, and removed unopened source #13 (`2605.27162`).

---

## Summary of Old vs. New Benchmark Numbers

| Metric | Old (Non-Invariant Table) | New (Invariant Regenerated Table) |
|---|---|---|
| `GdPt2Ge` max rot error (38 features) | `4.68e-5` (rerun fail) | **`3.20e-14`** (`<= 4.62e-14` all 7 transforms) |
| 150-crystal audit `>1e-9` (`rot`/`tr`/`skew`/`sup`) | `28.7%–32.7%`, max `0.2877` | **`0/150 (0.0%)`**, max `7.55e-15` (`Psi0`) |
| 500-crystal live audit `max\|live - table\|` | `0.05` (10/500 on rerun) | **`0.00e+00`** (`0/500 > 1e-11`) |
| DFT Wulff Spearman $\rho$ ($N = 127$) | `0.8887` ($p = 3.62\times 10^{-44}$) | **`0.8894`** ($p = 2.51\times 10^{-44}$) |
| `LiTiOPO4` $\hat{\gamma}_{\min}(t)/\hat{\gamma}_{\min}(o)$ (DFT `0.7647`) | `0.8281` | **`0.8366`** |
| Full MP AUROC: `Psi0_core` / `Psi0_full` vs `-E_hull` (`0.7484`) | `0.7514` / `0.7487` ($p=0.58 / 0.96$) | **`0.7546` / `0.7530`** ($p=0.25 / 0.37$, ties) |
| Full MP AUROC: `Psi0_core+Eh` / `Psi0_full+Eh` | `0.8078` / `0.8066` | **`0.8101` / `0.8111`** ($+0.0617$ / $+0.0627$) |
| Full MP AUROC: `Phys-6` / `Phys-6+Eh` (5-fold CS CV) | `0.7646` / `0.8178` | **`0.7680` / `0.8199`** |
| Within-SG (`W-SG`): `Psi0_core` / `Psi0_full` / `Psi0_full+Eh` vs `-E_hull` (`0.7048`) | `0.6358` / `0.6423` / `0.7310` | **`0.6351` / `0.6467` / `0.7343`** (`Local-6+Eh`: `0.7415`) |
| On-Hull / Gray Zone / Metastable $>0.10$: `Psi0_full` | `0.6852` / `0.7571` / `0.7222` | **`0.6874` / `0.7654` / `0.7423`** |
| Clean Prosp. ICSD $q = 0.8$: `Psi0_full` / `Psi0_full+Eh` / `Phys-6+Eh` vs `-E_hull` (`0.7024`) | `0.7657` / `0.8099` / `0.8286` | **`0.7812` / `0.8230` / `0.8317`** |
| Polymorph FormAcc (A / C): `Psi0_core` vs `-E_hull` (`71.42%` / `72.09%`) | `63.15%` / `64.84%` | **`63.29%` / `65.02%`** |
| Polymorph FormAcc (A / C): `Psi0_core+Eh` / `Phys-10+Eh` | `73.76%` / `74.81%`; `75.37%` / `76.57%` | **`73.87%` / `75.04%`; `75.33%` / `76.54%`** |
| Hamlin 34 (All34 / vsDisord): `Psi0_full` / `Psi0_loc` vs hull depth (`0.8221` / `0.8750`) | `0.6635/0.7750` / `0.7308/0.8500` | **`0.6827/0.7250` / `0.7163/0.8250`** |
| Hamlin 34: `hull_depth/25 + Psi0_full` / `+ Psi0_loc` | `0.8413/0.9125` / `0.8558/0.9375` | **`0.8413/0.9000` / `0.8510/0.9250`** |
| Hamlin 3 DFT-discrepant polymorph battles | `3/3` | **`3/3`** |
