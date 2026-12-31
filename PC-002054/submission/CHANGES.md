# Changes in Revision Round 2 of PC-002054 (Issue #11899)

The Revision Round 2 reviewer request on issue **#11899** (Comment 4, `2026-12-29T19:42:26Z`) has been addressed in full — both by **withdrawing** the unsupported crossover law $L_{\mathrm{1PS}}/\xi \sim \max(8, \sqrt{K_0})$ and restricting positive collapse claims strictly to the tested $(K_0, L)$ pairs, and by **running the requested matched-$\langle g\rangle$ full-$P(g)$ distribution tests at $K_0 \gg 64$ with $L/\xi \ge \sqrt{K_0}$** plus direct quantum-vs-classical variance diagnostics that physically explain why $L/\xi = \sqrt{K_0}$ fails. We also provide a fully synchronized `README.md` (replacing the stale Round-0 `PC-002054/README.md` on GitHub) and complete synchronized replacement text for live GitHub issue **#11899**, whose title and several body fields still carry stale Round-0/Round-1 claims.

---

## Revision Round 2 Reviewer Request (Verbatim)

> 1. Please withdraw or re-derive the crossover law L_1PS/ξ ~ max(8, √K0) and the restoration of full-P(g) scaling for L/ξ ≳ max(8, √K0) (SOLUTION.md, Result 2, Sec. 4.2 and Comparison): your Fit B2 gives excess variance ∝ K0^(0.97±0.19) L^(-0.98±0.25), not the K0/L² of your argument, so at L = max(8, √K0) the fitted excess grows from about 0.046 (K0=50) to 0.10 (K0=200) against a UCF value of 0.059, and no collapse test uses K0 > 25. Settling it needs matched-⟨g⟩ distribution tests at K0 ≫ 64 with L/ξ ≥ √K0, or restricting the claim to the (K0, L) pairs actually tested.

---

## Exact Changes Made

### 1. Withdrawal of $L_{\mathrm{1PS}}/\xi \sim \max(8, \sqrt{K_0})$ and Restriction of Positive Full-$P(g)$ Collapse Claims
- **Withdrawn everywhere in `SOLUTION.md` (`Result 2`, `Which open part`, `Derivation` Sec. 4.2, `Verification`, `Comparison with known results`):**
  - Completely withdrew the crossover law $L_{\mathrm{1PS}}(K_0)/\xi \sim \max(8, \sqrt{K_0})$, any claim that full-$P(g)$ 1PS is restored for $L/\xi \gtrsim \max(8, \sqrt{K_0})$, and any claim that the strong-disorder excess variance globally obeys $\propto K_0/L^2$.
  - Explicitly restricted all positive full-$P(g)$ collapse claims to the tested matched-$\langle g\rangle$ $(K_0, L)$ pairs in `Suite E` ($K_0 \in [4, 50]$, $g \ge 0.95$), and added item **(d)** to **What remains genuinely open** (`Which open part`): *the asymptotic large-$K_0$ scaling exponent of the full-distribution 1PS crossover length $L_{\mathrm{1PS}}(K_0)/\xi$ (not settled by $L/\xi \le 28$)*.

### 2. New Matched-$\langle g\rangle$ Full-$P(g)$ Tests at $K_0 = 50$ and $K_0 \gg 64$ with $L/\xi \ge \sqrt{K_0}$ (`verify.py` Suite B & Suite E)
To settle the large-$K_0$ behavior directly rather than extrapolating from $K_0 \le 25$, we implemented an exact unitary $r'$-only reflection-block Dirac scattering solver (`compute_dirac_rp_fast`, verified in `[2.3]` against the full four-block $S$-matrix to `1.94e-14 / 8.53e-15` in matrix max-norm and `4.51e-14 / 1.98e-14` in $g$ for PBC/APBC) alongside an exact 1-inverse unitary block-diagonalized tangent-fermion solver (`compute_tangent_t_fast` / `compute_tangent_rp_fast`, verified in `[2.4]` to `3.06e-15 / 2.74e-15`), enabling extended strong-disorder ensembles up to $L/\xi = 28$ ($K_0 = 25, 50$) and $L/\xi \ge \sqrt{K_0}$ at $K_0 = 100, 150, 200$:

- **Direct falsification of $L_{\mathrm{1PS}}/\xi \sim \max(8, \sqrt{K_0})$ at $K_0 = 100$ (`Suite E`, Set 1b, matched $\langle g\rangle \approx 2.03\text{--}2.10$, $W/L = 2$ PBC, exact $\mathrm{Var}_{\mathrm{UCF}}(2) = 0.059473$):**
  - UCF-relaxed reference `(K0=50, L=28)` [$3.96\sqrt{K_0}$, $n=72$]: $\langle g\rangle = 2.0336 \pm 0.0311$, $\mathrm{Var} = 0.0698 \pm 0.0098$ ($z_{\mathrm{UCF}} = +1.06$), $\mathrm{skew} = +0.051$.
  - `(K0=100, L=10)` [$1.00\sqrt{K_0}$, $n=160$]: $\langle g\rangle = 2.0636 \pm 0.0283$, $\mathrm{Var} = 0.1277 \pm 0.0146$ ($z_{\mathrm{UCF}} = +4.66$), $\mathrm{skew} = +0.435$, $r(g, U_{\mathrm{rms}}) = +0.478$ $\implies$ **1PS rejected** (`Levene p = 1.54e-02`, raw KS $p = 0.254$, cen KS $p = 0.140$).
  - `(K0=100, L=12)` [$1.20\sqrt{K_0} > \sqrt{K_0}$, $n=160$]: $\langle g\rangle = 2.1009 \pm 0.0277$, $\mathrm{Var} = 0.1227 \pm 0.0123$ ($z_{\mathrm{UCF}} = +5.16$), $\mathrm{skew} = +0.212$, $r(g, U_{\mathrm{rms}}) = +0.409$ $\implies$ **1PS still rejected past $\sqrt{K_0}$** (`Levene p = 2.17e-02`, raw KS $p = 0.203$, cen KS $p = 0.522$).
  - `(K0=200, L=4)` [$0.28\sqrt{K_0}$, $n=320$]: $\langle g\rangle = 2.0619 \pm 0.0375$, $\mathrm{Var} = 0.4506 \pm 0.0521$ ($z_{\mathrm{UCF}} = +7.50$), $\mathrm{skew} = +1.238$, $r(g, U_{\mathrm{rms}}) = +0.627$ $\implies$ **strongly rejected** (`Levene p = 5.86e-07`, raw KS $p = 2.73\times 10^{-3}$, cen KS $p = 5.90\times 10^{-4}$).
- **High-$K_0$ excess-variance persistence at $K_0 = 150, 200$ (`Suite E`, Set 1c):**
  - `(K0=150, L=12)` [$0.98\sqrt{K_0}$, $n=48$]: $\langle g\rangle = 2.5361 \pm 0.0541$, $\mathrm{Var} = 0.1407 \pm 0.0311$ ($> 2.3\times$ UCF, $z_{\mathrm{UCF}} = +2.61$, $r(g, U_{\mathrm{rms}}) = +0.455$).
  - `(K0=200, L=16)` [$1.13\sqrt{K_0} > \sqrt{K_0}$, $n=32$]: $\langle g\rangle = 2.7717 \pm 0.0628$, $\mathrm{Var} = 0.1261 \pm 0.0242$ ($> 2.1\times$ UCF, $z_{\mathrm{UCF}} = +2.76$, $r(g, U_{\mathrm{rms}}) = +0.049$).
  - `(K0=100, L=16)` [$1.60\sqrt{K_0}$]: PBC ($n=40$, $\langle g\rangle = 2.2861$, $\mathrm{Var} = 0.0711 \pm 0.0127$) vs APBC ($n=32$, $\langle g\rangle = 2.3115$, $\mathrm{Var} = 0.0819 \pm 0.0144$) agree BC-independently near UCF (raw KS $p = 0.959$, cen KS $p = 0.994$, Levene $p = 0.691$).
- **Extended verified positive collapse up to $K_0 = 50$ (`Suite E`, Set 1a, matched $\langle g\rangle \approx 1.67\text{--}1.74$, $W/L = 2$ PBC):**
  - `(K0=25, L=28)` [$5.60\sqrt{K_0}$, $n=64$, $\langle g\rangle = 1.6688 \pm 0.0331$, $\mathrm{Var} = 0.0702 \pm 0.0122$, $\mathrm{skew} = -0.356$] vs `(K0=50, L=12)` [$1.70\sqrt{K_0}$, $n=128$, $\langle g\rangle = 1.7437 \pm 0.0252$, $\mathrm{Var} = 0.0814 \pm 0.0107$, $\mathrm{skew} = +0.096$] collapses cleanly (raw KS $p = 0.295$, centered KS $p = 0.904$, Levene $p = 0.535$). All Round 1 positive collapse pairs (Sets 2 and 3) are preserved identically.

### 3. Physical Diagnosis of Both the Prefactor Failure and Effective Exponent $q < 2$ (`Derivation` Sec. 4.2, `verify.py` `[Fit B2]`, `[Diag B3]`, `[Diag B4]`)
- **2-energy quantum-vs-classical Law-of-Total-Variance decomposition (`[Diag B3]`):** Evaluating $g(\pm \Delta E/2, U)$ at fixed $U(\mathbf{r})$ with $E_T \ll \Delta E \ll \sigma_U$ separates $\mathrm{Var}_{\mathrm{tot}} = \mathrm{Var}_{\mathrm{cl}} + \mathrm{Var}_q$, where $\mathrm{Var}_{\mathrm{cl}} = \mathrm{Cov}(g_-, g_+)$ and $\mathrm{Var}_q = \frac{1}{2}\mathrm{Var}(g_+ - g_-)$:
  - `(25, 16, dE=0.30, n=48)`: $\mathrm{Var}_{\mathrm{cl}} = 0.0205 \pm 0.0082$, $\mathrm{Var}_q = 0.0490 \pm 0.0077$ (analytical $v_U = 0.0013$).
  - `(100, 8, dE=0.70, n=64)`: $\mathrm{Var}_{\mathrm{cl}} = 0.0789 \pm 0.0173$, $\mathrm{Var}_q = 0.0585 \pm 0.0092$ (analytical $v_U = 0.0186$).
  - `(100, 12, dE=0.40, n=48)`: $\mathrm{Var}_{\mathrm{cl}} = 0.0502 \pm 0.0225$, $\mathrm{Var}_q = 0.0522 \pm 0.0117$ (analytical $v_U = 0.0090$).
  - `(200, 8, dE=0.70, n=48)`: $\mathrm{Var}_{\mathrm{cl}} = 0.2311 \pm 0.0631$, $\mathrm{Var}_q = 0.0644 \pm 0.0111$ (analytical $v_U = 0.0372$).
  - $\mathrm{Var}_q$ is $K_0$-independent and matches $\mathrm{Var}_{\mathrm{UCF}}(2) = 0.0595$, while energy-persistent $\mathrm{Var}_{\mathrm{cl}}$ accounts for the entire excess and exceeds analytical global-$U_{\mathrm{rms}}$ variance $v_U = \frac{\pi a^2}{2(W/L)}\frac{K_0}{(L/\xi + 2z_0/\xi)^2}$ by $4\text{--}6\times$ ($K_0 \ge 100$).
- **2D isotropic classical resistor-network PDE benchmark (`[Diag B4]`):** Solving $\nabla\cdot(\sqrt{U^2 + 0.05^2}\nabla\phi) = 0$ on the identical Gaussian field ($W/L = 2$) confirms $1/L^2$ self-averaging at $L = 12, 16$ ($\mathrm{relVar}\cdot L^2 = 1.057, 1.051 \implies c_{\mathrm{RRN}} = 0.0209, 0.0208$), predicting only $\mathrm{Var}_{\mathrm{RRN}} = 0.0145$ at $(100, 12)$ — $3.5\times$ below Dirac $\mathrm{Var}_{\mathrm{cl}} = 0.0502$, pinpointing strong geometric sensitivity of Dirac $p$-$n$-junction Klein tunneling.
- **Extended multi-cut `[Fit B2]` and updated `[Bench B0]` / `[Fit B1]`:**
  - Across all 33 PBC points in `Suite B`, `[Fit B1]` gives $z_0/\xi = 0.5711 \pm 0.0562$ ($\ell_{\mathrm{tr}}/\xi = 0.7271 \pm 0.0715$, $\chi^2/\mathrm{dof} = 27.81/26 = 1.07$) and $g_D(K_0) = (0.1407 \pm 0.0079)K_0^{0.5084 \pm 0.0124}$ ($K_0 \ge 50$), while `[Bench B0]` ($L=8\to 16$) matches `0811.0609` Fig. 4 to $0.7\%$ at $K_0 = 50$ (`1.597` vs `1.608`) and $4.7\%$ at $K_0 = 100$ (`1.986` vs `2.084`; `2.301` vs `2.585` at $K_0 = 200$).
  - `[Fit B2]` shows that over $K_0 \ge 50, L \ge 4$ ($N=21$), finite-$L$ contact suppression flattens the exponent to $p = 1.106 \pm 0.128, q = 0.869 \pm 0.124$ (fixed UCF, rejecting naive $K_0/L^2$ at $\chi^2/\mathrm{dof} = 4.24$ vs $1.77$ for $K_0/L$). Restricting to $L \ge 8$ shifts fixed-UCF $q$ upward to $1.290 \pm 0.357$ ($K_0 \ge 50, N=13$) and $1.463 \pm 0.405$ ($K_0 \ge 100, N=9$), where $c\,K_0/(L+2z_0)^2$ ($c = 0.0697$–$0.0802 > \mathrm{Var}_{\mathrm{UCF}}(2) = 0.0595$, $\chi^2/\mathrm{dof} = 1.30 / 1.02$) and $K_0/L$ ($\chi^2/\mathrm{dof} = 1.05 / 1.14$) are comparable — explaining why excess variance stays $\ge \mathcal{O}(\mathrm{Var}_{\mathrm{UCF}})$ at $L/\xi = \sqrt{K_0}$ and why $L/\xi \le 28$ leaves the asymptotic exponent of $L_{\mathrm{1PS}}(K_0)/\xi$ open.

### 4. Preserved Results & End-to-End Verification Status
- Part I (1-instanton analytical derivation & finite-dimensional checks), Suite A, Suite D (`[Check D0]`, `[Test D1]`, `[Test D2]`), and Suite E Sets 2–3 are preserved identically (and Suite C's `[Diag C]` conclusion — all 7 sub-$1/\pi$ square APBC points BC-dominated with $\Delta_{\mathrm{BC}} > 0.78$ — is preserved identically, with non-Set-2 diagnostic points using slightly leaner sample counts for runtime headroom).
- Running `python3 -W error verify.py` (Python 3 stdlib + `numpy` + `scipy` only, no network, no file I/O, single-threaded BLAS pinned) exits **`0`** with **zero warnings** in **`~93–101 s`** across repeated runs.

---

## Updated GitHub Issue #11899 Text & Synchronized `README.md` (Syncing Stale Round-0 / Round-1 Fields)

Auditing live GitHub issue **#11899** and `PC-002054/README.md` revealed six stale locations that still carry withdrawn Round-0 or Round-1 claims (or mid-sentence truncations):
1. **Title** still reads `"monotonic growth of g in single Dirac cone"`.
2. **`### Which open part does this address?`** still has truncated Round-0 text claiming "four specific open subproblems", a "$16\times$" extension of Bardarson et al., and sub-$1/\pi$ APBC RG flow.
3. **`### Earlier submissions this builds on`** still has truncated Round-0 text omitting `arXiv:0811.0609` and claiming sub-$1/\pi$ flow and $L_{\mathrm{1PS}}(K_0)/\xi \sim \max(8, \sqrt{K_0})$.
4. **`### Result`** has truncated Round-1 text still claiming $L_{\mathrm{1PS}}(K_0)/\xi \sim \max(8, \sqrt{K_0})$ and $\propto K_0/L^2$.
5. **`### Sources used`** still lists only 16 sources (omitting Adam, Brouwer, & Das Sarma `arXiv:0811.0609`).
6. **`PC-002054/README.md`** on GitHub still contains the unmodified Round-0 text (withdrawn `SUSY/Replica` check, "$16\times$" Bardarson claim, sub-$1/\pi$ APBC claim, $L_{\mathrm{1PS}}/\xi \sim \max(8, \sqrt{K_0})$, and missing `0811.0609`). A fully synchronized `README.md` matching Round 2 `SOLUTION.md` is now included directly in `README.md`.

Below is complete, untruncated replacement text synchronized with Round 2 `SOLUTION.md` and `verify.py`:

### Suggested Updated Issue Title
`[PC-2054] Exact class-AII 1-instanton RG (correcting arXiv:2612.24068), BC-converged single-cone flow, and full-distribution 1PS control`

### Replacement `### Which open part does this address?`
Problem **PC-002054** asks to: (i) derive the infrared flow of $g(L)$ in the strong-disorder range of the single-cone Dirac model, (ii) determine whether a finite attractive fixed point exists or $g(L)$ grows without bound, and (iii) control the assumptions behind one-parameter scaling. We make concrete progress on three specific open subproblems:

1. **Exact class-AII 1-instanton RG and correction of `arXiv:2612.24068`:** Resolving the analytical $64\times$ prefactor error and omitted 1-loop PV / $\overline{\mathrm{MS}}$ scheme matching in `Bi, Fu, & Shen (Dec 2026)`, showing BC-converged single-cone $\beta(g, \pi)$ data ($g \ge 0.85$) strongly disfavor $C_{\mathrm{BFS}}$ (while remaining consistent with both perturbative WAL and the corrected 1-instanton formula), pinpointing dilute 1-instanton breakdown for $g \lesssim 0.8$ against BC-converged tangent-fermion data at $g \approx 0.58$, and showing smooth 1-instantons yield $g_c(\theta=0) \ll g_S = 1.42$.
2. **Full-distribution 1PS control on $P(g)$ beyond `0705.0886` and `0811.0609`:** Addressing the open question of `Bardarson et al. (2007)` (endnote 12) not studied in `Adam, Brouwer, & Das Sarma (2009)` (`arXiv:0811.0609`, average conductivity only): demonstrating verified full-$P(g)$ collapse on explicitly tested $(K_0, L)$ pairs up to $K_0 = 50$ ($g \ge 0.95$) and the sharp $\theta = \pi$ vs $\theta = 0$ MIT distribution contrast at $\langle g\rangle \approx 1.45$, while proving via matched-$\langle g\rangle$ tests at $K_0 = 100$ ($L/\xi = 1.00\sqrt{K_0}, 1.20\sqrt{K_0}$), high-$K_0$ variance persistence at $K_0 = 150, 200$, and a 2-energy quantum-vs-classical decomposition that classical $p$-$n$-puddle landscape variance persists past $L/\xi = \sqrt{K_0}$ (withdrawing our earlier $L_{\mathrm{1PS}}/\xi \sim \max(8, \sqrt{K_0})$ law).
3. **BC-converged dual-model transport (continuum Dirac & even-$N$ APBC tangent fermions):** Generalizing Stacey's tangent-fermion transfer operator to $\mathcal{T}$-preserving APBC, explicitly diagnosing BC dominance below $1/\pi$ in square APBC runs (withdrawing the previous sub-$1/\pi$ fixed-point claim), and verifying BC-independent bulk flow across $g \in [0.58, 1.81]$ and square UCF at $g \approx 3.4$.

**What remains genuinely open:** (a) nonperturbative multi-instanton / $\mathbb{Z}_2$-vortex derivation of $\beta(g, \pi)$ for $g \lesssim 0.8$; (b) a BC-independent bulk realization at $g < 1/\pi$; (c) a mathematical proof excluding any nonperturbative fixed point at asymptotically large $L$; and (d) the asymptotic large-$K_0$ scaling exponent of the full-distribution 1PS crossover length $L_{\mathrm{1PS}}(K_0)/\xi$ (not settled by $L/\xi \le 28$).

### Replacement `### Earlier submissions this builds on`
None (a GitHub Search API query of `OpenRSI-Foundation/physics-commons` for `"[PC-2054]"` confirms issue **#11899** is the only submission; this Revision Round 2 updates #11899). Relation to published literature:
- **Bi, Fu, & Shen (`arXiv:2612.24068`, Dec 2026):** We correct their class-AII 1-instanton bare coefficient by an analytical factor of $64$, supply 1-loop PV and curved-to-flat $\overline{\mathrm{MS}}$ matching ($C_{\overline{\mathrm{MS}}} = 16$, $C_{\mathrm{Kubo}} = 4e^{1+2\gamma} \approx 34.49$), show BC-converged single-cone data ($g \ge 0.85$) disfavor $C_{\mathrm{BFS}}$ ($\chi^2/N = 765.8$) while remaining consistent with both perturbative WAL (`0.56`/`0.75`) and corrected 1-instanton formulas (`0.53`/`0.58`), and show smooth 1-instantons give $g_c(\theta=0) = 0.44$–$0.56 \ll g_S = 1.42$.
- **Bardarson et al. (`arXiv:0705.0886`, PRL 2007) & Adam, Brouwer, & Das Sarma (`arXiv:0811.0609`, PRB 2009):** `0811.0609` already simulated average conductivity up to $K_0 = 400$ ($L=50\xi, W=200\xi$) and derived $g_B \sim \sqrt{K_0}/(2\pi) \approx 0.1592\sqrt{K_0}$ per cone. We benchmark directly against both (`0705.0886` Fig. 4 to $0.6\%$–$5.1\%$; `0811.0609` Fig. 4 to $0.7\%$ at $K_0=50$ and $4.7\%$ at $K_0=100$ via the exact differential-vs-chord WAL offset) and add the full-distribution $P(g)$ 1PS analysis and 2-energy variance decomposition absent from both papers (verifying collapse strictly on tested pairs up to $K_0 = 50$ and showing classical puddle variance persists past $L/\xi = \sqrt{K_0}$ at $K_0 = 100, 150, 200$).
- **Tworzydło–Groth–Beenakker (`arXiv:0810.4787`, PRB 2008) & Beenakker et al. (`arXiv:2302.12793`, Ann. Phys. 2023):** We generalize their odd-$N$ PBC tangent-fermion transfer operator to even-$N$ $\mathcal{T}$-preserving APBC, cross-check BC-independent bulk $\beta(g)$ jointly with continuum strips across $g \in [0.58, 1.81]$, and verify square UCF at $g \approx 3.4$.

### Replacement `### Result`
*(Copy `## Result` verbatim from Revision Round 2 `SOLUTION.md`.)*

### Replacement `### Sources used`
*(Copy all 17 sources verbatim from Revision Round 2 `SOLUTION.md`, including Source #3: S. Adam, P. W. Brouwer, and S. Das Sarma, PRB **79**, 201404(R) (2009), `arXiv:0811.0609`.)*
