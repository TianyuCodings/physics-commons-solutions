# Revision Log for PC-004376 (Issue #14951)

## Reviewers' Request Addressed

> **1.** Theorem 3 (Derivation, section 2, and Result item 4) claims $H_{\mathrm{tail}}(t; S_0) = \max(H_{\mathrm{su}}, 1/t)$ exactly for all $n_{\max}$, but the text only exhibits states attaining these two values, which shows $H_{\mathrm{tail}}$ is at least that maximum, while the bound on $|b_1|$ needs it to be at most that. Please supply the upper-bound argument (for example a dual certificate from the null constraints valid for all $J$ and $u$), or present Model 2 as a numerical bound at finite $n_{\max}$.

---

## Summary of How Request 1 Was Resolved

We resolved Request 1 with **both** a complete, airtight analytical/exact-rational dual upper-bound proof valid for **all** integer spins $J \in \mathbb{Z}_{\ge 0}$, **all** $u \in [0, 1]$, **all** $S_0 \ge 1$, **all** $t > 0$, and **all** $n_{\max} \ge n_0$ (for `Config A`), **and** a transparent finite-$n_{\max}$ primal–dual LP presentation with explicit $n_{\max}$-convergence checks (for TEK-constrained `Config B` and `Config C`).

### 1. Diagnosis of the Gap in the Previous Submission
- **Previous claim (`SOLUTION.md`, Result item 4 & Derivation Sec. 2, Theorem 3):** Asserted $H_{\mathrm{tail}}^{(A)}(t; S_0) = \max(H_{\mathrm{su}}, 1/t)$ *"exactly for all $n_{\max}\to\infty$"* using only two primal test states ($u \to 0^+$ attaining $1/t$, and the $su$-pole amplitude at $u=1$ attaining $H_{\mathrm{su}} = \frac{\log 512 - 6}{1 - \log 2} = 0.7766740598\ldots$).
- **Two issues identified:**
  1. Primal test states only establish the **lower bound** $H_{\mathrm{tail}}^{(A)}(t; S_0; n_{\max}) \ge \max(H_{\mathrm{su}}, 1/t)$, whereas the upper bound on $|b_1 m_\rho^2|$ requires an **upper bound** on $H_{\mathrm{tail}}^{(A)}(t; S_0; n_{\max})$.
  2. At every **finite** $n_{\max}$, $H_{\mathrm{tail}}^{(A)}(t; S_0; n_{\max})$ is in fact **strictly greater** than $\max(H_{\mathrm{su}}, 1/t)$ when $1/t < H_{\mathrm{tail}}$: explicitly, $H_0(1; n_{\max}) = 0.78640777$ at $n_{\max}=3$ ($+9.73\times 10^{-3}$ above $H_{\mathrm{su}}$), $0.78030158$ at $n_{\max}=4$, $0.77673591$ at $n_{\max}=5$ ($+6.19\times 10^{-5}$), $0.77667495$ at $n_{\max}=7$ ($+8.89\times 10^{-7}$), and $0.77667407$ at $n_{\max}=9$ ($+1.28\times 10^{-8}$). Moreover, neither `arXiv:2203.11950` nor `arXiv:2606.19420` contains an analytic all-$n_{\max}$ dual proof of $H_0(1; \infty) \le H_{\mathrm{su}}$.

### 2. New Rigorous Upper-Bound Proof (Dual Reduction Lemma + Exact Rational Certificates)
In the revised **Theorem 3** (`SOLUTION.md`, Derivation Sec. 2 & Result item 4), we prove:

1. **Dual Reduction Lemma (4-line analytic proof):** Any dual functional $(M, \{\lambda_i\}_{n_i \le n_0})$ with $F(J, u) = \sum_{n_i \le n_0} \lambda_i u^{n_i - 1} N_i(J)$ satisfying
   - (i) $M + F(J, u) \ge 0$ for all $J \in \mathbb{Z}_{\ge 0}\setminus\{1\}$ and $u \in [0,1]$,
   - (ii) $M + F(1, u) \ge u^2$ for all $u \in [0,1]$, and
   - (iii) $F(1, u) \ge 0$ for all $u \in [0,1]$
   immediately yields the shifted dual $P_J(u) = \max(M, 1/t) + F(J, u)$, proving
   $$H_{\mathrm{tail}}^{(A)}(t; S_0; n_{\max}) \le \max\!\left(M,\, \frac{1}{t}\right) \qquad \forall n_{\max} \ge n_0,\; \forall S_0 \ge 1,\; \forall t > 0,$$
   and hence (minimizing uniquely at $t^* = 1/M$)
   $$|b_1 m_\rho^2| \le \sqrt{M\, C_{-1}(\Lambda) + C_{+1}^{\mathrm{UV}}(\Lambda)} \qquad \forall n_{\max} \ge n_0.$$
2. **Closed-form pen-and-paper certificate at $n_0 = 3$ ($M_3 = \frac{81}{103} \approx 0.78640777$):**
   With exact rational multipliers $\lambda_{Y_{2,1}} = \frac{72}{515}$, $\lambda_{X_{3,1}} = \frac{17}{515}$, $\lambda_{Y_{3,1}} = -\frac{9}{1030}$, the integer quadratic $Q_J(u) = 2060[M_3 + F_3(J, u)]$ satisfies (i)–(iii) for **every** $J \in \mathbb{Z}_{\ge 0}$ and $u \in [0, 1]$ by elementary exact factorizations ($J=1$: $2060 F_3(1,u) = 8u(72-17u) \ge 0$ and $Q_1(u) - 2060 u^2 = 4(1-u)(405+549u) \ge 0$; $J=2$: $108(1-u)(15-u)$; $J=3$: $36(1-u)(45-19u)$; $J=4$: $20(9-16u)^2$) and strictly negative discriminants for all even $J \ge 6$ ($\Delta_J^{\rm even} = 27216 q (20-q) < 0$), all odd $J \ge 5$ ($\Delta_J^{\rm odd} = -27216 q^2 + 347328 q + 627264 < 0$), and $J \to \infty$ ($\Delta_\infty = -27216 < 0$). A matching exact rational primal ($w_1(1)=\frac{81}{103}, w_2(1)=\frac{1665}{12257}, w_3(1)=\frac{63}{1751}, w_4(\frac{9}{16})=\frac{512}{12257}$) proves exact equality $H_{\mathrm{tail}}^{(A)}(t; S_0; 3) = \max(\frac{81}{103}, 1/t)$.
3. **Exact rational Sturm + Bernstein-in-$1/q$ certificates at $n_0 = 5$ and $n_0 = 7$:**
   Using exact polynomial representations of $N_i(J)$ in $q = J(J+1)$ for each parity, we prove strict positivity of $P_J(u)$ for **all** $J \ge J_0$ via exact Bernstein-basis expansion in $\varepsilon = 1/q \in [0, \varepsilon_0]$ paired with exact rational Sturm chains in $\tau = q u \in [0, \infty)$, and for all finite $J < J_0$ via exact rational Sturm chains in $u \in [0, 1]$ (pure `fractions.Fraction` arithmetic, zero floating-point rounding, zero spin cutoff, verified in $0.18\,\mathrm{s}$ in `verify.py` CHECK 3):
   - $n_0 = 5$ ($J_0 = 10$, 10 rational multipliers, $\mathrm{den} \le 10^6$): $M_5 = \frac{38837}{50000} = 0.77674$ ($\sqrt{M_5/H_{\mathrm{su}}} = 1.00004245$).
   - $n_0 = 7$ ($J_0 = 16$, 21 rational multipliers, $\mathrm{den} \le 10^{10}$): $M_7 = \frac{194169}{250000} = 0.776676$ ($\sqrt{M_7/H_{\mathrm{su}}} = 1.000001249$).
   Combined with the $su$-pole primal lower bound, this rigorously sandwiches $H_{\mathrm{tail}}^{(A)}(t; S_0; n_{\max})$ for all $n_{\max} \ge 7$, $S_0 \ge 1$, $t > 0$ into $[\max(H_{\mathrm{su}}, 1/t),\, \max(M_7, 1/t)]$, narrowing the $n_{\max}\to\infty$ constant to $[0.77667406, 0.77667600]$.
4. **TEK-constrained Model 2 (`Config B` and `Config C`):** Explicitly labeled as finite-$n_{\max}$ primal–dual LP bounds (evaluated at $n_{\max}=9$, continuously dual-certified at $n_{\max}=7$), with explicit monotonic convergence verified across $n_{\max} \in \{3, 5, 7, 9\}$ (e.g., `Config B` at $\Lambda/m_\rho = 1.7$: $1.5559 \to 1.5351 \to 1.5314 \to 1.5303$).

---

## Old vs. New Numbers & Narrowed Claims

### Model 2 `Config A` Upper Bound on $|b_1 m_\rho^2|$ (5L FOPT, BC+GMOR $f_\pi/(m_\rho\sqrt{N})=0.07078$)

| $\Lambda/m_\rho$ | Previous (unproved $H_{\mathrm{su}}$ formula) | Revised: $n_0=3$ Pen-and-Paper ($M_3=\frac{81}{103}$, all $n_{\max}\ge 3$) | Revised: $n_0=5$ Exact-$\mathbb{Q}$ ($M_5=\frac{38837}{50000}$, all $n_{\max}\ge 5$) | Revised: $n_0=7$ Exact-$\mathbb{Q}$ ($M_7=\frac{194169}{250000}$, all $n_{\max}\ge 7$) | Numerical LP ($n_{\max}=9$) |
|---:|---:|---:|---:|---:|---:|
| 1.200 | $1.3267$ | $1.3320$ | $1.3267$ | $1.3267$ | $1.3267$ |
| 1.400 | $1.3993$ (prev Table 3 rounded `1.400`) | $1.4060$ | $1.3994$ | $1.3993$ | $1.3993$ |
| 1.700 | $1.5703$ (prev Table 3 rounded `1.571`) | $1.5789$ | $1.5704$ | $1.5703$ | $1.5704$ |
| 2.000 | $1.7783$ (prev Table 3 rounded `1.778`) | $1.7887$ | $1.7784$ | $1.7783$ | $1.7784$ |
| 2.412 | $2.0908$ (prev Table 3 rounded `2.091`) | $2.1034$ | $2.0909$ | $2.0908$ | $2.0908$ |
| 3.000 | $2.5588$ (prev Table 3 rounded `2.559`) | $2.5746$ | $2.5590$ | $2.5589$ | $2.5589$ |

### Minor Audit Fixes & Tightened Precision Consistency
- **Narrowed claims:** Removed the unproved claim that $H_{\mathrm{tail}}^{(A)} = \max(H_{\mathrm{su}}, 1/t)$ holds *"exactly for all $n_{\max}$"*, explicitly distinguishing the rigorously proved upper bounds $M_3, M_5, M_7$ (for all $n_{\max} \ge n_0$) from the $su$-pole primal lower bound $H_{\mathrm{su}}$ and the finite-$n_{\max}$ TEK Model 2 LP bounds. Also removed the word *"exact"* where applied to truncated 5-loop pQCD series (retaining *"exact"* strictly for algebraic identities, Schur complement, Theorems 1–2, LO OPE vanishing, and exact rational certificates in Theorem 3).
- **Tightened LP tolerances (`n_u_in=18, n_u_out=14`, `xatol=1e-3`) and verbatim table sync:** Eliminated $\pm 0.001$ rounding drifts between `SOLUTION.md` and `verify.py` (e.g., 1-loop baseline at $\Lambda/m_\rho=1.24$: $[0.652, 0.992] \to [0.652, 0.994]$; `Config A` 1-loop BC+GMOR $\Lambda_{\min}/m_\rho$: $1.231 \to 1.230$; `Config A` 5L FOPT at $\Lambda=1.7$: $[0.185, 1.155] \to [0.184, 1.155]$; `Config B` 5L FOPT at $\Lambda=1.7$: $[0.190, 1.139] \to [0.189, 1.139]$; PDG 5L crossing $\Lambda_{\mathrm{cross}}/m_\rho$: $1.595 \to 1.594$).
- **GTB $\bar\ell_{6,\infty}$ + GTB $f_\pi$ benchmark:** Aligned to GTB's own stated pion mass $m_\pi = 140\,\mathrm{MeV}$ (`arXiv:2611.16824`, line 1214) rather than $139.57\,\mathrm{MeV}$, changing $1.129 \pm 0.285 \to 1.124 \pm 0.285$ ($\langle r_\pi^2\rangle m_\rho^2: 6.78 \to 6.74$), now directly verified in `verify.py` CHECK 8.
- **`Lam=1.000` dual check:** Replaced the previous cutting-plane dual violation (`viol = 3.1e-01` at $\Lambda = 1.000$ in old `verify.py` CHECK 3) with exact rational certification (`CERT_N7`, zero violation).
- **`## Sources` audit:** Removed the unopened PDG 2024 entry from the list of opened sources (retaining the citation via `arXiv:2606.19420` Eq. (4.22) in the text/header) so that all 12 listed sources were directly downloaded and verified from their LaTeX/data files.
- **Verification script coverage & runtime:** Expanded `verify.py` to 8 checks reproducing **every** number in `SOLUTION.md` and `CHANGES.md` (including all columns of Tables 1–3, all crossing scales, exact rational Sturm/Bernstein proofs for Theorem 3, and both continuum and lattice-$E(p)$ DeGrand fits), included the full verbatim `verify.py` output in `## Verification`, and accelerated execution using dual simplex (`highs-ds`) and a $\le 16$-worker `ProcessPoolExecutor` with single-threaded BLAS, reducing runtime from `376.50 s` (previous script on this host) to **`23.77 s`** under `python3 -B -W error` (exit code `0`, zero warnings).
- **Referee audit polish:** Fixed the measure normalization typo in `SOLUTION.md` Sec. 2 ($w_J(u) = \frac{1}{g_{1,0}}\frac{n_J}{\pi}\rho_J^{(4\pi)}(1/u)\,du$), the odd-$J$ discriminant root ($q_+ \approx 14.366$, previously `14.374`), the $K_{+1}^{\rm UV}$ LO OPE contour exponent ($e^{-id\theta}$ in `SOLUTION.md` Sec. 3 and `verify.py` CHECK 2), dynamic formatting of crossing-scale target labels in `verify.py` CHECK 8 (`1.2746` and `1.2318`), `6 * db1_gtb_dir` rounding ($7.39 \pm 1.34$), and removed all container-specific absolute paths.

---

## File & Section Changes

- **`SOLUTION.md`:**
  - `## Result` (items 1–5): Rewrote item 4 around the Dual Reduction Lemma and exact rational certificates $M_3 = \frac{81}{103}$, $M_5 = \frac{38837}{50000}$, $M_7 = \frac{194169}{250000}$ plus finite-$n_{\max}$ TEK Model 2 bounds; synced all numbers to `verify.py`; tightened wording on 5-loop pQCD.
  - `## Claim`: Updated Model 2 description to reflect exact-rational all-$J$/all-$u$ dual certificates for `Config A` and finite-$n_{\max}$ dual-certified bounds for `Config B`/`C`.
  - `## Derivation` (Sec. 2, Theorem 3 & Table 3): Added explicit formulas for $Y_{2,1}, X_{3,1}, Y_{3,1}$; completely rewrote Theorem 3 with the 4-line Dual Reduction Lemma proof, complete pen-and-paper integer proof for $M_3 = \frac{81}{103}$ plus matching rational primal, exact Bernstein-in-$1/q$ + Sturm-in-$\tau$ method and explicit multipliers/values for $M_5$ and $M_7$, and explicit finite-$n_{\max}$ convergence statement for TEK Model 2; updated Tables 2–3 to match `verify.py` verbatim.
  - `## Verification`: Updated check summaries to all 8 checks and embedded the complete verbatim `verify.py` output (`23.77 s`, exit code `0`, zero warnings under `-W error`).
  - `## Sources`: Restricted strictly to the 12 downloaded and opened arXiv sources with full URLs, arXiv IDs, and DOIs.
  - `## Comparison with known results`: Synced crossing scales, GTB ($\bar\ell_{6,\infty}$+GTB $f_\pi$) value, Model 2 references, and GitHub issue `#14951` status.
- **`verify.py`:**
  - Added pure-`Fraction` exact polynomial arithmetic, exact $q$-polynomial builder for $P_J^{(r)}(1)$ and $N_i(J)$, exact Sturm root-counting (`is_strictly_positive_exact`), exact multivariate Bernstein-in-$1/q$ tail certification (`bernstein_tau_polys_exact`), and hardcoded exact rational certificates `CERT_N3`, `CERT_N5`, `CERT_N7` verified in new CHECK 3.
  - Added full reproduction of Tables 1–3, all crossing scales $\Lambda_{\mathrm{cross}}/m_\rho$, Model 2 `Config B` $n_{\max}$-convergence, overlap TEK & 1-loop baseline $b_1$ bounds, and lattice-$E(p)$ DeGrand fit.
  - Enforced single-threaded BLAS environment variables, dual simplex (`highs-ds`), and a single shared `ProcessPoolExecutor` capped at `min(16, cpu_count)` ($\le 32$).
- **`CHANGES.md`:** Added this revision log.
