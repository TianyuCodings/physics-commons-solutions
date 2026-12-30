# Revision 2 Changes — PC-000084 (GitHub Issue #11406)

This document records how both numbered reviewer requests from Revision 2 (`<!-- pc-intake:revision-2 -->`) on Issue #11406 were addressed in the revised `SOLUTION.md`, `README.md`, `verify.py`, and staged offline data files (`hr24_458_clusters.csv`, `hr24_priority_ages.csv`).

---

## Updated Issue Title for Issue #11406

- **Previous Issue #11406 title (obsolete):**
  `[PC-84] Solution: Break-mass-age trend of arXiv:2603.23594 is reproduced without IMF variation by a universal Chabrier IMF on 458 HR24 clusters (Lamers+05 disruption)`
- **Updated Issue #11406 title (synced to Revision 2 `SOLUTION.md` and `README.md`):**
  `[PC-84] Solution: Audit of arXiv:2603.23594 on 458 HR24 clusters — break-mass invariance, tidal timescales, and limits of the GAM correlation test`

---

## Reviewer Request 1 — Sync `PC-000084/README.md` with revised `SOLUTION.md` and update the issue title

> *"1. Please update PC-000084/README.md to match the revised SOLUTION.md: it is still the earlier text, with the four independent refutations, the claims of overturning the paper and restoring a universal IMF, the CMB-cooling rate test, the withdrawn 3.5% to 98.4% present-day fractions and the Lamers et al. (2005) headline value of +0.462. Please also update the issue title, which still cites Lamers+05 disruption although the revision says it is not needed."*

### Changes made
- **Replaced `PC-000084/README.md` completely** so its entire body matches the revised Revision 2 `SOLUTION.md` 1-for-1 (plus the `# PC-84` header, explicit updated issue title, and `## Reproduce` instructions).
- **Removed every obsolete Revision 0 claim and number** from `README.md` (and confirmed absence in `SOLUTION.md`):
  - Deleted *"four independent refutations"*, *"overturning"*, *"restoring a universal IMF"*, and *"reproduction of the entire signal"*.
  - Deleted the withdrawn CMB-cooling rate test (former Part 6 / §6, `77.3x`, `32.1x`, Planck 2018 / Steinhardt+20 entries).
  - Deleted the withdrawn uncalibrated present-day Eq. (7) fractions (`3.5%` to `98.4%`) and replaced with the reconstructed initial-condition onset and amplitude tables.
  - Deleted the obsolete Lamers et al. (2005) headline value (`+0.462`) and updated the proposed issue title above so it no longer cites `Lamers+05 disruption` or overclaims full reproduction without IMF variation.

---

## Reviewer Request 2 — Forward-model count goodness-of-fit ($\chi^2_\nu$), $G < 18$ cut / faint-end completeness tests, and narrowed conclusion

> *"2. The statement that this dataset and break-mass pipeline cannot distinguish a universal curved IMF from variation rests on matching a correlation coefficient, but the forward model does not describe the counts: using the functions in verify.py with one normalisation per cluster, we find a median reduced chi-square of about 4.7 to 5.3 over the 458 clusters (about 1.5 when only bins with median G < 18 are kept). Please either include faint-end completeness (or apply the same magnitude limit to data and model) and show that the model then reproduces the counts, passing sample and break masses as well as the correlation, or narrow the conclusion to say only that the GAM correlation coefficient by itself does not discriminate, and state this misfit."*

### What we tested and found (reproduced in `verify.py` Part 5D and documented in `SOLUTION.md` §6)

1. **Exact confirmation of the reviewer's reduced $\chi^2_\nu$ diagnostic (one MLE normalization $\sum E_k = \sum O_k$ per cluster, $\mathrm{dof} = n - 1$, $N = 458$):**
   - **All bins (median $\mathrm{dof} = 14$):** Median reduced Pearson $\chi^2_\nu$ is **`5.27`** (`Chab05_single + NoDepl`, IQR `[3.36, 8.74]`, only `5.2%` $< 2$; Poisson deviance `5.71`), **`4.75`** (`Chab05_single + W0=5`, HR24, IQR `[3.04, 8.05]`, `8.1%` $< 2$; priority ages `4.62`; `4.28` on the 104 real-passing clusters), **`4.70`** (`Chab05_single + W0=7`, IQR `[2.94, 8.10]`), **`4.26`** (`Chab05_system + W0=5`), **`5.81`** (`Maschberger13_L3 + W0=5`), and **`6.24`** (`Kroupa01 + W0=5`), compared with **`1.18`** (`1.15` passing) for a free 4-parameter broken power law.
   - **Bins with median $G < 18.0$ (median $\mathrm{dof} = 10$):** Median reduced Pearson $\chi^2_\nu$ drops to **`1.54`** (`NoDepl`), **`1.46`** (`W0=5`, HR24, IQR `[1.00, 2.47]`, `65.1%` $< 2$; priority ages `1.55`), **`1.54`** (`W0=7`), **`1.52`** (`Chab05_system`), **`1.57`** (`MaschL3`), and **`1.61`** (`Kroupa01`), compared with **`1.07`** (`0.89` passing) for a free 4-parameter broken power law.
   - **Cause of the unattenuated all-bin misfit and residual $G < 18$ misfit:** Anchoring `Chab05_single + W0=5` at $G < 17$ shows $O/E = 1.03$ on $G \in [14, 17)$ plunging to $0.96, 0.88, 0.69, 0.55, 0.35, 0.23, 0.17$ across $G = 17.0 \to 21.0$ (collapsing across nearby $d<700\,\mathrm{pc}$ and distant $d\ge 1200\,\mathrm{pc}$ clusters when plotted against $G - G_{p95}$). Even at $G < 18.0$, $\chi^2_\nu$ correlates strongly with star count $N_\star(G<18)$ ($\rho = +0.474$, $p = 4.35 \times 10^{-27}$; quartiles `1.16`, `1.14`, `1.66`, `2.72`, or `1.17 -> 1.92` on the clean plateau $12 \le G < \min(18, G_{p95}-1.5)$, overall median `1.38`), while uncorrelated with age ($\rho = +0.002$), distance ($\rho = +0.037$), or $A_V$ ($\rho = -0.020$)—diagnosing genuine non-Poisson fractional shape mismatch in rich clusters.

2. **Four-metric generative test (Counts $\chi^2_\nu$, Passing Sample $N$/overlap/Jaccard/selectivity, Break Masses $m_b$ & $-\alpha_1$, and GAM $\rho$) against the Real-vs-Real Poisson self-benchmark (`model_rate` 40-trial MC):**

| Regime & Model (40-trial `model_rate` MC) | Age | Med. $\chi^2_\nu$ | DET $N$ ($\Delta(-\alpha_1)$, $\Delta m_b$) | MC $N$ (Overlap, Jaccard, Sel.) | MC med. $m_b$ (KS $p$) | Pair $m_b$ RMS ($\rho$) | MC GAM $\rho$ [5–95%] |
|---|---|---:|---|---|---|---|---|
| **REAL-vs-REAL self-bench (`ALL`, $N=104$)** | HR24 / Prio | — | `104` (`-a1=+0.35`, `mb=0.584`) | `92.0` (`59.0/104`, `0.43`, `5.87x`) | `0.608` (`0.80`) | `0.035` (`+0.993`) | `+0.336` / `+0.316` |
| `ALL` Chab05_s + $W_0=5$ (No completeness) | HR24 / Prio | `4.75 / 4.62` | `66 / 68` (`-1.70/-1.68`, `+0.071/+0.074`) | `107.0 / 102.0` (`32.0/29.0`, `0.18/0.16`, `1.45x/1.35x`) | `0.635 / 0.646` (`0.097/0.099`) | `0.198 / 0.197` (`+0.525/+0.640`) | `+0.356` / `+0.425` |
| `ALL` Chab05_s + $W_0=5$ + global $S(G)$ | HR24 / Prio | `1.83 / 1.88` | `132 / 128` (`+0.27`, `-0.092`) | `121.0 / 117.0` (`41.0/39.0`, `0.22/0.21`, `1.68x/1.65x`) | `0.667 / 0.672` (`0.073/0.057`) | `0.121 / 0.125` (`+0.884/+0.892`) | `+0.444` / `+0.424` |
| `ALL` Chab05_s + $W_0=5$ + $S(G-G_{p95})$ | HR24 / Prio | `1.63 / 1.65` | `62 / 59` (`+1.05`, `-0.152`) | `78.5 / 73.0` (`30.5/28.0`, `0.20/0.19`, `2.08x`) | `0.573 / 0.579` (`0.30/0.45`) | `0.108 / 0.124` (`+0.849/+0.839`) | `+0.491` / `+0.413` |
| `ALL` Kroupa01 + $W_0=5$ + global $S(G)$ | HR24 / Prio | `1.97 / 2.01` | `163 / 161` (`+0.14`, `-0.098`) | `142.0` (`49.0/48.0`, `0.25/0.24`, `1.82x/1.74x`) | `0.532 / 0.542` (`0.31/0.40`) | `0.137 / 0.129` (`+0.893/+0.897`) | `+0.452` / `+0.413` |
| `ALL` Chab05_s + $W_0=5$ + Per-cl $(G_{50,c},w_c)$ | HR24 / Prio | `1.41 / 1.43` | `69 / 62` (`+0.33`, `-0.090/-0.097`) | `79.5 / 76.0` (`37.5/34.5`, `0.25/0.24`, `2.96x/2.82x`) | `0.669 / 0.682` (`0.25/0.16`) | `0.095 / 0.093` (`+0.897/+0.920`) | `+0.340` / `+0.274` |
| **REAL-vs-REAL self-bench (`G<18`, $N=83$)** | HR24 / Prio | — | `83` (`-a1=-0.40`, `mb=0.820`) | `67.0` (`42.0/83`, `0.38`, `7.28x`) | `0.818` (`0.83`) | `0.033` (`+0.994`) | `+0.129` / `+0.135` |
| `G<18` Chab05_s + $W_0=5$ (No completeness) | HR24 / Prio | `1.46 / 1.55` | **`9 / 11`** (`-1.12`, `+0.114/+0.118`) | **`45.0 / 43.0`** (`15.0/15.0`, `0.13/0.14`, `2.26x/2.46x`) | `0.811 / 0.826` (`0.36/0.54`) | `0.127 / 0.111` (`+0.863/+0.910`) | `+0.291` / `+0.488` |
| `G<18` Chab05_s + `NoDepl` (No completeness) | HR24 / Prio | `1.54` | **`11`** (`-1.17`, `+0.106`) | **`48.5`** (`17.0/83`, `0.15`, `2.48x`) | `0.798` (`0.31`) | `0.112` (`+0.918`) | `+0.083` / `+0.142` |

3. **Conclusion narrowed strictly to match the evidence:**
   - Because **neither** a consistent bright cut ($G < 18.0$, which misses half the passing sample and retains $\Delta(-\alpha_1) = -1.12$, $3.4$–$3.8\times$ noise-floor $m_b$ RMS, and $N_\star$-scaling $\chi^2_\nu$) **nor** parametric faint-end completeness ($S(G)$, $S(G-G_{p95})$, or per-cluster $(G_{50,c}, w_c)$, which still show $\chi^2_\nu = 1.41$–$1.88$, mismatched passing counts/overlaps, and $2.7$–$3.6\times$ elevated cluster-by-cluster $m_b$ RMS, up to $3.9\times$ for `Kroupa + S(G)`) simultaneously reproduces counts, passing sample, break masses, and GAM correlation, we replaced the broader Rev. 1 phrasing (*"this dataset and break-mass pipeline cannot distinguish..."*) throughout `SOLUTION.md` and `README.md` with the explicitly narrowed statement that **the GAM-corrected break-mass–age correlation coefficient by itself does not discriminate**, while explicitly reporting the unattenuated count misfit ($\chi^2_\nu = 4.62$–$5.27$) and all $G < 18$ / faint-end completeness diagnostics.
   - We also note the bonus finding that once global faint-end completeness $S(G)$ is included, even a sharp-cornered universal Kroupa (2001) IMF produces $\rho_{\rm GAM} = +0.452$ (HR24) / $+0.413$ (priority), showing that the Kroupa-vs-Chabrier contrast applies only to idealized unattenuated counts.
   - Optimized `fit_bpl` in `verify.py` (exact bounded Brent refinement matching SciPy to $10^{-9}$), set single-thread BLAS defaults (`OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`), and computed the baseline Part 5D.4 $\chi^2_\nu$ dynamically, so the full expanded verification suite including Part 5D completes in **~105 s** (`exit 0`, zero network, Python 3 + stdlib + `numpy` + `scipy` only).
   - Completed a final number-for-number, definition, and bibliographic/DOI audit across `SOLUTION.md`, `README.md`, `CHANGES.md`, and `verify.py` (fixing table rounding in §6, clarifying populated-bin $\mathrm{dof}$ and $1/\sqrt{O_k}$ vs $1/\sqrt{E_k}$ deterministic weights, correcting Peretto et al. 2020 publication year and Li et al. 2023 Nature title, adding verified journal/DOI metadata for Hennebelle & Grudić 2024, Wang et al. 2025, Chabrier 2005, and Bate 2025, and adding the cited Gieles et al. 2010 reference).
