# Summary of Changes for PC-006241 (Revision Round 2 of Issue #11833)

This revision addresses both numbered reviewer requests in Revision Round 2 (`<!-- pc-intake:revision-2 -->`) on issue `#11833` (`OpenRSI-Foundation/physics-commons`), eliminates GitHub field truncation by bringing all synced sections strictly under their issue character limits while moving all detailed equations into `## Derivation`, replaces `PC-006241/README.md` completely so the linked folder page is 100% consistent with `submission/SOLUTION.md` and `submission/verify.py`, and accelerates `verify.py` (with zero dropped checks) from `162.99s` to **`80.08s`** (exit 0, zero warnings, offline from `/tmp` under `env -i PATH="$PATH" python3 -W error` on Python `3.12.16`, NumPy `2.2.6`, SciPy `1.15.3`).

---

## Revision Round 2 — Reviewer Requests Addressed

### Reviewer Request 1: Correct the Description of Reiterer (`arXiv:1912.03110`) Across All Issue Fields, Comparison Table, `SOLUTION.md`, and `README.md`

> *"Please correct the description of Reiterer (arXiv:1912.03110) in the issue fields 'Which open part does this address?' and 'Earlier submissions this builds on' (including the comparison table) and in PC-006241/README.md, which still call that work non-constructive, existence and uniqueness only, and without an algorithm for g; the corrected wording in submission/SOLUTION.md can be used."*

**Root cause found on issue `#11833`:** In Revision Round 1, only `Result` and `Materials` were updated on GitHub (and `Result` was truncated mid-equation at `3,500` chars because Round 1's `## Result` was `11,909` chars), leaving `Which open part does this address?`, `Earlier submissions this builds on` (with its comparison table), `Sources used`, and `PC-006241/README.md` stuck at the Round-0 text (and truncated at `1,500` / `2,500` / `3,000` chars respectively).

**Changes made:**
1. **Verified every Reiterer (`arXiv:1912.03110v2`) reference directly from the downloaded LaTeX source (`GerstenhaberBV_arxiv_may7_2019.tex`):** confirmed Theorem 3, Corollary 5, Lemma 9 / Eq. `(3.3)`, Lemma 10 / Footnote `38`, Lemma 13, Theorem 15 / Eqs. `(5.7)`–`(5.8)`, Sec. 6.1 / Eq. `(6.4)`, Footnote `12`, Sec. 6.2 / Lemma 17 / Eqs. `(6.19)`–`(6.21)` / Footnote `92`, Sec. 1 Question 3, and Appendix C (Mathematica code).
2. **Eliminated all stale characterizations of Reiterer (`1912.03110`) everywhere:** Zero occurrences of calling `1912.03110` "non-constructive", "existence and uniqueness only", or "without an algorithm for $g$" remain in `SOLUTION.md`, `README.md`, `verify.py`, or any replacement block below. All four locations accurately credit Reiterer with a definite inductive construction of all flat-space $\theta_n$ in Sec. 6.1 (unique given $h$ under Eq. `(6.4)`), Appendix C Mathematica code at small arity (run to arity $\ge 6$), and an inductive left-to-right cobar homotopy $g$ and local color-dual numerators in Sec. 6.2 (Lemma 17, Corollary 5), framing our work as an alternative ambient-isomorphism route.
3. **Eliminated GitHub issue field truncation:** Shortened the synced sections of `SOLUTION.md` strictly below GitHub's truncation thresholds while keeping every theorem, explicit formula ($\theta_2,\dots,\theta_5$, BV-cyclicity identity, 3-term 5-point BCJ formula), proof, and numerical check inside `## Derivation` and `## Verification`:
   - `## Result`: **`3,152` body chars** (`3,165` with header; strictly `< 3,200`, GitHub limit `3,500`).
   - `## Which open part`: **`1,481` body chars** (`1,503` with header; strictly `< 1,500` body and `< 2,200` total, GitHub limit `1,500`).
   - `## Comparison with known results`: **`2,310` body chars** (`2,344` with header; strictly `< 2,400`, GitHub limit `2,500`).
   - `## Sources`: **`1,798` body chars** (`1,812` with header; strictly `< 3,000`, restricted to the 7 directly downloaded and inspected arXiv sources + GitHub issues `#11833` and `#7845`).
4. **Provided exact ready-to-paste replacement text** for every issue field (Title, `Which open part does this address?`, `Earlier submissions this builds on`, `Claim`, `Result`, `Sources used`) in the section below.

---

### Reviewer Request 2: Replace `PC-006241/README.md` to Eliminate False Round-0 Claims on Theorem 3 and Unaveraged $g$

> *"Please update or replace PC-006241/README.md, the page shown for the linked folder, because it still gives the earlier proof of Theorem 3 (which relies on every $\Lambda_k$ being skew-adjoint, a statement your CHANGES.md says is false) and still presents the unaveraged contracting homotopy $g$ as $S_{r+1}$-equivariant (which SOLUTION.md says it is not); then point the issue to the new pinned commit."*

**Changes made:**
1. **Completely rewrote `submission/PC-006241/README.md`** (to replace `PC-006241/README.md` at the repository folder root and be pinned in the new commit):
   - Links explicitly to [`submission/SOLUTION.md`](submission/SOLUTION.md), [`submission/verify.py`](submission/verify.py), and [`submission/CHANGES.md`](submission/CHANGES.md), matching the repository layout (`PC-006241/README.md` + `PC-006241/submission/`).
   - **Theorem 3:** Removed the false Round-0 argument claiming every $\boldsymbol{\Lambda}_k(u)$ is skew-adjoint/symplectic; replaced it with the proved flat-connection pairing pullback $\Omega_u(\phi) := J_{-u}(\phi)^* J_u(\phi) \equiv \mathrm{Id}$ over a graded-commutative ring $\mathcal{R}$, explicitly noting that individual Koszul/$\boldsymbol{\Lambda}_k$ pieces (such as $\boldsymbol{\Lambda}_2(0) = F_2$) are *not* cyclic (`min|lhs+-rhs| = 2.21e-01`) and that loop-level quantization/anomalies in Reiterer's Question 3 remain open.
   - **Proposition 4 ($g_{\mathrm{raw}}$ vs $g_{\mathrm{eq}}$):** Removed the false Round-0 claim that the unaveraged base homotopy $g_{\mathrm{raw}}$ is $\mathbb{S}_{r+1}$-equivariant; explicitly contrasts non-equivariant $g_{\mathrm{raw}}$ (`[R, g_raw] = 3.06e-01` on $\mathcal{K}_3$, `4.32e-01` on $\mathcal{K}_4$, causing `2.13e-02` / `1.37e-02` relabelling errors at $n=6$) with the $S_{r+1}$-averaged nilpotent projection $g_{\mathrm{eq}} := g_{\mathrm{av}} u g_{\mathrm{av}}$ + canonical parity transport $D(\mathbf{p})$ (`[R, g_eq] <= 5.0e-16`, reducing $n=6$ relabelling errors to `1.83e-15` / `1.64e-15`, and clarifying $S_{n-1}$-equivariance vs full $S_n$ crossing).
   - **Theorem 1(1), $\mathbb{CP}^2$ scope, and verification numbers:** Replaced the stale Round-0 Theorem 1(1) separate-vanishing claim with the exact combined $\mathcal{O}(u^2)$ Maurer–Cartan identity $[d_\#, g_1] + [h_\#, f_1] + \frac{1}{2}[f_1, [d_\#, f_1]] = 0$, explicitly stated the $\mathbb{CP}^2$ 3-jet test scope (linear operators + arity 2 & 3; $n \ge 4$ analytic only), replaced the stale Round-0 comparison table and 15-source list, and updated all numerical results to match the finalized `verify.py` output (`80.08s`).
2. **Optimized `verify.py` without removing any check (`162.99s -> 80.08s`):**
   - Added exact degree/row-degree cutoffs, canonical graded-symmetric memoization, affine $k$-linearization of $d_\#, h_\#, h$, and non-duplicate pairing in Depth 0; tensorized 35-monomial 3-jet multiplication on $\mathbb{CP}^2$; and decomposed the cobar momentum matrix $Q$ linearly into precomputed momentum-independent sparse CSR basis matrices $Q^{(a,b)}$ with $O(\mathrm{nnz})$ parity conjugation and sparse CSR transitions.
   - Re-verified offline from `/tmp` via `env -i PATH="$PATH" python3 -W error /workspace/submission/PC-006241/verify.py` on Python `3.12.16`, NumPy `2.2.6`, SciPy `1.15.3`: **exit 0, zero warnings, `80.08s`** (all residuals and before/after diagnostics match `SOLUTION.md` and `README.md` verbatim).

---

## Updated GitHub Issue & Repository Fields

The blocks below are exact, ready-to-paste replacements for GitHub issue `#11833` and `PC-006241/README.md` (with every field strictly within GitHub's character limits so nothing is truncated). After pushing `submission/PC-006241/{SOLUTION.md,verify.py,CHANGES.md}` to `PC-006241/submission/` and `submission/PC-006241/README.md` to `PC-006241/README.md`, update `### Materials` on issue `#11833` to point to the new pinned commit URL (`https://github.com/TianyuCodings/physics-commons-solutions/tree/<NEW_COMMIT_SHA>/PC-006241`) and comment `/recheck`.

### Issue Title

```text
[PC-6241] Solution: Alternative cyclic shallow BV-infinity algebra on the 4D Yang-Mills complex with S_{n-1}-equivariant local BCJ numerators (closed form n=4,5; checked to n=6)
```

### `### Which open part does this address?` (`1,481` chars)

```markdown
PC-006241 seeks an explicit $\mathrm{BV}_\infty^\Box$-algebra on the 4D pure YM complex, identity checks, and local color-dual tree numerators for all multiplicities and helicities.

- **Reiterer (`1912.03110`)** gave a definite inductive construction of all flat-space $\theta_n$ on $\mathfrak{a}$ (Sec. 6.1, unique given $h$, Eq. (6.4)), App. C Mathematica code ($\ge 6$), and an inductive cobar homotopy $g$ and local color-dual numerators (Sec. 6.2, Lemma 17, Cor. 5); open were an ambient strict $\mathrm{BV}^\Box$ iso route, cyclic pairing (Sec. 1 Q3), curved spaces, and an explicit $S_{r+1}$-equivariant matrix $g$ with multi-pt evaluations.
- **Bonezzi et al.** gave the ambient iso for **SDYM** (`2612.06426`) and arity $\le 3$ on $D$-dim superforms $\mathcal{K}$ (`2212.04513`, `2601.02478`). **Borsten et al. (`2608.15393`)** built a 6th-order ghost-sector Koszul operator.

**Advances:** (1) alternative ambient-iso route on 4D YM $\mathfrak{a}$ (Koszul braces $n\le 5$, PDE recursion all $n$, checked $n\le 6$); (2) all-arity $\theta_n$ cyclicity & $b_n$ BV-cyclicity (algebraic Q3); (3) curved parallel-$\omega_+$ 4-manifolds ($\mathbb{CP}^2$ 3-jets: linear + arity 2,3); (4) explicit $S_{r+1}$-equivariant $g_{\mathrm{eq}}=g_{\mathrm{av}}ug_{\mathrm{av}}$, 5-pt formula, verified $S_{n-1}$-equivariant 6-pt NMHV numerators.

**Open:** Lorentz non-invariance of $h$ (Lemma 10); $D$-dim $\mathcal{K}$ ($n\ge 4$); non-parallel-$\omega_+$ spaces; loops; $S_n$ crossing.
```

### `### Earlier submissions this builds on` (`2,310` chars)

```markdown
| Work | Complex | Higher $\mathrm{BV}_\infty^\Box$ Ops | Curved Space | Cyclic Pairing | Local BCJ Numerators |
|---|---|---|---|---|---|
| Reiterer (`1912.03110`) | 4D YM ($\mathfrak{a}$) | Definite inductive construction, Sec. 6.1 (unique given $h$, Eq. (6.4)); App. C Mathematica code ($\ge 6$) | Flat $\mathbb{R}^{1,3}$ | Open (Sec. 1 Q3) | Inductive left-to-right cobar $g$ (Sec. 6.2, Lemma 17, Cor. 5); no matrix $g$ or multi-pt eval |
| Bonezzi et al. (`2212.04513`, `2601.02478`) | $D$-dim YM ($\mathcal{K}$) | Explicit to arity 3 only | Flat $\mathbb{R}^D$ | Partial (metric) | 4-pt only |
| Borsten et al. (`2608.15393`) | $d$-dim 1st-ord YM | 6th-order Koszul $\mathsf{b}$ (no $\mathrm{BV}_\infty^\Box$ homotopies) | Parallel non-null 2-form | No | Ghost sector only (empty on gluons) |
| Bonezzi et al. (`2612.06426`) | 4D **SDYM** | All-orders coalgebraic iso (Koszul braces $n\le 5$, App. A) | Riemannian $M_4$ | No | SDYM only |
| PC-6932 `#7845` | $\Omega^\bullet(\mathbb{R}^{D|1})$ | Arity-3 shift only | Flat $\mathbb{R}^D$ | No | 4-pt only |
| **This work (PC-006241, rev. of `#11833`)** | **4D YM ($\mathfrak{a}$)** | **Ambient-iso route: Koszul braces ($n\le 5$) + PDE recursion (all $n$; checked $n\le 6$)** | **Parallel non-null SD $\omega_+$ 4-manifolds ($\mathbb{CP}^2$ 3-jets to arity 3)** | **Proved all-arity $\theta_n$ cyclicity & $b_n$ BV-cyclicity (loops open)** | **Explicit $S_{r+1}$-equivariant $g_{\mathrm{eq}}=g_{\mathrm{av}}ug_{\mathrm{av}}$, closed-form $n=4,5$, verified $S_{n-1}$-equivariant $n\le 6$ NMHV** |

- **Earlier submissions:** `#11833` is the prior version of this submission (no other PC-6241/PC-006241 submissions; sister `#7845` on PC-6932 is arity 3 on $\Omega^\bullet(\mathbb{R}^{D|1})$).
- **Relation to Reiterer (`1912.03110`):** Not the first construction—Reiterer gave a definite inductive construction of all $\theta_n$ (Sec. 6.1), App. C Mathematica code, and an inductive cobar homotopy $g$ and local numerators (Sec. 6.2, Cor. 5). We give an alternative ambient-iso route (extending `2612.06426` from SDYM to full 4D YM) with Koszul braces ($n\le 5$) and PDE recursion, proved all-arity cyclicity, curved-space extension, explicit $S_{r+1}$-equivariant matrix $g_{\mathrm{eq}}$, 5-pt formula, and verified $S_5$-equivariant 6-pt NMHV numerators.
```

### `### Claim`

```text
improvement of the published record
```

### `### Result` (`3,152` chars)

```markdown
We give an alternative construction of the cyclic shallow $\mathrm{BV}_\infty^{\Box_{\mathrm{HdR}}}$-algebra on the 16-component first-order BV complex $\mathfrak{a}=\tilde{\mathfrak{a}}_\#/\mathfrak{I}$ of 4D pure Yang–Mills theory, with an all-arity cyclicity proof, curved-space extension, explicit $S_{r+1}$-equivariant cobar homotopy, and verified local BCJ numerators through 6-pt NMHV:

1. **Ambient strict $\mathrm{BV}^\Box$-algebra & linear iso (Thm. 1):** On any oriented 4-manifold $(M_4,g)$ with a parallel non-null self-dual 2-form $\omega_+$ ($\nabla\omega_+=0$, $\star\omega_+=\sigma\omega_+$, $\omega_+\wedge\omega_+=2\sigma\,\mathrm{vol}_g$; covering $\mathbb{R}^{1,3}$, $\mathbb{R}^4$, Kähler 4-manifolds e.g. $\mathbb{CP}^2$, and $\Sigma_{1,1}\times\Sigma_{2,0}$), algebraic maps $f_1,g_1$ on $\mathfrak{a}_\#=\Omega^\bullet(M_4)\otimes(\mathbb{C}\oplus\mathbb{C}\epsilon)$ obey $f_1^2=g_1^2=[f_1,g_1]=[\Box_{\mathrm{HdR}},f_1]=[\Box_{\mathrm{HdR}},g_1]=0$ and $[d_\#,g_1]+[h_\#,f_1]+\frac{1}{2}[f_1,[d_\#,f_1]]=0$. Thus $e^{u\mathbf{f}_1+u^2\mathbf{g}_1}$ conjugates $\mathbf{d}_\#+u\mathbf{h}_\#$ to $\mathbf{d}_\#+u\mathbf{h}$ ($h:=h_\#-[d_\#,f_1]$), with $h^2=0$, $[d_\#,h]=\Box_{\mathrm{HdR}}$, preserving $\tilde{\mathfrak{a}}_\#,\mathfrak{I}$.
2. **All-orders operations & descent (Thm. 2):** Extending `2612.06426` from SDYM to full 4D YM, $\boldsymbol{\Phi}_{\mathrm{tot}}(u)$ yields closed-form Koszul braces for $\theta_2,\dots,\theta_5$ and a PDE recursion for all $n\ge 2$ (checked to $n=6$, nonzero $\theta_6$ on $\mathfrak{a}$, $\theta_4|_{\mathfrak{a}^1}=0$), descending to $\mathfrak{a}$ and matching Reiterer (`1912.03110`, Thm. 3, Sec. 6.1) on $\mathbb{R}^{1,3}$ by uniqueness.
3. **All-arity cyclicity (Thm. 3):** Under $\langle x,y\rangle=\int_{M_4}(x\cdot y)|_\epsilon$ (rank $32\to 16$) with $c_z=c_w=\mp i$, $f_1^*=+f_1$, $g_1^*=-g_1$. Though individual Koszul/$\boldsymbol{\Lambda}_k$ pieces (e.g. $\boldsymbol{\Lambda}_2(0)=F_2$) are *not* cyclic, $\Omega_u(\phi):=J_{-u}(\phi)^*J_u(\phi)$ is regular at $u=0$ and equals $\mathrm{Id}$, proving strict cyclicity of all $\theta_n$ ($n\ge 2$) and BV-cyclicity of $b_n=[h,\theta_n]$ (strict on $\ker h$; loops open).
4. **$S_{r+1}$-equivariant cobar homotopy (Prop. 4):** Building on Reiterer (`1912.03110`, Sec. 6.2), averaging $g_{\mathrm{raw}}$ over $S_{r+1}$ and setting $g_{\mathrm{eq}}:=g_{\mathrm{av}}ug_{\mathrm{av}}$ with parity transport $D(\mathbf{p})$ restores $S_{r+1}$-equivariance ($\le 5.0\times 10^{-16}$ vs $4.32\times 10^{-1}$ for $g_{\mathrm{raw}}$ on $\mathcal{K}_4$), giving local $S_{n-1}$-equivariant numerators $N_T^{\mathrm{cobar}}$.
5. **Closed-form $n=4,5$ & verification:** We prove a 3-term 5-pt BCJ formula and check all claims offline in `verify.py` (`80.08s`, exit 0): Thm. 3 ($\le 2.29\times 10^{-16}$), flat $\mathfrak{a}$ to $n=6$ ($\le 8.2\times 10^{-14}$), $\mathbb{CP}^2$ 3-jets for linear + arity 2,3 ($\le 3.65\times 10^{-12}$; $n\ge 4$ analytic), and $n=4,5,6$ NMHV numerators (Jacobi $\le 5.26\times 10^{-15}$, $S_{n-1}$ relabel $\le 3.07\times 10^{-15}$, YM $\le 9.98\times 10^{-12}$, Ward $\le 3.05\times 10^{-14}$).
```

### `### Sources used` (`1,798` chars)

```markdown
Every source listed below was directly downloaded and examined in full LaTeX source:

- Michael Reiterer, *A homotopy BV algebra for Yang-Mills and color-kinematics*, arXiv:1912.03110 (2019; v2 2020), <https://arxiv.org/abs/1912.03110>.
- Zvi Bern and Jaroslav Trnka, *Snowmass TF04 Report: Scattering Amplitudes and their Applications*, arXiv:2210.03146 (2022), <https://arxiv.org/abs/2210.03146>.
- Roberto Bonezzi, Christoph Chiaffrino, Felipe Diaz-Jaramillo, and Olaf Hohm, *Gauge invariant double copy of Yang-Mills theory: the quartic theory*, arXiv:2212.04513 (2022; v2 2023), <https://arxiv.org/abs/2212.04513>.
- Zvi Bern, John Joseph M. Carrasco, Marco Chiodaroli, Henrik Johansson, and Radu Roiban, *Supergravity amplitudes, the double copy and ultraviolet behavior*, Handbook of Quantum Gravity (Springer, 2023), arXiv:2304.07392 (2023), <https://arxiv.org/abs/2304.07392>.
- Roberto Bonezzi, Christoph Chiaffrino, Olaf Hohm, and Maria Foteini Kallimani, *Color-kinematics duality from an algebra of superforms*, arXiv:2601.02478 (2026), <https://arxiv.org/abs/2601.02478>.
- Leron Borsten, Dimitri Kanakaris, and Hyungrok Kim, *Higher-order analogues of colour-kinematics duality in first-order Yang-Mills Feynman diagrams*, arXiv:2608.15393 (2026), <https://arxiv.org/abs/2608.15393>.
- Roberto Bonezzi, Christoph Chiaffrino, Olaf Hohm, and Maria Foteini Kallimani, *Off-shell color-kinematics duality for self-dual Yang-Mills theory*, arXiv:2612.06426 (2026), <https://arxiv.org/abs/2612.06426>.
- OpenRSI-Foundation/physics-commons GitHub issues: previous submission issue `#11833` on `[PC-6241]` (<https://github.com/OpenRSI-Foundation/physics-commons/issues/11833>) and related sister issue `#7845` on PC-6932 (<https://github.com/OpenRSI-Foundation/physics-commons/issues/7845>).
```

### `PC-006241/README.md`

Replace `PC-006241/README.md` in the repository with the exact contents of `submission/PC-006241/README.md` (included verbatim below):

````markdown
# PC-006241: Explicit Kinematic Homotopy BV Algebra of 4D Pure Yang–Mills Theory

**Problem:** [PC-6241 · Explicit kinematic homotopy BV algebra of Yang–Mills theory](https://openrsi.foundation/openrsi-physics/#commons/p/PC-6241) (Issue [`#11833`](https://github.com/OpenRSI-Foundation/physics-commons/issues/11833), Revision Round 2)  
**Claim:** `improvement of the published record`

## Files in This Folder

- Full derivation, theorems, proofs, literature comparison, and verbatim verification log: [`submission/SOLUTION.md`](submission/SOLUTION.md)
- Standalone offline verification script (Python 3 stdlib + `numpy` + `scipy` only): [`submission/verify.py`](submission/verify.py)
- Revision summary and ready-to-paste GitHub issue fields: [`submission/CHANGES.md`](submission/CHANGES.md)

## Overview of Results

We give an alternative construction of the cyclic shallow $\mathrm{BV}_\infty^{\Box_{\mathrm{HdR}}}$-algebra on the 16-component color-stripped first-order Batalin–Vilkovisky (BV) field complex $\mathfrak{a} = \tilde{\mathfrak{a}}_\#/\mathfrak{I}$ of four-dimensional pure Yang–Mills theory, together with a proved all-arity cyclicity theorem, a curved-space extension, an explicit $S_{r+1}$-equivariant matrix cobar contracting homotopy, and verified manifestly local $S_{n-1}$-equivariant color-dual (BCJ) tree numerators through 6-point NMHV:

1. **Ambient strict $\mathrm{BV}^{\Box_{\mathrm{HdR}}}$-algebra and linear isomorphism (Theorem 1):** On any oriented 4-manifold $(M_4, g)$ admitting a covariantly constant, non-null self-dual 2-form $\omega_+$ ($\nabla\omega_+ = 0$, $\star\omega_+ = \sigma\omega_+$, $\omega_+ \wedge \omega_+ = 2\sigma\,\mathrm{vol}_g$; covering flat Minkowski $\mathbb{R}^{1,3}$, Euclidean $\mathbb{R}^4$, every Kähler 4-manifold including non-Ricci-flat $\mathbb{CP}^2$, and Lorentzian products $\Sigma_{1,1}\times\Sigma_{2,0}$), the $C^\infty(M_4)$-linear maps $f_1, g_1$ on the 32-component ambient complex $\mathfrak{a}_\# = \Omega^\bullet(M_4)\otimes(\mathbb{C}\oplus\mathbb{C}\epsilon)$ satisfy $f_1^2 = g_1^2 = [f_1, g_1] = [\Box_{\mathrm{HdR}}, f_1] = [\Box_{\mathrm{HdR}}, g_1] = 0$ and the exact combined $\mathcal{O}(u^2)$ Maurer–Cartan identity
   $$[d_\#, g_1] + [h_\#, f_1] + \tfrac{1}{2}[f_1, [d_\#, f_1]] = 0$$
   (where $[d_\#, g_1] + [h_\#, f_1]$ and $[f_1, [d_\#, f_1]]$ are individually nonzero on $\Omega^4\epsilon$ and cancel in this sum). Consequently, $\boldsymbol{\Phi}_1(u) = e^{u\mathbf{f}_1 + u^2\mathbf{g}_1}$ conjugates $\mathbf{d}_\# + u\mathbf{h}_\#$ to $\mathbf{d}_\# + u\mathbf{h}$ with $h := h_\# - [d_\#, f_1]$, obeying $h^2 = 0$, $[d_\#, h] = \Box_{\mathrm{HdR}}$, $h(\tilde{\mathfrak{a}}_\#) \subset \tilde{\mathfrak{a}}_\#$, and $h(\mathfrak{I}) \subset \mathfrak{I}$.

2. **Alternative all-orders construction & descent (Theorem 2):** Extending the ambient coalgebraic isomorphism method of Bonezzi–Chiaffrino–Hohm–Kallimani (`arXiv:2612.06426`, Sec. 3–4, App. A) from self-dual Yang–Mills to full 4D pure Yang–Mills, the depth-preserving coalgebra isomorphism $\boldsymbol{\Phi}_{\mathrm{tot}}(u)$ yields closed-form Koszul-brace expressions for $\theta_2, \theta_3, \theta_4, \theta_5$ and a formal-diffeomorphism PDE recursion for all $n \ge 2$ (verified explicitly through $n = 6$, confirming nonzero $\theta_6$ on physical $\mathfrak{a}$ and $\theta_4|_{\mathfrak{a}^1} = 0$). Theorem 2 proves by induction on arity and form degree that every $\theta_n$ and $b_n = [h, \theta_n]$ ($n \ge 2$) preserves both $\tilde{\mathfrak{a}}_\#$ and $\mathfrak{I}$ on all such flat and curved 4-manifolds. On flat $\mathbb{R}^{1,3}$, uniqueness in Reiterer (`arXiv:1912.03110`, Theorem 3 and Sec. 6.1, Eq. (6.4)) identifies these operations with those inductively constructed there.

3. **Proved all-arity cyclicity of $\theta_n$ and BV-cyclicity of $b_n$ (Theorem 3):** Under the canonical degree-$-3$ pairing $\langle x, y\rangle = \int_{M_4}(x\cdot y)|_\epsilon$ (descending non-degenerately from rank $32$ on $\mathfrak{a}_\#$ to rank $16$ on $\mathfrak{a}$) with symmetric constants $c_z = c_w = -i$ (Lorentzian) or $+i$ (Euclidean/Kähler), one has $f_1^* = +f_1$, $g_1^* = -g_1$, and $\langle hx, y\rangle = +(-1)^{|x|}\langle x, hy\rangle$. **Note:** Individual Koszul-brace and $\boldsymbol{\Lambda}_k$ pieces (such as $\boldsymbol{\Lambda}_2(0) = F_2$) are *not* individually cyclic ($\min|\langle F_2(x,y), z\rangle \pm \langle x, F_2(y,z)\rangle| = 2.21\times 10^{-1}$). Instead, Theorem 3 proves all-arity cyclicity over a graded-commutative ring $\mathcal{R}$ via the flat-connection pairing pullback $\Omega_u(\phi) := J_{-u}(\phi)^* J_u(\phi)$, showing that $\Omega_u(\phi)$ is regular at $u = 0$ with $\Omega_u(0) = \mathrm{Id}$ and $u\,\partial_v\Omega_u(\phi) = \Omega_u(\phi)\mathcal{T}_v(\phi) - \mathcal{T}_v(\phi)^*\Omega_u(\phi)$, whence $\Omega_u(\phi) \equiv \mathrm{Id}$ and $\mathcal{T}_v(\phi)^* = \mathcal{T}_v(\phi)$ to all orders. Polarizing yields strict cyclicity $\langle \theta_n(x_1,\dots,x_n), x_0\rangle = \langle x_1, \theta_n(x_2,\dots,x_n,x_0)\rangle$ for all $n \ge 2$ and the all-arity BV-cyclicity identity for $b_n = [h, \theta_n]$ (strictly cyclic on $\ker h$; loop-level quantization and anomalies in Reiterer `1912.03110` Sec. 1 Question 3 remain open).

4. **Explicit $S_{r+1}$-equivariant matrix cobar contracting homotopy & local BCJ numerators (Proposition 4):** Building on Reiterer's inductive left-to-right cobar construction (`arXiv:1912.03110`, Sec. 6.2, Lemma 17, Eqs. (6.19)–(6.21), Corollary 5), the unaveraged Euclidean-pseudoinverse base homotopy $g_{\mathrm{raw}}$ on $\mathcal{K}_r = \bigoplus_{p+q=r} A_{p,q}$ satisfies $g_{\mathrm{raw}}^2 = 0$, $u g_{\mathrm{raw}} + g_{\mathrm{raw}} u = I$, and $v g_{\mathrm{raw}} + g_{\mathrm{raw}} v = 0$, but is **not** $S_{r+1}$-equivariant for $r \ge 3$ ($\max_i\|[\rho(s_i), g_{\mathrm{raw}}]\|_\infty = 3.06\times 10^{-1}$ on $\mathcal{K}_3$, $4.32\times 10^{-1}$ on $\mathcal{K}_4$, causing $2.13\times 10^{-2}$ / $1.37\times 10^{-2}$ relabelling discrepancies in 6-point numerators). Averaging $g_{\mathrm{raw}}$ over $S_{r+1}$ via the sparse subgroup-coset chain $S_2 \le \cdots \le S_{r+1}$ to form $g_{\mathrm{av}}$ and projecting via
   $$g_{\mathrm{eq}} := g_{\mathrm{av}}\, u\, g_{\mathrm{av}},$$
   combined with canonical $O(\dim)$ diagonal Koszul parity-sign transport $D(\mathbf{p})$, satisfies $g_{\mathrm{eq}}^2 = 0$, $u g_{\mathrm{eq}} + g_{\mathrm{eq}} u = I$, $v g_{\mathrm{eq}} + g_{\mathrm{eq}} v = 0$, $\mathcal{D}(d)g_{\mathrm{eq}} + g_{\mathrm{eq}}\mathcal{D}(d) = \mathcal{D}(h)g_{\mathrm{eq}} + g_{\mathrm{eq}}\mathcal{D}(h) = 0$, and strict $S_{r+1}$-equivariance ($\le 5.0\times 10^{-16}$ through $\mathcal{K}_4$, $\dim = 1920$). The resulting cobar numerators $N_T^{\mathrm{cobar}}(x_1,\dots,x_{n-1}; x_n) := \langle x_n, \mathsf{p}(w_T^{\mathrm{gca}})\rangle$ are manifestly local, satisfy all kinematic Jacobi identities, obey strict $S_{n-1}$-equivariance in the input legs $\{1,\dots,n-1\}$ (full $S_n$ crossing symmetry involving root leg $x_n$ is not claimed), and reproduce all $(n-1)!$ color-ordered 4D pure Yang–Mills tree amplitudes. We also prove an explicit 3-term closed-form 5-point local BCJ formula (`submission/SOLUTION.md`, Derivation Sec. 5).

## Relation to Published Work

| Work | Complex | Higher $\mathrm{BV}_\infty^\Box$ Ops | Curved Space | Cyclic Pairing | Local BCJ Numerators |
|---|---|---|---|---|---|
| Reiterer (`1912.03110`) | 4D YM ($\mathfrak{a}$) | Definite inductive construction, Sec. 6.1 (unique given $h$, Eq. (6.4)); App. C Mathematica code ($\ge 6$) | Flat $\mathbb{R}^{1,3}$ | Open (Sec. 1 Q3) | Inductive left-to-right cobar $g$ (Sec. 6.2, Lemma 17, Cor. 5); no matrix $g$ or multi-pt eval |
| Bonezzi et al. (`2212.04513`, `2601.02478`) | $D$-dim YM ($\mathcal{K}$) | Explicit to arity 3 only | Flat $\mathbb{R}^D$ | Partial (metric) | 4-pt only |
| Borsten et al. (`2608.15393`) | $d$-dim 1st-ord YM | 6th-order Koszul $\mathsf{b}$ (no $\mathrm{BV}_\infty^\Box$ homotopies) | Parallel non-null 2-form | No | Ghost sector only (empty on gluons) |
| Bonezzi et al. (`2612.06426`) | 4D **SDYM** | All-orders coalgebraic iso (Koszul braces $n\le 5$, App. A) | Riemannian $M_4$ | No | SDYM only |
| PC-6932 `#7845` | $\Omega^\bullet(\mathbb{R}^{D|1})$ | Arity-3 shift only | Flat $\mathbb{R}^D$ | No | 4-pt only |
| **This work (PC-006241)** | **4D YM ($\mathfrak{a}$)** | **Ambient-iso route: Koszul braces ($n\le 5$) + PDE recursion (all $n$; checked $n\le 6$)** | **Parallel non-null SD $\omega_+$ 4-manifolds ($\mathbb{CP}^2$ 3-jets to arity 3)** | **Proved all-arity $\theta_n$ cyclicity & $b_n$ BV-cyclicity (loops open)** | **Explicit $S_{r+1}$-equivariant $g_{\mathrm{eq}}=g_{\mathrm{av}}ug_{\mathrm{av}}$, closed-form $n=4,5$, verified $S_{n-1}$-equivariant $n\le 6$ NMHV** |

## Reproduction & Verification Summary

Run offline with Python 3 standard library, `numpy`, and `scipy` only (no network access):

```bash
env -i PATH="$PATH" python3 -W error submission/verify.py
```

Verified on **Python `3.12.16`**, **NumPy `2.2.6`**, **SciPy `1.15.3`** from `/tmp`: **exit 0, zero warnings, runtime `80.08s`**:

- **Theorem 3 checks:** Universal Frobenius algebra $\mathbb{R}[x]/(x^4)$: $\max|\Omega_u(\phi) - I| = 2.22\times 10^{-16}$, cyclicity through $n = 6$ to $\le 7.9\times 10^{-16}$; $\mathbb{Z}$-graded Grassmann check on 32-dim $\mathfrak{a}_\#$ (odd + even coordinates): graded adjoint $\le 1.68\times 10^{-14}$, $|M_E^* - M_E| = 0.0\times 10^0$, $|\Omega_u(\phi) - I| \le 2.29\times 10^{-16}$ (vs `1.70`–`1.80` failure without the Koszul sign).
- **Flat-space $\mathfrak{a}_\# \to \mathfrak{a}$ (Lorentzian & Euclidean, $n = 2,\dots,6$):** Linear isomorphism and exact $\mathcal{O}(u^2)$ Maurer–Cartan identity $\le 8.91\times 10^{-16}$; PDE vs Koszul-brace agreement for $n=3,4,5$ to $\le 1.7\times 10^{-16}$; explicit non-cyclicity of $\boldsymbol{\Lambda}_2(0) = F_2$ (`2.21e-01`); subalgebra/ideal descent, strict cyclicity of $\theta_n$, BV-cyclicity of $b_n$, $[h, b_n] = 0$, and Depth $0$ through $n = 6$ (nonzero $\theta_6$ with $\|\theta_6\|_{\mathfrak{a}} = 3.03$ Lorentzian / $6.71$ Euclidean, all residuals $\le 8.2\times 10^{-14}$); Depth $-2$ coherence and Depth $-1$ homotopy Poisson through $N = 5$ ($\le 6.89\times 10^{-15}$).
- **Curved-space Fubini–Study $\mathbb{CP}^2$ (exact 3-jet Taylor arithmetic; explicit scope):** Verifies the linear operators $(d_\#, h_\#, h, \Box_{\mathrm{HdR}}, f_1, g_1)$ ($\le 2.57\times 10^{-13}$) **and** the arity-2 and arity-3 curved operations $(\theta_2, b_2, \theta_3, b_3)$ ($\le 3.65\times 10^{-12}$, with $|\theta_3| = 13.34$, Depth $-1$ at $n=3$ $2.01\times 10^{-14}$ vs $89.79$, Depth $0$ at $n=3$ $1.57\times 10^{-12}$ vs $840.74$). Arities $n \ge 4$ on curved space follow analytically from Theorems 1–3 and are not separately evaluated in 3-jet arithmetic.
- **Cobar contraction ($r = 1,\dots,4$) & BCJ numerators ($n = 4, 5, 6$ NMHV):** $g_{\mathrm{eq}}$ satisfies $g_{\mathrm{eq}}^2 = 0$, $u g_{\mathrm{eq}} + g_{\mathrm{eq}} u = I$, $v g_{\mathrm{eq}} + g_{\mathrm{eq}} v = 0$ ($\le 8.9\times 10^{-16}$), $[\rho(s_i), g_{\mathrm{eq}}] \le 5.0\times 10^{-16}$ (vs $4.32\times 10^{-1}$ for $g_{\mathrm{raw}}$), $\mathcal{D}(d)g_{\mathrm{eq}} + g_{\mathrm{eq}}\mathcal{D}(d) = \mathcal{D}(h)g_{\mathrm{eq}} + g_{\mathrm{eq}}\mathcal{D}(h) = 0$ (`0.0e+00`); closed-form $n = 4$ (`9.19e-16`) and 3-term closed-form $n = 5$ (`1.86e-14`); universal cobar numerators through 6-point NMHV (`---+++`, `-+-+-+`) achieve Jacobi residuals $\le 5.26\times 10^{-15}$, $S_{n-1}$-relabelling invariance $\le 3.07\times 10^{-15}$ (reducing $n=6$ `swap(0,1)` from `2.13e-02` to `1.83e-15` and `swap(1,2)` from `1.37e-02` to `1.64e-15`), Feynman-gauge Berends–Giele YM agreement $\le 9.98\times 10^{-12}$, and gauge/Ward invariance $\le 3.05\times 10^{-14}$.
````
