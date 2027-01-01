# Changes Addressing Reviewer Requests on Issue #15178 (PC-008593)

This revision directly addresses all three reviewer points raised on [issue #15178](https://github.com/OpenRSI-Foundation/physics-commons/issues/15178), updates `verify.py` to compute and assert every revised claim deterministically within cgroup resource limits (capped at 3 worker processes, zero warnings under `python3 -W error`, cold wall-clock runtime `95.6 s`, peak RSS `208 MiB`), and removes all stale, overstated, or imprecise claims across `SOLUTION.md`.

---

## Request 1: Nesting-order dependence of the 80.4% $p(\lambda)$ vs. $f_{\mathrm{occ}}$ likelihood contrast

- **Reviewer request:** Restate Result 1's claim that 80.4% of the ETG–LTG contrast lies in $p(\lambda)$ rather than $f_{\mathrm{occ}}$, since $M_2$ (separate $f_{\mathrm{occ}}$, shared $p(\lambda)$) already gives $14.94$ of $30.43$ so adding $p(\lambda)$ after $f_{\mathrm{occ}}$ contributes $\sim 51\%$ rather than $80\%$; report both nesting orders (or an order-independent decomposition) and draw only the conclusion supported by both.
- **Old claim (`SOLUTION.md` Result 1, Verification, Comparison with known results):**
  - Stated unqualifiedly *"80.4% of the overall ETG–LTG likelihood contrast lies in $p(\lambda)$ rather than $f_{\mathrm{occ}}(M_\star)$"* (and in Comparison: *"proving that 80.4% of the $3.9\sigma$ morphological likelihood difference is in $p(\lambda)$ rather than $f_{\mathrm{occ}}$"*), reporting only Order 1 ($M_0 \to M_1$: $24.48 / 30.43 = 80.4\%$).
- **New statement & exact numbers (`SOLUTION.md` Result 1, Derivation Sec. 1, Verification, Comparison; `verify.py` Sec. 3):**
  - Added a complete nested-model table (`M0, M1, M2, M3, M5, M4`) with $k$, $\ln\mathcal{L}$, AIC, and BIC, explicitly reporting **both nesting orders** of total $2\Delta\ln\mathcal{L}(M_0 \to M_3) = 30.43$ (7 dof, $p = 7.93 \times 10^{-5}$):
    - **Order 1 ($p(\lambda)$ first):** $M_0 \to M_1 = 24.48$ (**80.4%**, 4 dof, $p = 6.41 \times 10^{-5}$); $M_1 \to M_3 = 5.95$ (**19.6%**, 3 dof, $p = 0.1141$).
    - **Order 2 ($f_{\mathrm{occ}}$ first):** $M_0 \to M_2 = 14.94$ (**49.1%**, 3 dof, $p = 0.0019$); $M_2 \to M_3 = 15.49$ (**50.9%**, 4 dof, $p = 0.0038$).
  - Added **two exact order-independent decompositions** (derived in Derivation Sec. 1 and asserted to $< 10^{-9}$ in `verify.py`):
    - **Unique vs. confounded deviance:** unique $p(\lambda) = 15.49$ (**50.9%**), unique $f_{\mathrm{occ}} = 5.95$ (**19.6%**), shared/confounded $= 8.99$ (**29.5%**).
    - **Shapley (order-averaged) shares:** $p(\lambda) = 19.98$ (**65.7%**), $f_{\mathrm{occ}} = 10.44$ (**34.3%**).
  - Reported AIC and BIC for all models (`M1` beats `M2` on both AIC $1764.10$ vs. $1771.64$ and BIC $1823.29$ vs. $1825.45$; `M5` achieves the lowest AIC overall at $1762.72$, with `M5 -> M4` $= 2.09$, $p = 0.5538$; `M0` has the lowest BIC at $1818.24$ under the $k\ln 1606$ penalty).
  - Drew strictly the conclusion supported by **both** nesting orders: separate $p(\lambda)$ is strongly required regardless of order ($p = 6.41 \times 10^{-5}$ alone; $p = 0.0038$ even after freeing $f_{\mathrm{occ}}$), whereas separate $f_{\mathrm{occ}}$ is not statistically required once $p(\lambda)$ is allowed to vary ($p = 0.1141$ without $f_{\mathrm{cap}}$; $p = 0.5538$ with $f_{\mathrm{cap}}$).
  - Replaced the old `verify.py` assertion `frac_plam > 0.75` with assertions checking both orders, the Shapley and unique/confounded identities, `p(M2->M3) < 0.01`, `p(M1->M3) > 0.05`, and AIC ordering.

---

## Request 2: Parametric 95% upper bounds at $\log M_\star = 8.0$ (Models C & D) and Derivation Sec. 5 conflict with $+0.018$ (`G20-det`, section `[8a]`)

- **Reviewer request:** Correct Result 3's claim that Models C, D, and E give a 95% upper bound on `LTG − ETG` below $+0.35$ ($+0.39$ under stress tests), given `verify_output.txt` shows $+0.54$ (C) and $+0.70$ (D) at $\log M_\star = 8.0$; also correct Derivation Sec. 5 where $\Delta < 0$ at $M_{\min} = 10^4\,M_\odot$ under both relations conflicts with $+0.018$ at $\log M_\star = 8.0$ (`G20-det`, section `[8a]`).
- **Old claims (`SOLUTION.md` Result 3, Result 4, Derivation Sec. 5):**
  - Result 3 lumped nonparametric and parametric Models `C, D, E` together, claiming *"95% upper bound $< +0.35$ in Fiducial, $< +0.39$ even under Strong-Astro or Extreme `V2`."*
  - Result 4 omitted $\log M_\star = 8.0$ from the `[8a]` list, and Derivation Sec. 5 stated *"keeping $\Delta f_{\mathrm{occ}}(M_\star; M_{\mathrm{BH}} > 10^4\,M_\odot) < 0$ across both `G20-lim` and `G20-det`."*
- **New statements & exact numbers (`SOLUTION.md` Result 3 [Tables 3a–3b], Result 4, Derivation Sec. 5, Verification; `verify.py` Secs. 6–8):**
  - Added **Table 3b** reporting complete parametric Richards MCMC posteriors (medians, 68% CIs, **95% CIs**, and $P(L>E)$) for Models `C`, `D`, and `E` at every mass $\log M_\star \in \{8.0, 8.5, 9.0, 9.5, 10.0\}$, clearly separating them from nonparametric binned bounds (Table 3a):
    - **Parametric Model `C` 95% upper bounds:** **`+0.539`** at $\log M_\star = 8.0$ (median $+0.023$, $P = 0.531$), **`+0.431`** at $8.5$ (median $-0.104$), `+0.224` at $9.0$, `+0.095` at $9.5$, `+0.046` at $10.0$.
    - **Parametric Model `D` (Strong-Astro) 95% upper bounds:** **`+0.704`** at $\log M_\star = 8.0$ (median $+0.065$, $P = 0.571$), **`+0.545`** at $8.5$ (median $-0.053$), `+0.310` at $9.0$, `+0.134` at $9.5$, `+0.046` at $10.0$.
    - **Parametric Model `E` ($\beta \sim \mathcal{N}(0, 0.05^2)$) 95% upper bounds:** `+0.305` at $8.0$, `+0.187` at $8.5$, `+0.002` at $9.0$, `-0.003` at $9.5$, `+0.027` at $10.0$.
    - **Nonparametric binned models (Table 3a):** 95% upper bounds are $\le +0.350$ in Fiducial ($+0.350, +0.331, +0.088$), $\le +0.362$ in Nearby ($D \le 25\,\mathrm{Mpc}$), $\le +0.370$ in Extreme `V2`, and $\le +0.392$ in Strong-Astro (also correcting the previous `$< +0.39$` wording to report the exact $+0.392$ bound in $[9.0, 9.5)$!).
  - Corrected both **Result 4** and **Derivation Sec. 5** for $M_{\min} = 10^4\,M_\odot$ (`[8a]` and `[8b]`):
    - Explicitly reported all four masses ($8.0, 8.5, 9.0, 9.5$) for `[8a]`: negative medians at both ridge endpoints across $\log M_\star \in [8.5, 9.5]$ (`G20-lim`: $-0.218, -0.144, -0.121$; `G20-det`: $-0.069, -0.264, -0.359$), whereas at $\log M_\star = 8.0$, `G20-lim` gives $-0.159\;[-0.200, -0.068]$ while **`G20-det` ($\beta = 0$) gives a near-zero, slightly positive median $+0.018$ (68% $[-0.089, +0.070]$)**—explaining the physical reason (under the flatter `G20-det` slope $\beta_{\mathrm{BH}} = 0.98$, $\mu_{\mathrm{BH}}^{\mathrm{LTG,det}}(10^8) = 4.51 \approx \mu_{\mathrm{BH}}^{\mathrm{ETG}}(10^8) = 4.60$, giving nearly equal exceedance factors $0.803$ vs. $0.821$ times all-mass MLEs $0.259$ vs. $0.233$).
    - Also reported complete 95% CIs for all four masses in `[8b]` (Fiducial Model C $\times$ Greene et al. 2020), including `G20-det` at $8.0$ ($\Delta = -0.021$, 95% $[-0.642, +0.470]$, $P = 0.469$) and $8.5$ ($\Delta = -0.136$, 95% $[-0.684, +0.393]$, $P = 0.328$).
  - Added explicit assertions in `verify.py` Secs. 6, 7, and 8 verifying every quoted parametric/nonparametric 95% upper bound and verifying `[8a]` at $\log M_\star = 8.0$ (`G20-lim < -0.10`, `0 < G20-det < 0.05` bracketing zero).

---

## Request 3: Qualification of the `Sd–Im` deficit and inclusion of the `V3` well-centered log-rank test

- **Reviewer request:** Withdraw or qualify the statement that the `Sd–Im` deficit survives all bias corrections, since its 95% interval includes zero under Strong-Astro and Extreme `V2`, and report the `V3` well-centered log-rank test ($Z = 1.37, p = 0.17$) right next to the other stress tests.
- **Old claims (`SOLUTION.md` Result 3, Comparison with known results):**
  - Comparison with known results stated *"whereas the bulgeless `Sd–Im` deficit in $[8.0, 9.0)$ survives all bias corrections ($\Delta = -0.374$, $P = 0.025$ Fiducial; $-0.491$, $P = 0.019$ at $D \le 25\,\mathrm{Mpc}$)"*, omitting that `Strong-Astro` and `Extreme V2` 95% CIs include zero and omitting the `V3` well-centered log-rank test completely.
- **New statements & exact numbers (`SOLUTION.md` Result 3 [Table 3a & Table 3c], Which open part, Derivation Sec. 4, Verification, Comparison; `verify.py` Secs. 4 & 7):**
  - **Withdrew** the claim that the `Sd–Im` deficit survives all bias corrections.
  - Added **Table 3c** placing **all stratified log-rank stress tests (`V0`, `V0 mass+env`, `V1`, `V2`, `V3`, `V3-strict`, `V4`, `V5`)** side-by-side in both $[8.0, 9.5)$ and $[8.0, 9.0)$, prominently reporting:
    - **`V3` Well-centered ($\Delta\theta_{\mathrm{50MGC-NED}} \le 1.5''$ or unavailable):** `ETG − Sd–Im` **$Z = +1.37$ ($p = 0.1707$)** in $[8.0, 9.5)$ and **$Z = +1.19$ ($p = 0.2331$)** in $[8.0, 9.0)$ (and `V3-strict` excluding unavailable offsets: $Z = +1.39, p = 0.1646$ in $[8.0, 9.5)$; $Z = +1.22, p = 0.2206$ in $[8.0, 9.0)$).
    - Explained the exact sample-composition mechanism behind `V3`'s attenuation: restricting to well-centered galaxies removes $26.5\%$ of `Sd–Im` dwarfs in $[8.0, 9.5)$ ($275 \to 202$, $72/73$ excluded are non-detections: $d: 16 \to 15$; in $[8.0, 9.0)$, $199 \to 147$ with all $3$ detections retained) vs. only $5.4\%$ of ETGs ($239 \to 226$, $d: 26 \to 25$), simultaneously correcting astrometric loss and reducing statistical power.
    - Contrasted this candidly with `Strong-Astro` ($\Delta = -0.380$, 95% CI $[-0.768, +0.072]$, $P = 0.048$) and `Extreme V2` ($\Delta = -0.274$, 95% CI $[-0.726, +0.139]$, $P = 0.083$), explicitly stating that while medians stay negative everywhere and the Fiducial/Nearby 95% CIs exclude zero ($[-0.765, -0.001]$ and $[-0.835, -0.025]$), the `Sd–Im − ETG` deficit **does not retain 95% two-sided significance across all bias-correction stress tests**—whereas the internal late-type contrast `Sa–Sc − Sd–Im` in $[8.0, 9.0)$ remains statistically significant across every log-rank variant including `V3` ($Z = +3.10, p = 0.0019$).
  - Updated `verify.py` Secs. 4 and 7 to print and assert `V3` counts and log-rank statistics and to assert that `Strong-Astro` and `Extreme V2` 95% upper bounds for `Sd–Im − ETG` exceed zero while `Fiducial` and `Nearby` remain strictly negative.

---

## Additional Consistency & Technical Improvements

- **Resource safety & lossless acceleration (`verify.py`):** Removed `os.cpu_count()` (which returns 256 on the host), capped parallel workers at `3` with `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1`, and accelerated `verify.py` from `245.2 s` down to **`95.6 s`** (`2.56×` speedup, peak RSS `208 MiB`, **bit-for-bit identical stdout** across all 220 numerical output lines) via detections-first contiguous array ordering, preallocated per-process 1D/2D/3D scratch views, single-BLAS Chebyshev projections for $0.5/\Phi(\mu/(|\xi|\sigma))$, 2D BLAS Gauss–Hermite reductions, single-pass in-place Richards evaluation, deduplicated per-model GMM and MAP fits (14 `GHModel` builds and 19 MAP fits instead of 82/76), and a single shared 3-worker `ProcessPoolExecutor` covering all 76 MCMC chains, Section 3/5 Nelder–Mead fits, and Section 7 Rao–Blackwellized variants. Also added parametric 95% upper-bound assertions at `log M* = 10.0` (`C`, `D`, `E`) and `9.5` (`E`).
- **Second-round technical & citation audit (`SOLUTION.md`, `verify.py`):**
  - Fixed Result 3's parametric Model `E` upper bound summary for $\log M_\star \ge 9.0$ (`<= +0.027` overall, with `<= +0.002` over `9.0–9.5`, correcting the previous `<= +0.002` at $\ge 9.0$ which conflicted with `+0.027` at `10.0` in Table 3b).
  - Corrected ETG `[8.5, 9.0)` Rayleigh completeness rounding from `0.996` to exact `0.995` ($1 - 0.06725^2 = 0.99548$), and clarified that `14,412` galaxies in the 15,424-galaxy 50MGC carry NED coordinates.
  - Added the two missing `[8.0, 9.0)` rows (`V0 mass+env` and `V3-strict`) to Table 3c for complete symmetry with `[8.0, 9.5)`.
  - Replaced unprinted $\beta_{\mathrm{ETG}} = -0.10 \pm 0.11$ with verbatim printed values (profile peak `-0.10`; flat-prior MCMC `-0.09 [-0.19, +0.02]` in Model `B`, `-0.12 [-0.22, -0.01]` in Model `A`), and noted the full `Sa–Sc` (`0.71–0.87`) and `Sd–Im` (`0.17` Fiducial/Nearby, up to `0.25` in `V2`) ranges in Comparison.
  - Qualified the Local Volume low-mass census ($10^{8.9}\text{–}10^{9.9}\,M_\odot$) to disclose that 1 of the 10 Greene et al. (2020) LTGs (`UGC 6728` at $27\,\mathrm{Mpc}$) is a reverberation-mapping AGN mass (conservative against an ETG excess) while the 7-LTG $D < 12\,\mathrm{Mpc}$ subset is strictly dynamical ($\Delta = -0.358, -0.182, -0.249$).
  - Fixed mathematical notation in Derivation §1 (added GMM component index $j$ to $\chi_{kja}, \zeta_{kjab}$), §4 (defined $O_{si} = d_{si}\mathbf{1}_{g_i=1}$), and §6 (added missing $\log$ inside $S(M) = 1 - \Phi((\log M - \mu_{\mathrm{BH}}^{(t)})/\epsilon_t)$ and noted below-threshold detections such as NGC 205).
  - Verified all 19 sources directly against downloaded arXiv metadata/HTMLs: achieved strict 1-to-1 citation bijection by citing `Reines & Volonteri (2015, arXiv:1508.06274)` in Result 4, Derivation §5, and Comparison; fixed Source #15 (`Tremmel et al. 2023`, adding `et al.` and exact arXiv title word `Fraction`); added `A&A, 713, A318` to Source #19 (`Igo et al. 2026`); aligned `arXiv:1911.09678 Table 9` and the Richards prior-volume audit at $\log M_\star = 8.0$ (`40.1%` vs. `5.7%`); updated prior-submission comparison to reference issue #15178; and removed all overstated wording across `SOLUTION.md` and `verify.py`.
