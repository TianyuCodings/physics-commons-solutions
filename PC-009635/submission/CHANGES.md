# Revision Summary for PC-009635 (Response to Issue #15208)

This revision addresses all three reviewer requests from Issue `#15208` (`pc-intake:revision-1`). Below is a point-by-point summary of the changes with old vs. new numbers and verification checks.

---

## Request 1: Fitted Nonlinear Readout, Uniform Rule Across All 32 Types, Separate Reporting of $R^2$ and $1 - E_k$, and Scope Caveats

### What the previous submission got wrong
- Per-type dimension counts $k^*$ rested on projecting each test image into the active subspace $x^{(k)} = \bar{x} + U_k U_k^T (x - \bar{x})$ and passing it unchanged through the CNN (`R^2_proj`), rather than testing whether *some* nonlinear function $g_k(U_k^T x)$ of those $k$ features reproduces the response.
- It quoted a `< 3%` metamer leakage threshold for Regime C (`k* = 8--16`) while assigning Regime A `k* = 2--3` even though Regime A has `3.2%--5.2%` gradient leakage at $k = 2$.
- It characterized projection-based Regime C dimensions (`k* = 8--16`) as "conservative lower bounds" on biological dimensionality without justifying why an upward-biased zero-retraining projection estimator could be read as a lower bound.

### What changed in this revision
1. **Fitted RBF Kernel Ridge Regression (KRR) readout across all 32 types (`155` top-5/$r$ cells, $\mathcal{K} = \{1,2,3,4,5,6,8,10,12,16\}$):**
   - Active subspaces $U_{n,k}$ are estimated strictly from `180` training frames; RBF KRR readouts $\hat{g}_k(U_{n,k}^T x)$ are fitted on `3,000` training natural frames with 3-fold **clip-blocked** CV (preventing within-clip temporal leakage and zero test leakage; verified against `sklearn.kernel_ridge.KernelRidge` to `1.09e-10`) and evaluated on `90` completely disjoint held-out test frames. A Matérn-3/2 KRR fit is additionally evaluated at $k = 4$ as a kernel-robustness check.
   - **Direct match to reviewer's G1–G14 (`69` cells) $k = 4$ benchmark:**
     - Reviewer's check: fitted KRR median `0.975` (min type median $\ge 0.947$) vs. direct projection `0.859`.
     - Our results (`verify.py` Suite 4): **RBF KRR median `0.9787`** (min type median `0.9387` for G1), **Matérn-3/2 KRR median `0.9758`** (min type median **`0.9517`**, all 14 types $\ge 0.95$), vs. **direct projection median `0.8588`**.
   - We also added fitted movie RBF KRR readouts (`3,000` valid in-clip 31-frame training snippets $\to$ `90` test snippets) for all 9 spatio-temporal movie archetypes in Table 3.
2. **Response $R^2_{\mathrm{KRR}}(k)$, direct projection $R^2_{\mathrm{proj}}(k)$, and gradient leakage $1 - E_{k,\mathrm{test}}$ reported separately under ONE uniform rule applied identically to all 32 types:**
   - Primary uniform **95%/5% rule** for every type $g \in \{1,\dots,32\}$:
     $$k^*_{\mathrm{resp}} = \min\{k \in \mathcal{K} : \operatorname{med} R^2_{\mathrm{KRR}}(k) \ge 0.95\}, \qquad k^*_{\mathrm{grad}} = \min\{k \ge 1 : \operatorname{med} (1 - E_{k,\mathrm{test}}) \le 0.05\}, \qquad k^* = \max(k^*_{\mathrm{resp}}, k^*_{\mathrm{grad}}).$$
   - The stricter uniform **97%/3% rule** ($R^2_{\mathrm{KRR}} \ge 0.97$, $1 - E_{k,\mathrm{test}} \le 0.03$) is reported side-by-side in Table 2 for every single type.
   - **Old vs. new regimes and $k^*$ counts:**
     - **Old (mixed thresholds + projection $R^2$):** Regime A (`k* = 2--3`, 13 types including G17 despite `5.2%` leakage at $k=2$, and `3.2%--4.0%` leakage exceeding the `3%` limit quoted for Regime C); Regime B (`k* = 3--6`, 5 types); Regime C (`k* = 8--16`, 14 OFF/ON-OFF types, with ad-hoc `"B/C"` for G7).
     - **New (programmatic uniform 95%/5% rule, zero manual overrides):**
       - **Regime A** ($k^*_{\mathrm{resp}} = 1,\; k^*_{\mathrm{grad}} \le 2 \implies k^* = 2$; **12 types**: G15–G16, G21–G25, G27–G29, G31–G32): $R^2_{\mathrm{KRR}}(1) = 0.975\text{--}0.997$, $1 - E_{2,\mathrm{te}} = 3.2\%\text{--}4.0\% \le 5\%$. Under the stricter uniform 97%/3% rule, these same 12 types cleanly require $k^*_{97/03} = 3\text{--}4$ (never mixed with a 3% Regime C threshold).
       - **Regime B** ($k^*_{\mathrm{resp}} = 1,\; k^*_{\mathrm{grad}} \ge 3 \implies k^* = 3\text{--}5$; **7 types**: G17–G20, G26, G30 [$k^*_{\mathrm{grad}} = 3\text{--}4$] and G7 OFF sust [$k^*_{\mathrm{grad}} = 5$]): 1D response ($R^2_{\mathrm{KRR}}(1) = 0.965\text{--}0.996$) with moderate gradient tail ($1 - E_{2,\mathrm{te}} = 5.2\%\text{--}13.1\%$; under 97%/3%: $k^*_{97/03} = 5\text{--}8$). G17 (`5.2%` leakage at $k=2$) is moved cleanly from Regime A to Regime B ($k^* = 3$), and G7 lands cleanly in Regime B without an ad-hoc `"B/C"` label.
       - **Regime C** ($k^*_{\mathrm{resp}} \ge 2,\; k^*_{\mathrm{grad}} \ge 4 \implies k^* = 4\text{--}6$; **13 types**: G1–G6, G8–G14): multi-dimensional in *both* fitted responses ($k^*_{\mathrm{resp}} = 2\text{--}5$) and local gradients ($k^*_{\mathrm{grad}} = 4\text{--}6$; under 97%/3%: $k^*_{97/03} = 6\text{--}8$).
   - **Direct projection $R^2_{\mathrm{proj}}(k)$** is retained explicitly alongside $R^2_{\mathrm{KRR}}(k)$ in Tables 1–2 and clearly identified as testing *zero-retraining finite-step projection stability* (which suffers contrast shrinkage on rectified OFF/ON-OFF cells), not response predictability by a $k$-D function.
3. **"Conservative lower bounds" claim dropped:** Removed from `Claim` / `Scope and limitations`. We now state neutrally that reported $k^*$ characterize the published $50\,\mu\text{m}$/pixel 2-layer Höfling CNN, noting both opposing model-vs-biology effects (spatial smoothing of sub-$50\,\mu\text{m}$ subunits vs. finite-sample subspace/KRR regularization).

---

## Request 2: Ship Full Production Code, `census_results.npz`, Remove Hardcoded Tables, and Fix Suite 3 Discrepancy

### What changed in this revision
1. **Complete production code shipped alongside `SOLUTION.md`:**
   - `hoefling_cnn.py`: Pure-NumPy/SciPy checkpoint loader, static-flash forward/Jacobian, naive 3D convolution reference, continuous movie forward & reverse-mode 3D backprop, and clip-blocked RBF/Matérn-3/2 KRR with exact analytic input gradients.
   - `run_census.py`: Self-contained end-to-end driver (using `SCRIPT_DIR`-relative default paths and `--download` to fetch the public OpenRetina checkpoint and stimuli from Hugging Face) generating the 3,144-neuron gradient census, 155-cell KRR/projection/gradient-alignment suite, and 9-archetype spatio-temporal movie gradient + movie KRR suite, writing `census_results.npz`.
2. **`census_results.npz` (1.56 MB) shipped alongside `verify.py`:** Contains all per-cell arrays across all 3,144 neurons, all 155 readout cells $\times$ 10 $k$-values, and all 9 movie archetypes.
3. **Zero hardcoded census tables in `verify.py`:** Removed `REF_32_TYPES` completely. Suite 4 loads `census_results.npz` directly (failing loudly if missing), computes and prints every row of Tables 1–3 programmatically, verifies the Pythagorean gradient-error floor on all 1,550 `(cell, k)` fits, and asserts all statistical tests.
4. **Suite 3 discrepancy diagnosed and fixed:**
   - **Old bug:** Previous `SOLUTION.md` quoted `0.1669` vs. `0.1627` (agreement within `0.0089`) from an earlier 180-train/60-test prototype, while the shipped `verify.py` (which used 40 train / 25 test frames and only 4 isotropic perturbation draws) printed `0.1360` vs. `0.1607` (`|diff| = 0.0247`) due to Monte Carlo noise from 4 draws.
   - **Fix:** Suite 3 in `verify.py` now uses 16 deterministic isotropic draws across $k \in \{2, 4, 8, 16\}$ (runtime `~9s` total with local checkpoint/stimuli), yielding `max |diff| = 0.0064` across all 8 `(cell, k)` checks, and `SOLUTION.md` quotes the exact output of `verify.py` verbatim:
     - G10 ON-OFF W3: `k=2: 0.1590 vs 0.1607`, `k=4: 0.0682 vs 0.0742`, `k=8: 0.0324 vs 0.0314`, `k=16: 0.0150 vs 0.0145`.
     - G24 ON alpha: `k=2: 0.0496 vs 0.0432`, `k=4: 0.0278 vs 0.0271`, `k=8: 0.0148 vs 0.0120`, `k=16: 0.0058 vs 0.0050`.

---

## Request 3: Remove False Necessity Claim for Response Preservation & Verify Counterexample

### What changed in this revision
1. **Removed false claim:** Removed the claim ("proves mathematically and empirically that high 2D LSTA variance is necessary but not sufficient for metamer and nonlinear response preservation") from `Which open part` and throughout `SOLUTION.md`.
2. **Exact mathematical restatement (Theorem 1(b)–(c) & Proposition 3):**
   - **For response reproduction ($R^2$):** Theorem 1(c) (Poincaré inequality) provides only a **sufficient** upper bound on response error, **not** a necessary condition.
   - **Explicit counterexample (Proposition 3, proven analytically in `SOLUTION.md` and verified numerically in `verify.py` Suite 1):** For $X \sim \mathcal{N}(0, I_{21})$ and $F(x) = x_1 + 0.01\sum_{j=2}^{21}\sin(1000\,x_j)$, the 1D predictor $\hat{F}_1(x) = x_1$ achieves exact $R^2 = \frac{1000}{1001} \approx 0.999001$ (empirical `0.998993` over $10^5$ draws), while $C = \operatorname{diag}(1, 50, \dots, 50)$ has top-2 gradient energy only $E_2(C) = \frac{100}{1001} \approx 0.0999$ (empirical `0.1023`, centered $V_2(\Sigma_g) = 0.1024$) and $e_1$ is the smallest eigenvector of $C$ (`|<e_1, u_21>| = 0.999998`).
   - **For local sensitivity ($\nabla F$) and infinitesimal metamer invariance ($\eta_\perp$):** High $E_k(C)$ **is** both necessary and sufficient, proved explicitly via the **Pythagorean gradient-error lower bound** (Theorem 1(b)): for every differentiable $k$-feature model $\hat{F}(x) = g(V^T x)$, $\mathrm{NRMSE}_\nabla^2(F, \hat{F}) \ge 1 - E_k(C)$ and $\eta_\perp(V) \ge 1 - E_k(C)$. Verified on both Proposition 3 (`1D metamer leakage = 0.999001`) and all `1,550` fitted KRR readouts in the Höfling CNN (`min gap = +0.0046`, zero violations).
