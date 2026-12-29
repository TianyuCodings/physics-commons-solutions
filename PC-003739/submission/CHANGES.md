# Summary of Revisions for PC-003739 (Issue #11752)

This revision addresses every point raised in the maintainer review on Physics Commons issue `#11752`, updating both [`SOLUTION.md`](SOLUTION.md) and [`verify.py`](verify.py).

---

## Reviewer Request 1
> *Please limit the 'exclude', 'prove' and 'refuting' statements to what was computed in your scheme and truncation. In `verify.py` the `U(2)×U(2)` point at the Pelissetto–Vicari parameters is also absent at 4 loops in the same convention and is present at 4, 5 and 6 loops with `div_xi=False`, while the `U(8)×U(2)` positive control also loses stable support at 6 loops (89 to 47 of 169) and also gives 0/6 for the `[4/2]` and `[2/4]` approximants. Truncated FRG searches likewise cannot rule out fixed points, and the `0 < m_s < ∞` result should be presented as a universality argument conditional on a continuous transition and a nonzero anomaly coefficient, not as a proof.*

### Changes Made in `SOLUTION.md` and `verify.py`
1. **Removed all blanket `exclude`, `prove`, and `refuting` claims:**
   - **Before:** Claimed to *"exclude the leading perturbative and $\mathcal{O}(\Phi^6)$ FRG candidate universality classes"*, *"prove that every claimed non-$O(N)$ IR-stable fixed point... is an unphysical truncation artifact"*, *"refuting their claim"*, and *"Refuting the heuristic suggestion in Philipsen... we prove analytically... that the thermodynamic-limit universality class is strictly independent of $m_s$"*.
   - **After:** Every result is strictly scoped to its perturbative scheme, resummation convention, loop order, FRG truncation, or explicit RG assumptions. We also explicitly acknowledge Ribeca's caveat (`arXiv:2610.39307`) that non-confirmation at finite loop order does not rule out a non-perturbative 3D CFT.
2. **Full `div_xi=True` vs. `div_xi=False` comparison and exact parameter-shift identity (`verify.py` `[1.2]`–`[1.4]`):**
   - Derived and verified (`max|diff| = 5.16e-15`) the exact algebraic shift identity $F_{\text{full}}(b,\alpha) = F_{\text{div}}(b+1,\alpha-2)$ for any ray series with $F_0=0$.
   - Explicitly reported and asserted in `[1.3]` that at Pelissetto & Vicari's single parameter point $(b=5,\alpha_u=2,\alpha_v=1)$ for `U(2)xU(2)`:
     - `div_xi=True` ($\beta/\xi$) is **absent at both $L=4$ and $L=6$** and present only at $L=5$ (`-0.5496, +1.1937`);
     - `div_xi=False` (full $\beta$, equivalent to `div_xi=True` at $b=6,\alpha_u=0,\alpha_v=-1$) is **present at all three orders $L=4,5,6$** (`(-0.6778,+1.5288) -> (-0.5783,+1.3175) -> (-0.5880,+1.3489)`) with monotonic upward drift in $\nu = 0.8504 \to 0.9676 \to 1.2347$.
   - Explicitly noted that single-point disappearance is convention-dependent and cannot by itself rule out a fixed point.
3. **Full positive-control calibration for 169-pair conformal-Borel and PBL (`verify.py` `[1.4]`–`[1.5]`):**
   - Added a second Borel-summable positive control $U(6)\times U(2)$ alongside $U(8)\times U(2)$ and ran the complete 169-pair conformal-Borel grid in **both** `div_xi=True` and `div_xi=False`.
   - Explicitly tabulated and asserted the even/odd loop-parity share drop on the positive controls:
     - $U(8)\times U(2)$: `59 -> 89 -> 47` (`div_xi=True`) and `92 -> 121 -> 79` (`div_xi=False`);
     - $U(6)\times U(2)$: `56 -> 82 -> 46` (`div_xi=True`) and `83 -> 114 -> 78` (`div_xi=False`);
     - vs. $U(2)\times U(2)$ (`u2u2pv`): `46 -> 105 -> 38` (`div_xi=True`) and `61 -> 113 -> 65` (`div_xi=False`).
   - Shifted the diagnostic emphasis from raw 5L $\to$ 6L grid-share drop to the **shift-invariant Ribeca $(4,5,6)$ stability score** (`0.0096` for $U(8)\times U(2)$ and `0.0199`/`0.0156` for $U(6)\times U(2)$ vs. `0.7018` for `u2u2pv`—73$\times$ worse in both conventions—plus monotonic $\nu$ drift).
   - Ran PBL in **both** `div_xi=True` and `div_xi=False` across $U(8)\times U(2)$, $U(6)\times U(2)$, $U(2)\times U(2)$, and $U(3)\times U(3)$, explicitly reporting and asserting that off-diagonal 6L approximants (`[4/2],[2/4]` div; `[5/2],[3/4]` full) give **`0/6` even on $U(8)\times U(2)$ and $U(6)\times U(2)$**, restricting the PBL comparison strictly to the diagonal/near-diagonal 6L approximants (`[3/3]` div / `[4/3]` full: `4/6` for $U(8)\times U(2)$, `2/6`/`1/6` for $U(6)\times U(2)$, `1/6` with large coupling drift for `u2u2pv`, `0/6` for $U(3)\times U(3)$).
4. **Scoped truncated FRG claims (`SOLUTION.md` Sec. 2, `verify.py` `[2.1]`–`[2.8]`):**
   - Explicitly stated that Investigation 2 audits the internal consistency of the *specific* $\mathcal{O}(\Phi^6)$ LPA fixed points reported in Fejős (`2201.07909`) and Fejős & Hatsuda (`2404.00554`) (and added an explicit benchmark of Grahl `1410.0985` Table I eigenvalues to `< 1e-3`), and explicitly stated that finite-order polynomial LPA/LPA' truncations and finite multi-start searches **cannot rule out genuine non-perturbative fixed points of the full 3D theory**.
5. **Conditional framing for $0 < m_s < \infty$ (`SOLUTION.md` Sec. 4):**
   - Reframed the $0 < m_s < \infty$ result as a **3D RG universality and decoupling argument conditional on (i) a continuous chiral transition across $0 < m_s < \infty$ (no intervening first-order or multicritical point) and (ii) a nonzero KMT anomaly coupling $c_3(T_c) \neq 0$** (driving the Landau transition to 3D $O(4)$, while explicitly keeping the $c_3 = 0$ anomaly-free $U(2)\times U(2)$ control and noting the non-Landau $SU(2)_0$ alternative), rather than an unconditional proof.

---

## Reviewer Request 2
> *Please cite Butti, Pelissetto and Vicari (`arXiv:hep-ph/0307036`), who already found with six-loop three-dimensional perturbation theory that there is no stable fixed point for `N_f > 2`, and state precisely what your `N_f = 3` calculation adds to it.*

### Changes Made in `SOLUTION.md` and `verify.py`
1. **Downloaded, verified, and cited `arXiv:hep-ph/0307036`:**
   - Added Butti, Pelissetto & Vicari, *On the nature of the finite-temperature transition in QCD*, JHEP **08** (2003) 029 (`arXiv:hep-ph/0307036`) prominently in `## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Sources`, and `## Comparison with known results`, crediting them with establishing via 6-loop 3D fixed-dimension MZM perturbation theory that no stable fixed point appears for $N_f > 2$ (checked explicitly for $N_f = 2, 3, 4, 6$ in $-2 \lesssim \bar{u},\bar{v} \lesssim 4$, plus 6-loop $SU(4)\times SU(4)$).
   - Added a direct numerical benchmark in `verify.py` `[1.1]` checking our embedded `mzm10["3x3"]` coefficients against `hep-ph/0307036` Eqs. (3.8)–(3.9) ($< 10^{-14}$ at 1–2 loops) and Table 1 (`rel = 4.04e-7` at 3L $\beta_{\bar{u}}^{(4,0)}$, `rel = 1.52e-6` at 6L $\beta_{\bar{u}}^{(7,0)}$, matching the minor 6L integral revision noted in `2610.39307`).
2. **Stated precisely what our $N_f = 3$ calculation adds beyond `hep-ph/0307036` (and `2104.12195`, `2610.39307`):**
   - **7-to-10-loop MZM in an enlarged chiral box:** Extends the 6-loop MZM scan of `hep-ph/0307036` (`-2 <= ubar, vbar <= 4`) to **7–10 loops** using Ribeca's `unum3-coefficients.json` (which `2610.39307` scanned only for non-chiral $\bar{v}<0$) across the enlarged chiral window $\bar{u}\in[-10,4], \bar{v}\in[0.2,16]$ (checking far outside the original box where `u2u2pv` had appeared for $N_f=2$), finding `0/169` stable fixed points at every order $L = 6, 7, 8, 9, 10$ (also aligning `[1.6]` with Ribeca's $\rho > -1$ filter and multi-start continuation, reproducing `u2u2pv` as `128, 94, 53, 29, 1` vs. Ribeca's `128, 94, 53, 30, 1`).
   - **Independent 6-loop fixed-dimension 3D $\overline{\text{MS}}$ (without $\varepsilon$-expansion):** Adds 169-pair conformal-Borel and PBL resummations in both `div_xi=True` and `div_xi=False` (`0/169` at 6L, `0/6` PBL at $L=5,6$), neither performed in `hep-ph/0307036` (MZM only) nor in `2104.12195` ($4-\varepsilon$ only).
   - **10-loop ($\tau^9$) pseudo-$\varepsilon$ resummation of $n^+(3,3)$:** Extracts $n^+(3,3) \approx 7.8\text{--}8.1 > 3$ from `unum-pseudoeps.json` (not resummed in `2610.39307`).
   - **Non-$\Phi^4$ $\mathcal{O}(\Phi^6)$–$\mathcal{O}(\Phi^{12})$ + KMT 3D FRG audit:** Tests the post-`hep-ph/0307036` FRG fixed-point proposals $\tilde{C}_2^3, A_{1*}^3$ of `2201.07909` and `2404.00554`, which lie outside perturbative $\Phi^4$ theory.

---

## Reviewer Request 3
> *Please correct the comparison with the conformal bootstrap: Kousvos and Stergiou (`arXiv:2209.02837`) report evidence for a possible second-order transition for both two and three flavors, and the `O(N)×O(2)` bound `N_c > 3.78` of `arXiv:2405.19411` addresses `N = 2` and `3` but not `N = 4`, which is the `U(2)×U(2)` case.*

### Changes Made in `SOLUTION.md`
- **Before:** Erroneously lumped `2209.02837` and `2405.19411` together as *"aligning perturbative 3D RG with conformal-bootstrap evidence (`2209.02837`, `2405.19411`)"* against second-order transitions at $N_f = 2$ and $N_f = 3$.
- **After (`## Which open part` and `## Comparison with known results`):**
  1. Accurately stated that **Kousvos & Stergiou (`arXiv:2209.02837`)**, while finding that the large-$n$ kinks associated with the perturbative $4-\varepsilon$ $U_\pm$ family disappear at $m=n=2,3$, explicitly report **single-correlator bootstrap evidence for a possible second-order transition for BOTH two flavors** (reproducing the $\Delta_{AA}$ kink near $\Delta_\phi \approx 0.53$ for $U(2)\times U(2)$, Fig. 6) **and three flavors** (a pronounced kink in the wider-range $\Delta_{RS}$ bound near $\Delta_\phi \approx 0.62$ for $U(3)\times U(3)$/$SU(3)\times SU(3)$, Fig. 11), potentially corresponding to non-perturbative/non-LGW 3D CFTs.
  2. Accurately stated that the mixed-correlator navigator bound **$N_c(3) > 3.78$** of **Reehorst, Rychkov, Sirois & van Rees (`arXiv:2405.19411`)** addresses **$N = 2$ and $N = 3$** ($O(2)\times O(2)$ and $O(3)\times O(2)$ frustrated magnets) and **does NOT address $N = 4$**, which is the anomaly-free two-flavor QCD case $U(2)\times U(2) \sim O(4)\times O(2)$ ($4 > 3.78$).
  3. Explicitly contrasted our finite-order perturbative $\Phi^4$ non-confirmation with the open non-perturbative bootstrap status for both $N_f = 2$ and $N_f = 3$.

---

## Additional Performance & Reproducibility Improvements in `verify.py`
- Vectorized conformal-Borel quadrature kernels (`_get_cb_Q`, `conformal_borel_pair`), matrix-form `FastPoly2D`, precomputed per-ray linear derivative maps in `ExactSeriesWetterich`, `ExactSU3AnomalyWetterich`, and `MinimumExpansionWetterich`, switched global LPA ODE shooting to `DOP853` with `dense_output=True`, optimized the `[4.1]` 2nd-difference Hessian step (`eps=1e-4`, reducing error to `< 1.31e-7`), and added default single-thread BLAS safeguards (`os.environ.setdefault`) to avoid threadpool thrashing on tiny matrices.
- Despite running **more** checks (both `div_xi=True/False` for CB and PBL, both $U(8)\times U(2)$ and $U(6)\times U(2)$ controls, BPV03 and Grahl benchmarks, and an enlarged $U(3)\times U(3)$ MZM box), total runtime dropped from `~455 s` (default threads on the previous script) to **`37.82 s`** (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`) and **`38.15 s`** (default threads), with exit code `0`, zero warnings (`-W error`), and bit-for-bit identical outputs.
