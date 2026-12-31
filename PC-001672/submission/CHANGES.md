# Changes Addressing Reviewers' Requests on Issue #12720 (PC-001672)

Each numbered revision request from the review of Issue [#12720](https://github.com/OpenRSI-Foundation/physics-commons/issues/12720) has been addressed in full in [`SOLUTION.md`](file:///workspace/submission/PC-001672/SOLUTION.md) and [`verify.py`](file:///workspace/submission/PC-001672/verify.py):

---

## Request 1: Headline claims ("if and only if", "no fixed-graph approximation works outside it"), error bounds on listed observables, and coupling rescaling $\kappa = \sqrt{9/8}$

- **Restated headline claims to match exact proven scope**: Removed the unsupported four-condition *"if and only if"* claim and removed *"Outside this ... regime, no fixed-graph approximation reproduces $\hat{C}_s^{\mathrm{gc}}$ to controlled accuracy"*. Restated all headline results strictly for Guedes et al.'s symmetric 4-valent Euclidean constraint $\hat{C}_s^{\mathrm{gc}}$ versus its graph-preserving counterpart $\tilde{C}_s^{\mathrm{gp}} = \kappa\,\hat{C}_s^{\mathrm{gp}}$ on the specific 4-valent graphs ($K_5$, extended soft-bridging fixed graphs, Guedes et al.'s 2-loop graphs) and states analyzed, plus Assanioussi & Zeiß's (`arXiv:2608.31152`) loop-preserving coarse-graining framework.
- **Proved equal-spin selection rule & explicit perturbative error law on all listed observables**:
  - Proved analytically via the $180^\circ$ tetrahedral rotation $\mathcal{R} = (1\leftrightarrow 4)(2\leftrightarrow 3)$ that `Coef4valJ1 / loop_in(b,a) = -Coef4valJ4_swapped / loop_in(a,b)` (verified on 12,181 nonzero matrix elements to $1.19 \times 10^{-12}$), establishing $\mathcal{M}_{\mathrm{core}}^{(\ell)}(\Delta a = \Delta b) = 0$ identically for equal-spin nodes.
  - Derived the exact $O(N^2)$ observable law $c_{2,\mathcal{O}}^{\mathrm{gp}}(\kappa) = \kappa^2 \sum_{\ell=1}^6 R_{+-}^{(\ell)} c_{2,\mathcal{O}}^{\mathrm{gc},(\ell)}$ and exact perturbative relative-error expansion $\frac{\Delta\mathcal{O}_{\mathrm{gp}}(N;\kappa)-\Delta\mathcal{O}_{\mathrm{gc}}(N)}{\Delta\mathcal{O}_{\mathrm{gc}}(N)} = (\kappa^2 R - 1) + N^2 \frac{c_{4,\mathcal{O}}^{\mathrm{gc}}}{c_{2,\mathcal{O}}^{\mathrm{gc}}}\,\kappa^2 R(\kappa^2 R\mathcal{K}_{\mathcal{O}} - 1) + O(N^4)$ for all five **central-node observables** $\hat{\mathcal{O}} \in \{\hat{V}, \hat{V}^2, \operatorname{Var}(\hat{V}), \hat{A}_{\mathrm{inner}}, \cos\hat{\theta}_{ab}\}$, verified on exact $S_4$-symmetric $K_5$ at $j=1/2$ (`c2_gp/gc = 8/9` for all five, with distinct rescaling-invariant $\mathcal{K}_{\mathcal{O}} \in [0.985167, 1.130377]$).
  - Explicitly distinguished **bridging-link area** $\hat{A}_{\mathrm{bridge}}$ (total-graph area minus central legs), which fails even at $O(N^2)$ ($c_{2,A_{\mathrm{bridge}}}^{\mathrm{gp}}/c_{2,A_{\mathrm{bridge}}}^{\mathrm{gc}} = 0.018330$, or $0.020621$ under $\kappa = \sqrt{9/8}$, off by $\sim 48\times$).
- **Explicit quantitative analysis of coupling rescaling $\kappa = \sqrt{9/8}$**:
  - Explicitly acknowledged that $\tilde{C}_s^{(K_5)} = \sqrt{9/8}\,\hat{C}_s^{(K_5)}$ **does** cancel the all-$j$ $R = 8/9$ deficit at $O(N^2)$ for central-node observables on the $S_4$-symmetric homogeneous $K_5$ subspace (reducing $j=1/2$ Krylov $\Delta V$ relative error from $11.04\% \to 0.39\%$ at $N=0.10$ and $10.78\% \to 1.46\%$ at $N=0.20$).
  - Quantified four independent ways $\kappa = \sqrt{9/8}$ fails outside that narrow $S_4$-symmetric $O(N^2)$ central-observable sector (in addition to departing from the bare Thiemann normalization $\kappa = 1$):
    1. *Rescaling-invariant $O(N^4)$ overshoot on the same $S_4$-symmetric $K_5$ states*: $\mathcal{K}_V = 1.104158$, $\mathcal{K}_C = 1.122551$, $\tilde{c}_{6,V}/c_{6,V}^{\mathrm{gc}} = 1.308412$ at $j=1/2$, worsening sharply to $\mathcal{K}_V = 1.859251$ ($+85.9\%$) and $\mathcal{K}_C = 1.249936$ ($+25.0\%$) at $j=1$.
    2. *State-dependence on the same $K_5$ graph at $O(N^2)$*: $R \in \{3/4, 29/36, 31/36, 8/9\}$ at $j=1/2 \implies \kappa^2 R \in \{0.84375, 0.90625, 0.96875, 1.00000\}$ (errors up to $-15.6\%$); on asymmetric-spin nodes, opposite-sign and same-sign channels shift in opposite directions ($1 \mp \delta$).
    3. *Bridging-link area mismatch* ($\sim 48\times$ error even after rescaling).
    4. *Curved coherent-state $O(N)$ parity obstruction* (Theorem 3, unchanged for any $\kappa \neq 0$).

---

## Request 2: Theorem 2 bridging spin $\varepsilon = 0$ vs. integer $\varepsilon \ge 1$ (and dropping "universal", "irreducible", "optimal limit")

- **Dropped all overstated wording**: Removed *"universal"*, *"irreducible"*, and *"optimal limit"* throughout `SOLUTION.md` and `verify.py`.
- **Stated Theorem 2 strictly for its exact scope** (single-loop two-step transition-norm ratio in the return and double-step inner-leg channels at large $j$) and derived the **complete exact rational large-$j$ formula** for general $(\varepsilon, \delta_a, \delta_b)$ with $\varepsilon \in \frac{1}{2}\mathbb{N}$:
  - **$\varepsilon = 0$ ($\delta_a = \delta_b = 0$)**: Verified ratio $= 1$ identically. Justified excluding $\varepsilon = 0$ from genuinely non-degenerate fixed-graph triangulations via LQG cylindrical consistency (a zero-spin bridging edge carries zero area and is canonically identical to the absent edge of the graph-changing calculation itself) and noted that a finite ambient graph of $\varepsilon = 0$ links still fails to reproduce non-commuting adjacent-loop depth-2 nested graphs.
  - **Integer $\varepsilon \ge 1$ with $I_a = I_b = j$ ($\delta_a = \delta_b = 0$)**: Exact ratio $\frac{9}{8} + \frac{3}{8(2\varepsilon-1)(2\varepsilon+3)} \ge \frac{9}{8}$ in both channels (the unique finite-$\varepsilon$ setting where $R \to 1$ as $j \to \infty$).
  - **Half-integer $\varepsilon \in \mathbb{N} + \frac{1}{2}$ ($\delta_a,\delta_b \in \mathbb{Z}+\frac{1}{2}$)**: Computed and verified exact rational limits showing $R = 1 - \frac{\delta_a\delta_b}{\varepsilon(\varepsilon+1)} \neq 1$, that $\mathcal{K}_{\mathrm{1-loop}}$ can fall below $1$ (e.g., $27/32 = 0.84375$ at $\varepsilon=1/2$, $(\delta_a,\delta_b)=(+\frac{1}{2},-\frac{1}{2})$), and that $P_2/P_2^{\mathrm{gc}} = 1$ at $\varepsilon=3/2$, $(+\frac{1}{2},+\frac{1}{2})$, while all integer and half-integer branches converge to $\frac{9}{8}$ as $\varepsilon \to \infty$ ($1 \ll \varepsilon \ll j$).

---

## Request 3: Unambiguous state definitions for doubly degenerate $\hat{V}$ eigenspaces ($K_5$ spin-1, coherent states, & asymmetric spins)

- **Root cause diagnosed and fixed**: In the real intertwiner basis, the oriented volume matrix $\hat{Q}$ is purely imaginary, skew-symmetric, and irreducible tridiagonal ($\Delta i = \pm 1$), so its nonzero eigenvalues form strictly simple opposite-sign pairs $\pm q_r$ (by Perron–Frobenius after diagonal conjugation $D_{rr} = (-i)^r$), making every nonzero eigenvalue of $\hat{V} = \sqrt{|\hat{Q}|}$ strictly doubly degenerate. All eigenvectors in `verify.py` are now extracted exclusively from the **strictly simple** largest positive eigenvalue $+q_{\max}$ of $\hat{Q}$ (canonical phase $c_{i_{\min}} > 0$ real), its partner $|-q_{\max}\rangle = |+q_{\max}\rangle^*$, the unique real $(\hat{V}, \Pi_i)$ parity eigenstates $|v_{\max},+\rangle, |v_{\max},-\rangle$, or explicit basis states $|i=0\rangle, |i=1\rangle$ at $j=1/2$. Random unitary conjugation invariance $U\hat{Q}U^\dagger$ is verified inside `verify.py` to $1.97 \times 10^{-15}$.

### Old vs. New Quoted Values

| Benchmark / Quantity | Previous (Issue #12720, arbitrary $\hat{V}$-eigenvector) | Revised (Canonical non-degenerate definition) |
|---|---|---|
| **$K_5$ $j=1$, `nb=i1`: $R = c_2^{\mathrm{gp}}/c_2^{\mathrm{gc}}$** | `0.889004` (happened to pick $\|v_{\max},+\rangle$) | **`0.885417`** ($= 85/96$) on $\|\pm q_{\max}\rangle$; `0.889004` on $\|v_{\max},+\rangle$; `0.881830` on $\|v_{\max},-\rangle = \|i=1\rangle$; exact 2D range `[0.878243, 0.892590]` |
| **$K_5$ $j=1$, `nb=i1`: $c_4^{\mathrm{gp}}/c_4^{\mathrm{gc}}$** | `+1.376273` (varied to `1.418`, `1.449` across backends) | **`+1.412757`** on $\|\pm q_{\max}\rangle$; `+1.376273` on $\|v_{\max},+\rangle$; `+1.449242` on $\|v_{\max},-\rangle$; exact 2D range `[1.349903, 1.475612]` |
| **$K_5$ $j=1$, `nb=i1`: $\langle\hat{C}_s^4\rangle_{\mathrm{gp}}/\langle\hat{C}_s^4\rangle_{\mathrm{gc}}$** | `1.001147` | **`0.997767`** on $\|\pm q_{\max}\rangle$ ($\mathcal{K}_C = 1.272722$, $\mathcal{K}_V = 1.802072$); exact 2D range `[0.991042, 1.004491]` |
| **$K_5$ $j=1$, `nb=i1`: `adj/(R^2*GC)`** | `1.56836` | **`1.57624`** on $\|\pm q_{\max}\rangle$ |
| **$K_5$ $j=1$, exact $S_4$-symmetric LS / $\|+q_{\max}\rangle$ all 5 verts** | *(not previously computed)* | **$R = 8/9 = 0.888889$, $c_4^{\mathrm{gp}}/c_4^{\mathrm{gc}} = +1.469038$, $\langle\hat{C}_s^4\rangle_{\mathrm{gp}}/\langle\hat{C}_s^4\rangle_{\mathrm{gc}} = 0.987604$, $\mathcal{K}_V = +1.859251$, $\mathcal{K}_C = 1.249936$, `adj = 1.53399`** |
| **Coherent wavepacket ($\phi = 0$): GP $\langle\hat{C}_s\rangle$, $d\langle\hat{V}\rangle/dN\|_0$, leak** | `+0.000000`, `+0.086168`, `84.56%` | **`0.000000`, `0.000000`, `84.40%`** on $\|\pm q_{\max}(a,b)\rangle$ (exact zero drift at flat $\phi=0$) |
| **Coherent wavepacket ($\phi = \pi/4$): GP $\langle\hat{C}_s\rangle$, $d\langle\hat{V}\rangle/dN\|_0$, leak** | `+1.021626`, `+0.059140`, `79.08%` | **`+1.023979`, `+0.210870` (`-0.210870` on $\|-q_{\max}\rangle$), `79.15%`** |
| **Coherent wavepacket ($\phi = \pi/2$): GP $\langle\hat{C}_s\rangle$, $d\langle\hat{V}\rangle/dN\|_0$, leak** | `+1.444797`, `-0.006111`, `74.22%` | **`+1.448125`, `+0.298215` (`-0.298215` on $\|-q_{\max}\rangle$), `74.42%`** |
| **Asymmetric spins `(1,2,3,2)` same-sign fraction (Check 2)** | `0.14878` (arbitrary $\hat{V}$-eigenvector) | **`0.145603`** on $\|\pm q_{\max}\rangle$ (`0.159862` on $\|v_{\max},+\rangle$, `0.126611` on $\|v_{\max},-\rangle$) |
