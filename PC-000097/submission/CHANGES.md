# Revision Changelog for PC-000097 (Issue #11488)

This revision addresses both numbered reviewer requests on GitHub issue `#11488` and incorporates additional literature-audit corrections identified while re-verifying every primary source and numerical claim. All revised numbers are reproduced and asserted by the updated `verify.py` (runtime `92.3 s`, exit code `0`, stdlib + `numpy` + `scipy` only, zero network).

---

## Response to Reviewer Request 1: Consistent-Centring Geometric Inflation & High-Resolution Baseline MC

> **Reviewer Request 1:** Recompute the "110-230x geometric inflation" with one centring convention for both the baseline and the MW-radii probability, and correct the title, the Result section and SOLUTION.md to match. The quoted ratios divide centroid-subtracted values (1.09%, 2.33%) by the host-centred equal-radius value (0.01%). An independent run with 4 million baseline draws gives about 35x (full sky) to 74x (|b| >= 19.5 deg) centroid-subtracted and about 80x to 200x host-centred, so please also use enough draws to resolve the roughly 0.007-0.03% baseline.

### What changed
1. **Eliminated mixed-centring ratios everywhere:** Replaced the previous `"110-230x"` headline across the document title (`# Position-Conditioned Inference of Satellite Planes: Consistent-Centring Geometric Inflation (35–75× Centroid-Subtracted, 80–201× Host-Centred), ...`), `## Result`, `## Which open part`, `## Derivation` (Theorem 1B), `## Verification` (new Table 1), and `## Comparison with known results`.
2. **Resolved the baseline with $10^7$ draws and all other configurations with $4\times 10^6$ draws:** Implemented an exact vectorized closed-form $3\times 3$ symmetric eigensolver (`eigvals_sym3x3_fast`, validated against `np.linalg.eigvalsh` on $10{,}000$ random matrices to $\max|\Delta(c/a)| = 2.66\times 10^{-15}$) and computed $M_{\rm c} = M - N\bar{\mathbf{x}}\bar{\mathbf{x}}^T$ simultaneously in chunks of $4\times 10^5$ draws, raising MC sample size by $27\text{--}67\times$ over the previous $1.5\times 10^5$ draws while keeping full script runtime at `92.3 s`.
3. **Reported BOTH single-centring conventions with $\pm 1\sigma$ standard errors and 95% Wilson CIs:**

| Quantity ($N=11$, $c/a \le 0.183$) | Previous submission ($1.5\times 10^5$ draws) | Revised submission ($10^7$ baseline / $4\times 10^6$ others) |
|---|---|---|
| Equal radii, full sky — **host-centred** | `0.01%` (under-resolved) | **`0.0069 ± 0.0003%`** (`687 / 10,000,000`; 95% CI `[0.0064, 0.0074]%`) |
| Equal radii, full sky — **centroid-subtracted** | `0.04%` (under-resolved) | **`0.0307 ± 0.0006%`** (`3,066 / 10,000,000`; 95% CI `[0.0296, 0.0318]%`) |
| MW $r_{\rm GC}$, full sky — **centroid-subtracted** | `1.09%` (divided by host `0.01%` $\to$ `110x`) | **`1.0798 ± 0.0052%`** (**`35.2 ± 0.7×`** vs. centroid baseline) |
| MW $r_{\rm GC}$, $|b| \ge 12^\circ$ — **centroid-subtracted** | `1.52%` | **`1.5022 ± 0.0061%`** (**`49.0 ± 0.9×`** vs. centroid baseline) |
| MW $r_{\rm GC}$, $|b| \ge 19.5^\circ$ — **centroid-subtracted** | `2.33%` (divided by host `0.01%` $\to$ `230x`) | **`2.2990 ± 0.0075%`** (**`75.0 ± 1.4×`** vs. centroid baseline) |
| MW $r_{\rm GC}$, full sky — **host-centred** | `0.57%` | **`0.5522 ± 0.0037%`** (**`80.4 ± 3.1×`** vs. host baseline) |
| MW $r_{\rm GC}$, $|b| \ge 12^\circ$ — **host-centred** | `0.82%` | **`0.8312 ± 0.0045%`** (**`121.0 ± 4.7×`** vs. host baseline) |
| MW $r_{\rm GC}$, $|b| \ge 19.5^\circ$ — **host-centred** | `1.36%` | **`1.3816 ± 0.0058%`** (**`201.1 ± 7.7×`** vs. host baseline) |
| Pure ZoA ($|b|\ge 12^\circ, 19.5^\circ$), equal radii | `0.03%` / `0.11%` ($19.5^\circ$ only) | Host: `0.0125%` (`1.8×`), `0.0287%` (`4.2×`); Centroid: `0.0513%` (`1.7×`), `0.0991%` (`3.2×`) |

- Also explicitly quantified the centroid-subtraction factor alone ($4.46\times$ for equal radii vs. $1.96\times$ for MW radii) and observed MW axis ratios under Sawala et al. (2023) Table A1 ($c/a_{\rm cen} = 0.1830$, $c/a_{\rm host} = 0.1822$). Both single-centring inflation ranges (**35–75× centroid-subtracted**, **80–201× host-centred**) agree closely with the reviewer's independent 4M-draw check (`~35–74×` and `~80–200×`).

---

## Response to Reviewer Request 2: Ensemble-Mean Inertia-Tensor Axis Ratio vs. Finite-$N$ Sample Mean $\langle c/a \rangle$

> **Reviewer Request 2:** Please relabel or replace the statement that obscuration biases the "isotropic mean axis ratio" to 0.836 (12 deg) and 0.733 (19.5 deg). These are axis ratios of the ensemble-mean inertia tensor, as Theorem 1C says, not the mean c/a of 11-satellite samples, which in an equal-radius, host-centred check goes from about 0.60 unmasked to 0.57 and 0.53.

### What changed
1. **Relabeled precisely throughout `SOLUTION.md` and `verify.py`:** Removed the phrase `"isotropic mean axis ratio"` everywhere. Explicitly defined and labeled $\operatorname{ar}(\mathbb{E}[M]) \equiv \sqrt{\lambda_{\min}(\mathbb{E}[M])/\lambda_{\max}(\mathbb{E}[M])} = \sqrt{(2-s-s^2)/[2(1+s+s^2)]}$ ($1.000$ unmasked, $0.8360$ at $12^\circ$, $0.7334$ at $19.5^\circ$) as the **axis ratio of the ensemble-mean inertia tensor** (proving in Theorem 1C that it holds identically for both $\mathbb{E}[M]$ and $\mathbb{E}[M_{\rm c}] = \frac{N-1}{N}\mathbb{E}[M]$ for any fixed $\{r_i\}$, and equals the $N \to \infty$ asymptotic limit of $c/a$).
2. **Directly verified both quantities in `verify.py` and reported all finite-$N=11$ sample means $\langle c/a \rangle$ in `SOLUTION.md` (Table 1):**
   - Verified empirically that the axis ratios of the MC-averaged tensors $\mathbb{E}[M]$ and $\mathbb{E}[M_{\rm c}]$ match $1.0000$, $0.8360$, and $0.7334$ to $<0.0004$.
   - Computed and reported the finite-$N=11$ **sample mean $\langle c/a \rangle$** (and sample median) alongside $\operatorname{ar}(\mathbb{E}[M])$ for every combination of radial profile, centring, and Galactic-plane mask:
     - **Equal radii, host-centred:** $\langle c/a \rangle = 0.597$ (unmasked) $\to 0.573$ ($12^\circ$) $\to 0.530$ ($19.5^\circ$) — matching the reviewer's independent check (`0.60 -> 0.57 -> 0.53`).
     - **Equal radii, centroid-subtracted:** $\langle c/a \rangle = 0.566 \to 0.545 \to 0.508$.
     - **MW 11 $r_{\rm GC}$, host-centred:** $\langle c/a \rangle = 0.395 \to 0.385 \to 0.365$.
     - **MW 11 $r_{\rm GC}$, centroid-subtracted:** $\langle c/a \rangle = 0.386 \to 0.375 \to 0.356$.
   - Also added $P(|b_{\rm normal}| < 15^\circ)$ for **both** host-centred and centroid-subtracted conventions in `verify.py` and Table 1 (previously only centroid-subtracted was printed).

---

## Additional Self-Audit Corrections & Improvements

1. **Corrected Sawala et al. (2023) Gini coefficient definition in Theorem 1D:** Direct inspection of Sawala et al. (2023, `arXiv:2205.02860`, Eq. 3) revealed that their *Gini coefficient of inertia* is computed on squared radii $r_i^2$ with normalization $1/(N-1)$, giving $G_{\rm inertia} = 0.6560$ for the 11 classical MW satellites (not the linear-radius Gini $G_r = 0.3449$ computed in the previous submission). We updated `verify.py` (`gini_inertia`), Theorem 1D, and Table 2 to use Sawala et al.'s exact Eq. (3) $G_{\rm inertia} = 0.6560$, proved the exact step-basis identity $G_{\rm inertia}(e^{(k)}) = (k-1)/(N-1)$ and closed-form feasible range $N_{\rm eff} \in [2.074, 4.965]$ at fixed $G_{\rm inertia} = 0.6560$, and demonstrated non-sufficiency with $10^6$ MC draws per constructed profile (reusing the $4\times 10^6$-draw MW baseline to eliminate the old $1.09\%$ vs. $1.04\%$ cross-table noise):
   - Fixed $G_{\rm inertia} = 0.6560$: $p_{\rm cen} \in [1.080\%, 9.347\%]$ ($8.7\times$), $p_{\rm host} \in [0.552\%, 8.228\%]$ ($14.9\times$).
   - Fixed $N_{\rm eff} = 4.174$: $p_{\rm cen} \in [0.271\%, 13.949\%]$ ($51\times$), $p_{\rm host} \in [0.069\%, 13.052\%]$ ($190\times$).
   - Fixed **both** $(G_{\rm inertia}, N_{\rm eff}) = (0.6560, 4.174)$ simultaneously: $p_{\rm cen} = 4.039\%$ ($3.7\times$ MW), $p_{\rm host} = 3.571\%$ ($6.5\times$ MW).
2. **Metadata, citation, and precision hygiene:**
   - Corrected the second author of Casetti-Dinescu et al. (2024, `arXiv:2409.08252`) from `Hansen, C. K.` to `Pawlowski, M. S.` after verifying all 24 cited arXiv entries directly.
   - Updated the GitHub status of earlier PC-97 submission `#10517` from `needs-review` to `needs-changes` (and noted zero accepted PC-97 submissions to date).
   - Tightened Section 3 top-4 vs. bottom-4 astrometry target-ranking ratios to match the exact unrounded floating-point ratios printed by `verify.py` (`7.3×` mutual information, `11.9×` KL falsification power, vs. previous `7.4×` and `12.0×` computed from rounded displayed sums).
   - Added explicit verification prints and `assert` statements in `verify.py` for Pisces's 3D perspective flip ($+13.6 \to -46.0\,\mathrm{km\,s^{-1}}$), the Savino+22 $z_i$ sign flips of And XII/XIII/XXVI, MC standard errors on look-elsewhere $p_{\rm LEE}$, and all key Section 1–3 numerical claims.
