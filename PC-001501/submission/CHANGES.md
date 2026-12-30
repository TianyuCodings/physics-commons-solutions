# Summary of Revisions Addressing Reviewer Requests on Issue #11664 (PC-001501 — Revision Round 2)

This document records every change made across [SOLUTION.md](file:///workspace/submission/PC-001501/SOLUTION.md), [verify.py](file:///workspace/submission/PC-001501/verify.py), and [README.md](file:///workspace/submission/PC-001501/README.md) in response to the three numbered reviewer requests on `OpenRSI-Foundation/physics-commons` Issue `#11664` (Revision Round 2).

---

## Reviewer Request 1: Supply explicit definitions for massive $W_{ac}, W_{bd}, W_r$ and $D_j^{\mathrm{fin,BN}}$ in the Becher–Neubert scheme (converting from Catani-subtracted `arXiv:2509.08594`), or withdraw claims that Eq. (6.10) is explicit and complete

### 1.1 Exact Catani $\to$ Becher–Neubert (BN) conversion and closed-form $D_j^{\mathrm{fin,BN}}$ (`SOLUTION.md` Sec. 6.3, Eqs. (6.4)–(6.8); `verify.py` Module 9)
- **What was missing**: The previous Round 1 submission wrote $D_j^{\mathrm{fin,BN}} \equiv [\mathbf{C}_j^{\mathrm{coll}}(\epsilon) - \mathbf{T}_j^2 U_j^{\mathrm{sing}}(\epsilon)]_{\epsilon^0}$ without giving $\mathbf{C}_j^{\mathrm{coll}}(\epsilon)$ explicitly in the Becher–Neubert minimal-pole $\mathbf{Z}$ scheme (whereas `arXiv:2509.08594` defines $D_j$ for Catani-subtracted virtual remainders). In addition, Table 1 and text contained a typographical error writing $K = \frac{1}{4}\gamma_1^{\mathrm{cusp}}$ instead of $\gamma_1^{\mathrm{cusp}} = 8K$.
- **What we derived and added**:
  1. **Exact Catani–BN amplitude conversion** (Eqs. (6.4)–(6.6)): Starting from $|\mathcal{M}^{\mathrm{fin,BN}}\rangle = \mathbf{Z}^{-1}|\mathcal{M}\rangle$ and $|\mathcal{M}^{\mathrm{fin,Cat}}\rangle = (\mathbf{1} - a_2\mathbf{I}_{\mathrm{Cat}}^{(1)} - a_2^2\mathbf{I}_{\mathrm{Cat}}^{(2)})|\mathcal{M}\rangle$ (`hep-ph/9802439`, `arXiv:0903.1126`), we derived the exact finite matching operators $\mathbf{\Delta}_1 = \mathbf{I}_{\mathrm{Cat}}^{(1)} - \mathbf{Z}^{(1)}$ and $\mathbf{\Delta}_2 = \mathbf{I}_{\mathrm{Cat}}^{(2)} - \mathbf{Z}^{(2)} - \mathbf{\Delta}_1\mathbf{Z}^{(1)}$ (proving all $1/\epsilon^4\dots 1/\epsilon$ poles cancel in $\mathbf{\Delta}_2$, verified to $\le 6.26\times 10^{-13}$ in Module 9c), and fixed the cusp anomalous dimension ratio in Table 1 and Sec. 6 to exact $\gamma_1^{\mathrm{cusp}} = 8K$.
  2. **Closed-form $D_j^{\mathrm{fin,BN}}(E_j, E_{\max}, \mu)$** (Eqs. (6.7)–(6.8)): Matching the Catani-scheme elastic operator of `arXiv:2509.08594` Eqs. (3.15)–(3.17) against the BN elastic operator yields the exact closed-form relation
     $$D_j^{\mathrm{fin,BN}}(E_j, E_{\max}, \mu) = D_{f_j}^{\mathrm{Cat}}(E_j, E_{\max}, \mu) + K\,\Gamma_{j,f_j}^{(2),(1)} + \beta_0^{\mathrm{NSC}}\,\Gamma_{j,f_j}^{(2),(2)} + \mathbf{T}_j^2\,D_{T^2}^{\mathrm{BN}}(L_{\max}),$$
     with $D_{f_j}^{\mathrm{Cat}}$ from `arXiv:2509.08594` Eqs. (3.16)–(3.17) (full explicit formulas written out in Eq. (6.7b)–(6.7c) with $\Gamma_{j,f_j}^{(2),(k)}$ in Eq. (6.7d)) and exact generating identity
     $$D_{T^2}^{\mathrm{BN}}(L_{\max}) = \left[c_\Gamma^{-2}(\epsilon)\,\frac{2^{2\epsilon}(2E_{\max}/\mu)^{-4\epsilon}}{\epsilon^2}\,N_c(\epsilon)\,\delta(\epsilon)\right]_{\epsilon^0} + \frac{\pi^4}{72}\,C_A$$
     (all $L_{\max}^3$ terms cancel identically; verified to `1.42e-14` in Module 9a).
  3. **Exact massless $(0,0)$ BN dipole operator** (Sec. 6.3): Restored the exact $\widetilde{\mathbf{I}}_S(2\epsilon)$ angular integral (`arXiv:2310.17598` Eqs. (A.42)–(A.43), proving $\widetilde{\mathbf{I}}_S^{(1)} - 2\mathbf{I}_S^{(1)} = \sum_{n\ge 1}\frac{H_n}{n^2}(1-\eta_{ij})^n$ to `3.28e-15` in Module 9b) and the non-singular double-soft remainder $+2\,\mathrm{DS}^{\mathrm{fin}}_{ij}(\eta_{ij})$ from `arXiv:2509.08594` Eq. (3.14), plus the exact BN$\leftrightarrow$Catani imaginary-phase tripole shift $\mathbf{\Delta}_{\mathrm{tri}}^{\mathrm{Cat}\to\mathrm{BN}}$ (`-2 Im(Delta1)` commutator).
  4. **Independent 5-parton full-color matrix check (Module 9c)**: At arbitrary non-symmetric kinematics ($\eta_{ij} \neq 1$), our BN elastic operator matches `arXiv:2509.08594` + exact Catani$\to$BN conversion to machine precision:
     - $q\bar{q}\to q'\bar{q}'g$ ($4\times 4$): $\|\mathbf{\Delta}_2\text{ poles}\| = 1.92\times 10^{-13}$, rel $\|\mathrm{Sym}(\mathrm{Res})\| = 4.15\times 10^{-15}$, rel tripole shift err $= 4.17\times 10^{-15}$.
     - $gg\to q\bar{q}g$ ($10\times 10$): $\|\mathbf{\Delta}_2\text{ poles}\| = 6.26\times 10^{-13}$, rel $\|\mathrm{Sym}(\mathrm{Res})\| = 1.03\times 10^{-15}$, rel tripole shift err $= 1.03\times 10^{-15}$.

### 1.2 Explicit definitions and computations of massive $W_{ac}^{\mathrm{fin},i,\mathrm{massive}}, W_{bd}^{\mathrm{fin},i,\mathrm{massive}}, W_r^{i,\mathrm{massive}}$ (`SOLUTION.md` Sec. 6.4, Eqs. (6.9a)–(6.9c); `verify.py` Module 10)
- **What was missing**: Eq. (6.10) previously named $W_{ac}, W_{bd}, W_r$ without defining or computing them when massive emitters enter their soft sums.
- **What we derived and added**:
  1. **Exact $d$-dimensional pole extraction and finite integral definitions** (Sec. 6.4, Eqs. (6.9a)–(6.9c)): The outer index runs strictly over massless legs $i\in\mathcal{H}_0$ (matching dead-cone-excluded partitions $\sum_{i\in\mathcal{H}_0}\omega^{\mathfrak{m}i,\mathfrak{n}i} = 1$), while the inner soft-eikonal sum runs over **all** colored legs $k, l \in \mathcal{H} = \mathcal{H}_0 \cup \mathcal{H}_m$, **including diagonal massive self-eikonals** $k=l\in\mathcal{H}_m$ ($\rho_{II} = m_I^2/E_I^2 > 0$). Full-process color conservation extracts $N_c(\epsilon)$ and $N_k(\epsilon)$ strictly on $i\in\mathcal{H}_0$ (consistent with $D_I^{\mathrm{fin,massive}}\equiv 0$).
  2. **Printed typo exposed in `arXiv:2310.17598` Eq. (D.14) (Module 10a)**: Direct $d$-dimensional integration confirms $N_c(\epsilon)$ to `4.44e-16` and $N_k(\epsilon) = \frac{2\Gamma^2(1-\epsilon)}{\Gamma(1-2\epsilon)} - \frac{2^\epsilon\Gamma(1-\epsilon)\Gamma(1-2\epsilon)}{\Gamma(1-3\epsilon)}$ to `2.22e-16`, whereas `2310.17598` Eq. (D.14) printed $\Gamma(1-\epsilon)\Gamma(1-\epsilon)/\Gamma(1-3\epsilon)$ (error `2.78e-02`).
  3. **Collinear finiteness proof & numerical test (Module 10b)**: On $q\bar{q}\to t\bar{t}g$ ($4\times 4$) at $\theta_{i\mathfrak{m}} = 10^{-6}$, keeping massive legs $k,l\in\mathcal{H}_m$ in Eqs. (6.9a)–(6.9c) keeps all integrands finite ($\|\langle\mathcal{I}_{ac,bd}\rangle\| \le 3.96\times 10^{-4}$, $\|\langle\mathcal{I}_r\rangle\| \le 6.48\times 10^{-6}$); dropping massive legs breaks color conservation and induces a non-integrable $1/\theta$ divergence ($\|\langle\mathcal{I}_r\rangle\| \ge 1.06\times 10^{6}$, $>10^{11}\times$ larger).
  4. **Converged 2D quadrature on $q\bar{q}\to t\bar{t}g$ under two partition choices (Module 10c)**:
     - Partition $p=2$: $\|\mathbf{I}_{\mathcal{W}}^{\mathrm{fin,massive}}\| = 456.450389$ (48 vs 72 convergence `1.51e-11`);
     - Partition $p=3$: $\|\mathbf{I}_{\mathcal{W}}^{\mathrm{fin,massive}}\| = 417.857888$ (48 vs 72 convergence `1.65e-08`);
     - Partition difference $\|\mathbf{I}_{\mathcal{W}}(p=2) - \mathbf{I}_{\mathcal{W}}(p=3)\| = 62.546810$ (finite, cancelling against $\mathrm{d}\hat{\sigma}^{\mathrm{fr}} + \mathrm{d}\hat{\sigma}^{\mathrm{su}}$).

### 1.3 Withdrawal of "explicit and complete" overstatement for Eq. (6.10)
- Removed all wording claiming Eq. (6.10) is "explicit and complete" or "with every operator explicitly defined" in closed form. `## Result`, `## Claim`, and Sec. 6.5 now state plainly that Eq. (6.10) is **not** a closed-form analytic formula for general massive kinematics: practical $\mathcal{O}(\epsilon^0)$ evaluation combines closed-form analytic pieces ($D_j^{\mathrm{fin,BN}}$, massless dipoles, $\mathbf{I}_T^{(0)}$) with deterministic 2D angular quadrature (massive 1-loop soft-current remainders and $W_{ac}, W_{bd}, W_r$) and external published double-soft finite remainder inputs (`arXiv:2004.01663`, `arXiv:2504.20977`, `arXiv:2510.04778`).

---

## Reviewer Request 2: Sync `README.md` and GitHub issue metadata/sections with the revised `SOLUTION.md`

- **Rewrote [README.md](file:///workspace/submission/PC-001501/README.md) completely**: Replaced the stale Round-0 copy in the submission folder with a clean overview 100% synchronized with the revised `SOLUTION.md` and `verify.py`. Verified programmatically that **zero** stale claims remain in either `README.md` or `SOLUTION.md`:
  - Zero claims of "first NSC integration of the one-loop soft current" (`arXiv:1911.11524` Sec. D.3 is explicitly credited);
  - Zero references to "Theorems 1 and 2" or "Massive Dipole Collapse Theorem" (strictly Propositions 1–3 separating analytic proofs from numerical pole checks);
  - Zero claims of "smooth recovery of the massless finite remainder as $m \to 0$" or that the construction "reduces to `arXiv:2509.08594` as $m_I \to 0$" (explicitly states the color-diagonal mass-log shift $\mathbf{\Delta}_{\mathrm{mass}}^{(1)}$ in Eq. (3.4));
  - Zero unqualified claims of "proving complete NNLO pole cancellation" or that assembled massive $\mathcal{O}(\epsilon^0)$ remainders are verified.
- **Shortened all four issue-mirrored sections of `SOLUTION.md` below GitHub anti-truncation limits** (verified programmatically including headings) so the public issue body and its `Earlier submissions this builds on` / `Comparison with known results` text will update cleanly with zero mid-sentence truncation and zero stale claims:
  - `## Result`: `3366` body / `3377` with heading ($\le 3400$);
  - `## Which open part`: `1289` body / `1309` with heading ($\le 1400$);
  - `## Comparison with known results`: `2293` body / `2327` with heading ($\le 2400$);
  - `## Sources`: `2382` body / `2394` with heading ($\le 2700$).

---

## Reviewer Request 3: Stop describing assembled massive $\mathcal{O}(\epsilon^0)$ dipole remainders as verified (or compare them against an independent result) and audit mutation sensitivity

### 3.1 Honest relabeling of Modules 3c and 4c & withdrawal of verification claims for $P_{\{I,J\}}^{(0)}, P_{\{I,j\}}^{(0)}$
- **Why the previous test was blind**: The $\partial P^{(0)}/\partial L_{\max}$ check differentiates with respect to $L_{\max} = \ln(2E_{\max}/\mu)$, which annihilates every $L_{\max}$-independent additive finite constant imported from `arXiv:2504.20977` or `arXiv:2510.04778`.
- **What changed**:
  - In `SOLUTION.md` (`## Result`, `## Claim`, `## Verification`, `## Comparison with known results`), `README.md`, and `verify.py` (Modules 3c and 4c), we **stopped describing the assembled massive dipole remainders $P_{\{I,J\}}^{(0)}$ and $P_{\{I,j\}}^{(0)}$ as verified**.
  - Modules 3c and 4c now explicitly print `[PASS — poles only]` / `[PASS — evolution only]` for the pole and $\partial P^{(0)}/\partial L_{\max}$ assertions, and `[EVALUATED ONLY]` for the numerical $P_{\{I,J\}}^{(0)}, P_{\{I,j\}}^{(0)}$ values.
  - In Module 3c, we also resolved and explicitly documented the energy-cutoff difference for $H\to b\bar{b}$: `arXiv:1911.11524` Table 1 uses $E_4+E_5 < 2E_{\max}$ (no $\mathbf{I}_{\mathrm{EO}}$; poles $\le 2.99\times 10^{-5}$, $P^{(0)} = (-89.4747, +160.5960)$), whereas standard NSC (`arXiv:2004.01663`, `2510.04778`) uses $E_2 < E_1 < E_{\max}$ (with $\mathbf{I}_{\mathrm{EO}}$; poles $\le 1.91\times 10^{-9}$, $P^{(0)} = (-86.468178, +208.006126)$). Both cancel poles, and both finite constants are marked `[EVALUATED ONLY]`.

### 3.2 New genuinely independent $\mathcal{O}(\epsilon^0)$ checks & automated mutation-sensitivity audit
- **Module 1f (new)**: Built a self-contained $O(N^2)$ spectral Legendre Goncharov polylogarithm (GPL) evaluator directly implementing `arXiv:2004.01663` (`anc/results.m`) for back-to-back $(m,m)$ double-soft integrals:
  - Weight-4 shuffle identity check: `1.9e-15`;
  - Independent check of `arXiv:2510.04778` (corrected) poles across $\beta \in [0.08, 0.92]$: `(GG: 5.50e-11, QQ: 4.44e-15)`;
  - Independent check of $\mathcal{O}(\epsilon^0)$ against `arXiv:2004.01663` Eqs. (4.4)–(4.7) threshold expansions: `2.83e-08`;
  - Independent $\beta = 0.64$ back-to-back (`180°`) value `(+3.9979962, +0.0210619)` smoothly approaching `arXiv:2510.04778` Table 1 (`165.6°`): `(+3.9818443, +0.0226646)`.
- **Module 9 (new)**: Independent full-color 5-parton $\mathcal{O}(\epsilon^0)$ check of $D_j^{\mathrm{fin,BN}}, P_{\{i,j\}}^{(0),\mathrm{BN}}, \mathbf{I}_{\mathrm{tri}}^{\mathrm{fin,BN}}$ vs `arXiv:2509.08594` ($4\times 4$: `4.15e-15`; $10\times 10$: `1.03e-15`).
- **Module 10 (new)**: Independent $d$-dimensional quadrature check of $N_c(\epsilon), N_k(\epsilon)$ (`4.44e-16, 2.22e-16`), collinear-finiteness check (with vs without massive legs: `3.96e-04` vs `1.06e+06`), and converged 2D quadrature of massive $W_{ac}, W_{bd}, W_r$.
- **Automated mutation-sensitivity audit** (`/workspace/work/PC-001501/scratch_mutation_audit.py`, run under `python3 -W error`):
  - **Part A (8/8 claimed-verified $\mathcal{O}(\epsilon^0)$ components fail immediately on `+1e-3` to `+0.1` mutation)**:
    1. `D_{T^2}^{BN}` (`+0.01`): `AssertionError` in Module 9a (`max_err = 1.00e-02`);
    2. `I_S_tilde^(1)` (`+0.01`): `AssertionError` in Module 9b (`max_err = 1.00e-02`);
    3. `2004.01663` GPL `GG` (`+0.01`): `AssertionError` in Module 1f (`err = 1.00e-02`);
    4. `(m,m)` 1-loop soft $\mathcal{R}_1^{(0)}$ (`+0.1`): `AssertionError` in Module 1d (`rel_err = 4.07e-04`);
    5. `DELTA_G[2]` (`+0.01`): `AssertionError` in Module 1e (`err_g = 1.00e-02`);
    6. `(m,0)` 1-loop soft Eq. (4.5) $\epsilon^0$ (`+0.001`): `AssertionError` in Module 4b (`max_err = 1.00e-03`);
    7. `D_{T^2}^{Cat}` (`+0.01`): `AssertionError` in Module 9c (`rel_sym = 3.21e-05`);
    8. `K * Gamma_FSR^{(2),(1)}` (`+0.01`): `AssertionError` in Module 9c (`rel_sym = 1.66e-04`).
  - **Part B (transparent confirmation of evaluation-only boundary in Modules 3c/4c)**: Mutating `O_S_0 = 3.5712515 -> 999.0` shifts $P_{C_A}^{(0)}$ from `-6.181882` to `+989.246866` while the $\partial P^{(0)}/\partial L_{\max}$ check stays at `8.82e-10 < 1e-7`, directly reproducing the reviewer's finding and justifying the strict `[EVALUATED ONLY]` classification.

---

## Verification Runtime & Summary Comparison (Round 1 $\to$ Round 2)

- **Command**: `python3 -W error /workspace/submission/PC-001501/verify.py`
- **Round 1**: 8 modules, `33.13 s`, exit code 0.
- **Round 2**: **10 modules** (adding Module 1f, standard-NSC $H\to b\bar{b}$ in Module 3c, Module 9, and Module 10), **`70.95 s`**, **exit code 0**, **zero warnings** under `-W error`, Python 3 stdlib + `numpy` + `scipy` only, zero network calls.

---

## Updated Public Issue Metadata

- **Proposed Updated Issue Title**: `[PC-1501] Partial Result: Massive Extension of the General NNLO Nested Soft-Collinear Subtraction Framework (Operators, Pole Cancellations, Catani-to-BN Conversion & Errata)`
- **Claim Status**: `partial result`
- **Pinned Folder Sync Confirmation**: [README.md](file:///workspace/submission/PC-001501/README.md) has been rewritten from scratch and verified 100% synchronized with [SOLUTION.md](file:///workspace/submission/PC-001501/SOLUTION.md) and [verify.py](file:///workspace/submission/PC-001501/verify.py) (zero leftover Round-0 claims of "first NSC integration", "Theorems 1 and 2", smooth $m_I\to 0$ reduction to `arXiv:2509.08594`, or unqualified pole-cancellation / $\mathcal{O}(\epsilon^0)$ verification).
- **Issue Body / `Earlier submissions this builds on` Anti-Truncation Check**: All four issue-mirrored sections in `SOLUTION.md` are verified under their character limits (heading included) so the issue description and `Earlier submissions this builds on` (`## Comparison with known results`) update cleanly without truncation:
  - `## Result`: `3377 / 3400` chars
  - `## Which open part`: `1309 / 1400` chars
  - `## Comparison with known results`: `2327 / 2400` chars
  - `## Sources`: `2394 / 2700` chars
