# Summary of Revision Round 2 Addressing Reviewer Requests on Issue #11658 (PC-001338)

Every numbered point from Revision-2 Review Comment 4 on [`OpenRSI-Foundation/physics-commons#11658`](https://github.com/OpenRSI-Foundation/physics-commons/issues/11658) (`pc-intake:revision-2`, 2026-12-29) has been addressed across [`SOLUTION.md`](./SOLUTION.md), [`README.md`](./README.md), and [`verify.py`](./verify.py). Below we document each change (old vs. new text and numbers) and provide **complete, untruncated drop-in replacement Markdown blocks** to update GitHub Issue `#11658` (title, `### Which open part does this address?`, `### Earlier submissions this builds on` + comparison table, `### Result`, and `### Sources used`) as well as the pinned `PC-001338/README.md`.

---

## Request 1: Align Issue Title, `Which open part`, Comparison Table, and `README.md` with Revised `SOLUTION.md`

> *"1. Please update the issue title and the 'Which open part' section, including its comparison table, to match your revised SOLUTION.md: they still say 'Certified' with 15 significant digits and give the superseded values (for example N1=0.075573262265504 and C3pp=0.064062656513595), although CHANGES.md says the word was removed from the title."*

### Root cause & what changed
During Revision 1, `SOLUTION.md` and `verify.py` were updated, but the GitHub issue `#11658` title, `### Which open part does this address?`, `### Earlier submissions this builds on` (with comparison table), `### Sources used`, and the pinned repository file `PC-001338/README.md` remained on v1 (and parts of the issue body were truncated mid-sentence/mid-table). In Revision 2:
1. **Removed `"Certified"`, `"15 significant digits"`, and all superseded v1 values everywhere:**
   - **Old issue title:** `[PC-1338] Solution: Certified fourth-order correlation constants for the dilute spin-1/2 Fermi gas, resolving a 7th-digit literature discrepancy`
   - **New issue title (see Drop-In Section A below):** `[PC-1338] Partial result: 22-decimal-place fourth-order spin-1/2 dilute Fermi-gas constants, exterior L^2-scattering & two-step unitary bounds, and limitations of specific IR remainder estimates at order rho^(8/3)`
   - **Old `SOLUTION.md` title:** `# Solution to PC-001338 (PC-1338): 22-Decimal-Place Fourth-Order Spin-½ Dilute Fermi-Gas Constants, Exterior $L^2$-Scattering & Two-Step Unitary Bounds, and Exact IR Closure Obstructions at Order $\rho^{8/3}$`
   - **New `SOLUTION.md` title:** `# Solution to PC-001338 (PC-1338): 22-Decimal-Place Fourth-Order Spin-½ Dilute Fermi-Gas Constants, Exterior $L^2$-Scattering & Two-Step Unitary Bounds, and Limitations of Specific IR Remainder Estimates at Order $\rho^{8/3}$`
   - **Old `README.md` (pinned v1):** Still carried `# Solution to PC-001338 (PC-1338): Fourth-Order Spin-½ Dilute Fermi-Gas Energy — 15-Digit Certified Constants...` and superseded 15-digit numbers.
   - **New [`README.md`](./README.md):** Regenerated directly from revised [`SOLUTION.md`](./SOLUTION.md) so every heading, number, theorem/proposition statement, and table matches identically.
2. **Replaced all superseded v1 constants in every file and drop-in issue block:**

| Constant | Superseded v1 Value (removed) | Revised Value (22 decimal places; NOT interval-arithmetic bounds) | `\|TS05 - GL96\|` |
| :--- | :--- | :--- | :--- |
| $C_2$ (benchmark) | `0.1113225182308971` / `...9029` | `0.1113225182308971123503` | `1.14e-28` |
| $C_{3,\text{pp}}$ | `0.064062656513595` | `0.0640626565135914467974` | `3.33e-28` |
| $C_{3,\text{hh}}$ | `0.011510605751909` | `0.0115106057519087053516` | `5.57e-28` |
| $N_1 = C_{3,\text{pp}} + C_{3,\text{hh}}$ | `0.075573262265504` | `0.0755732622655001521490` | `8.90e-28` |
| $N_2 = C_{3,\text{ph}}$ | `0.057387912498991` | `0.0573879124989859782385` | `1.35e-28` |
| $c_{3,s} = \frac{5}{3}(N_1 - N_2)$ | `0.030308916277521` | `0.0303089162775236231841` | `1.26e-27` |
| $a^3 \rho^{8/3}$ coeff | `5.153354182995090` | `5.1533541829955230065920` | `2.14e-25` |
| $a^2 r_s \rho^{8/3}$ coeff | `9.020247641728457` | `9.0202476417284584256747` | exact |
| $a_p^3 \rho^{8/3}$ coeff | `54.121485850370732` | `54.1214858503707505540483` | exact |
| Kaiser (2017) 3-lad $\frac{\pi^3}{2} N_1$ | *(newly verified)* | `1.1716227397184798624334` *(Kaiser 2017 Eq. (1): `1.1716223`, diff `-4.40e-7`)* | `1.38e-26` |

---

## Request 2: Narrow Theorem 2's Claim About Single-Step Bethe–Goldstone Unitaries

> *"2. Please narrow the Theorem 2 claim about single-step Bethe-Goldstone unitaries: the 161-dimensional check in Part 4 of verify.py is a toy model (12 one-dimensional modes, hand-chosen energies and momentum-dependent separable couplings), so either prove the failure at order rho^(8/3) for the problem's Hamiltonian -Delta+V, or present it only as an illustration in a model wherever it appears (Result, Claim, open-part section and comparison table)."*

### What changed
1. **Removed all claims that single-step Bethe–Goldstone failure at order $\rho^{8/3}$ is proved for $-\Delta + V$:**
   - **Old wording (`SOLUTION.md` Result / Claim / Which open part / Comparison table):** *"Single-step Bethe–Goldstone unitaries $e^{A_{\text{BG}}}|\Omega\rangle$ fail at order $\rho^{8/3}$ for nonperturbative potentials ... (proved numerically on an exact 161-dimensional spin-$\frac{1}{2}$ Fock space)"*, *"Exact 161-Dim Counterexample to Single-Step Unitaries"*, *"exact 161-dim Fock-space proof that single-step Bethe–Goldstone unitaries fail at order $\rho^{8/3}$"*.
   - **New wording everywhere (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Comparison with known results`, `README.md`, `verify.py`, and Drop-In Issue Blocks):**
     - **Rigorous Part (a) for $-\Delta + V$:** Proves the exact algebraic parity identity $\langle R^*\Psi_{2p2h} | \mathbb{Q}_3 | R^*\Psi_{2p2h} \rangle = 0$ on $\Lambda_L$ in the particle-hole representation $R^* H_N R = E_{\text{FFG}} + \mathbb{H}_0 + \mathbb{X} + \sum_{i=1}^4 \mathbb{Q}_i$ (`arXiv:2409.17914`, Prop. 2.3) for every purely $2p2h$ unitary state $\Psi_{2p2h}$ (including single-step $e^{A_{\text{BG}}}|\Omega_F\rangle$ and GHNS's two-step purely-$2p2h$ state $R T_1 T_2 \Omega_{\text{vac}}$, matching Desio in Oberwolfach Report 2025/46 p. 2528), while explicitly stating that this parity identity does **not** constitute a non-perturbative proof that every single-step $2p2h$ unitary fails at order $\rho^{8/3}$ for $-\Delta + V$.
     - **Rigorous Part (b) for $-\Delta + V$:** Complete $L$-uniform excitation ($k_F^{4.80}$) and non-circular UV energy bootstrap ($\le C\|V\|_{L^1} L^3 k_F^6$) bounds (Lemmas 1–2, for $k_F \le k_0(V)$ and $L \ge \max(2R_0, a^{-2}k_F^{-3})$ via exact unitary-flow Grönwall inequalities, with dyadic edge shells covering $[\Lambda, 2\Lambda]$ and a disjoint $F_{\ge 2\Lambda}(t)$ bootstrap eliminating all $-B_{\text{UV}}\mathbb{V}_{\ge 2\Lambda}$ annihilation contractions identically) for the two-step unitary state $\Psi = e^{A_{\text{UV}}} e^{A_{\text{IR}}} |\Omega_F\rangle$.
     - **Separately labeled Part (c) — Finite-Dimensional Toy-Model Illustration:** Explicitly describes Part 4 of `verify.py` as a **finite-dimensional toy-model illustration** (12 one-dimensional modes, hand-chosen energies, momentum-dependent separable couplings, 161-dim spin-$\frac{1}{2}$ Fock space at $g = 50, g/g_{\text{eff}} = 71.32$; **not** a proof for $-\Delta + V$), and adds an explicit assertion verifying that `psi_BG` has strictly zero $3p3h$ weight (`0e+00`) while `psi_2step` populates the $3p3h$ sector.
     - Also corrected the comparison table's description of GHNS (2026) from *"Single-step quasi-bosonic unitaries"* to *"Purely $2p2h$ quasi-bosonic Bogoliubov unitaries ($R T_1 T_2 \Omega_{\text{vac}}$, acting only on $B_F \times B_F$)"* to match `arXiv:2409.17914` accurately.

---

## Request 3: Reword Theorem 3 as a Limitation of Specific Upper-Bound Estimates (Not an Obstruction / Impossibility)

> *"3. Please also reword Theorem 3 as a limitation of the particular estimates you used: showing that those upper bounds are larger than k_F^8 does not show that Duhamel-CAR or box-localization methods must fail, so remove the 'obstruction' and 'fails under both standard rigorous tools' wording (including in the write-up title) unless you can actually prove such an impossibility statement."*

### What changed
1. **Removed all `"obstruction"`, `"obstructed"`, `"no-go"`, and `"fails under both standard rigorous tools"` wording across EVERY file** (`SOLUTION.md` title and all sections, `README.md`, `verify.py`, and all drop-in blocks for Issue `#11658`).
   - Also replaced *"mixed-shell obstruction"* in Theorem 1 with *"nonzero-$P$ mixed-shell variational deficit"* for complete lexical consistency.
2. **Renamed Theorem 3 $\to$ Proposition 3 (Quantitative Limitation of Our Specific Single-Kernel $L^1$/CAR Duhamel and Naive Dirichlet Box-Localization Upper-Bound Estimates at Order $\rho^{8/3}$):**
   - States precisely what is proved: (i) the exact stationary-phase limit $\lim_{\epsilon\to 0}\epsilon\|K_{\text{ball},\epsilon}\|_{L^1(\mathbb{R}^3)} = \frac{4}{\pi^2}\int_0^\infty |\widehat{\theta'}(y)|\,dy \approx 3.05677$ and the fact that our particular single-kernel $L^1$/CAR Duhamel upper-bound estimate evaluates to $O(L^3 k_F^{7.45}) \gg L^3 k_F^8$ under Lemma 1 (and $\gg L^3 k_F^{7.7857}$ even under ideal $k_F^5$ excitations for every admissible $\alpha < 6/7, \epsilon = o(k_F/|\ln k_F|)$), while its iterated norm ratio $a\Lambda/\epsilon = k_F^{-0.35} \to \infty$; and (ii) the naive Dirichlet surface-cost estimate $+c k_F^4/\ell$ forces $\ell \gg k_F^{-4}$, where $k_F \ell \gg k_F^{-3}$ and $\ell^3 a^2 k_F^5 \gg k_F^{-7}$ diverge.
   - Added an explicit **Non-impossibility remark** in `Result`, `Claim`, `Which open part`, `Derivation` Sec. 4, `Comparison with known results`, and `verify.py`: showing that these particular upper bounds exceed $L^3 k_F^8$ does **not** prove an impossibility statement that Duhamel–CAR or box-localization methods in general must fail at order $\rho^{8/3}$.
   - Updated `verify.py` Part 5 banners and labels (`[CLOSES]` $\to$ `[BELOW k_F^7]`, `[OBSTRUCTED]` $\to$ `[EXCEEDS k_F^8]`). Re-ran cleanly from `/tmp` with `python3 -I -W error verify.py`: exit code `0`, runtime `46.28 s`.

---

## Drop-In Replacement Markdown for GitHub Issue `#11658`

### A. Drop-In Issue `#11658` Title

```text
[PC-1338] Partial result: 22-decimal-place fourth-order spin-1/2 dilute Fermi-gas constants, exterior L^2-scattering & two-step unitary bounds, and limitations of specific IR remainder estimates at order rho^(8/3)
```

### B. Drop-In `### Which open part does this address?`

```markdown
### Which open part does this address?

PC-1338 asks to derive the order-$\rho^{8/3}$ coefficient in the dilute spin-$\frac{1}{2}$ Fermi-gas ground-state energy—capturing cubic $s$-wave correlation terms, the $s$-wave effective range $r_s$, and the $p$-wave scattering volume $a_p^3$—and establish it with remainder $o(\rho^{8/3})$ for the microscopic Hamiltonian $-\Delta + V$ with radial finite-range $V \ge 0$ in $L^2(\mathbb{R}^3)$.

- **Prior state of the art:** Rigorous two-sided proofs for the spin-$\frac{1}{2}$ ($g = 2$) microscopic Hamiltonian reach order $\rho^{7/3}$ (the Huang–Yang formula, Giacomelli–Hainzl–Nam–Seiringer, `arXiv:2409.17914` [*CPAM* 2026] with remainder $O(\rho^{7/3+1/9})$ for the upper bound via two purely-$2p2h$ quasi-bosonic Bogoliubov unitaries $R T_1 T_2 \Omega_{\text{vac}}$, and `arXiv:2505.22340` with remainder $O(\rho^{7/3+1/120})$ for the lower bound), while order $\rho^{8/3}$ is proved rigorously only for the spin-polarized ($g = 1$) gas (Lauritsen–Seiringer `arXiv:2301.04894`, `arXiv:2402.17558`, where $s$-wave scattering vanishes). For spin-$\frac{1}{2}$ at order $\rho^{8/3}$ (posed in Oberwolfach Report 2025/46, Junge Sec. 2, p. 2525, and Desio p. 2529), the perturbative formula is known (e.g. Wellenhofer–Drischler–Schwenk `arXiv:2102.05966` Eq. (136)), with numerical constants published to 6–7 significant digits for $C_{3,\text{pp}}, C_{3,\text{hh}}, N_2, c_{3,s}$ (Kaiser 2011/2017; WDS 2020/2021) and 10 significant digits for $N_1$ (Kaiser 2011 Eq. (20)), with a 7th-decimal discrepancy between Kaiser (2011) and WDS (2020/2021) in $N_1$ and 7th-decimal errors in Kaiser (2017) Eqs. (1) & (15).
- **Advanced in this submission:**
  1. Evaluated all fourth-order constants to **22 decimal places** (high-precision numerical values, **not** interval-arithmetic bounds; cross-quadrature agreement $\le 1.26 \times 10^{-27}$, independent integral-representation agreement $5.33 \times 10^{-28}$ for $N_1$ and $4.46 \times 10^{-20}$ for $N_2$), resolving the Kaiser (2011) vs WDS (2020/2021) discrepancy in $N_1$, correcting a sign typo in Kaiser (2011) Eq. (6), and correcting the 7th-decimal errors in Kaiser (2017) Eqs. (1) & (15).
  2. Proved the exact two-body smooth-cutoff exterior $L^2(\mathbb{R}^3)$ scattering and nonzero-$P$ unitary renormalization theorem (Theorem 1), eliminating the nonzero-$P$ mixed-shell variational deficit via disjoint smooth relative-momentum cutoffs and verifying it on singular $L^2 \setminus L^3$ potentials.
  3. Proved exact $\mathbb{Q}_3$-parity vanishing on purely $2p2h$ states for $-\Delta + V$ and complete $L$-uniform excitation ($k_F^{4.80}$) and non-circular UV energy bootstrap bounds (Lemmas 1–2) for the two-step unitary state $\Psi = e^{A_{\text{UV}}} e^{A_{\text{IR}}} |\Omega_F\rangle$ (Theorem 2), illustrated the $3p3h$ mechanism in a 161-dim 12-mode 1D separable-coupling toy model (model illustration only, not a proof for $-\Delta + V$), and documented the formal third-order perturbative match to WDS Eq. (136).
  4. Quantified the sharp-Fermi-surface $L^1$ scaling ($\epsilon\|K_{\text{ball},\epsilon}\|_{L^1} \to 3.05677$) and showed why the particular single-kernel $L^1$/CAR Duhamel upper-bound estimate and naive Dirichlet kinetic-surface box-localization estimate evaluated here exceed $L^3 k_F^8$ at order $\rho^{8/3}$ (Proposition 3; a limitation of these specific bounds, not an impossibility proof for all Duhamel–CAR or localization methods).
- **Still open:**
  1. Rigorous non-perturbative $L$-uniform control of the fourth- and higher-order IR Duhamel remainders (required to turn the formal expansion of Theorem 2 into an unconditional microscopic upper bound with remainder $o(\rho^{8/3})$).
  2. The matching rigorous microscopic **lower bound** at order $\rho^{8/3}$ with remainder $o(\rho^{8/3})$.
```

### C. Drop-In `### Earlier submissions this builds on` (with Updated Comparison Table)

```markdown
### Earlier submissions this builds on

None. Queried `OpenRSI-Foundation/physics-commons` via the GitHub API for `[PC-1338]`, `PC-001338`, and `1338`; the only matching issue is Issue `#11658` (the earlier version of this submission currently under revision), and no other submissions exist for PC-1338.

| Aspect | Prior Published Literature | This Submission (PC-001338, Revision 2) |
| :--- | :--- | :--- |
| **Perturbative fourth-order expansion formula ($O(k_F^3)$ / $O(\rho^{8/3})$)** | Known perturbatively in EFT/MBPT: Wellenhofer–Drischler–Schwenk (`arXiv:2102.05966`, Eq. (136); `arXiv:1812.08444`), Hammer–Furnstahl (2000), Kaiser (2011, 2012, 2017); cited from Bishop (1973) & Amusia–Efimov (1968) in Oberwolfach Report 2025/46 (p. 2525) | Explicitly credited as **known perturbatively** (not claimed proved with $o(k_F^3)$ remainder here); reproduced via a clearly demarcated formal third-order calculation of $L^{-3}\langle \Psi \vert H \vert \Psi \rangle$ |
| **Numerical precision of $C_{3,\text{pp}}, C_{3,\text{hh}}, N_1, N_2, c_{3,s}$** | Hammer–Furnstahl (2000): 4 digits (`N1=0.07550(3)`, `N2=0.05741(2)`); Kaiser (2011): 7 decimals on `C3_pp=0.0640627`, `C3_hh=0.0115106`, `N1=0.0755733`, and 10 sig figs on $c_3 = 0.8787170548$ ($\delta c_3 = 2.1365\times 10^{-8}$); Kaiser (2017): 8 sig figs on $\mathcal{N}_1 = 4.1925784$ (high by $+1.05\times 10^{-7}$) and 3-ladder `1.1716223` (low by $-4.40\times 10^{-7}$); WDS (2020/2021): 7 decimals (`N1=0.0755732(0)`, `N2=0.0573879(0)`, `c3s=0.0303089(0)`) | **22 decimal places** (high-precision numerical values, **not** interval-arithmetic bounds), cross-checked to $\le 1.26\times 10^{-27}$ across tanh–sinh ($h=0.07, 0.05$) and Dec-GL ($N=96$), to $5.33\times 10^{-28}$ against Kaiser (2011) for $N_1$, and to $4.46\times 10^{-20}$ against Kaiser (2017) for $N_2$: `C3_pp=0.0640626565135914467974`, `C3_hh=0.0115106057519087053516`, `N1=0.0755732622655001521490`, `N2=0.0573879124989859782385`, `c3s=0.0303089162775236231841`. Resolves WDS vs Kaiser (2011) in $N_1$, documents Kaiser (2011) Eq. (6) sign typo, and corrects Kaiser (2017) Eqs. (1) & (15) |
| **Two-body cutoff scattering & $P \neq 0$ renormalization for $V \in L^2(\mathbb{R}^3)$** | EFT uses zero-range contact couplings; rigorous GHNS (2026) Huang–Yang upper bound uses $k$-independent single-particle scattering equations sufficient through $\rho^{7/3}$ | **Theorem 1 (rigorously proved):** Symmetrized exterior $L^2$-scattering + $L^2$-Sobolev regularity for all radial compactly supported $V \ge 0$ in $L^2(\mathbb{R}^3)$ (verified on singular $L^2\setminus L^3$ $V(r)=(8/r)\mathbf{1}_{r\le 1}$); quantifies the nonzero-$P$ mixed-shell variational deficit of naive single-particle cutoffs and eliminates it via disjoint smooth relative-momentum cutoffs with $O(k_F^{2.2})$ two-body variational convergence |
| **Many-body two-step unitary *a priori* bounds & $3p3h$ parity mechanism** | Purely $2p2h$ quasi-bosonic Bogoliubov unitaries ($R T_1 T_2 \Omega_{\text{vac}}$, acting only on $B_F \times B_F$) suffice through $\rho^{7/3}$ (GHNS 2026; Desio 2025 notes $\langle \mathbb{Q}_3 \rangle = 0$ on this trial state) | **Theorem 2 (rigorously proved bounds + parity identity; plus toy-model illustration):** Proves $\langle R^*\Psi_{2p2h} \vert \mathbb{Q}_3 \vert R^*\Psi_{2p2h} \rangle = 0$ identically for $-\Delta + V$ on every purely $2p2h$ state and establishes $L$-uniform excitation ($\le C L^3 a^{9/5} k_F^{4.80}$) and non-circular UV energy bootstrap ($\le C\lVert V\rVert_{L^1} L^3 k_F^6$) bounds (Lemmas 1–2, for $k_F \le k_0(V)$, $L \ge \max(2R_0, a^{-2}k_F^{-3})$) for the two-step state $\Psi = e^{A_{\text{UV}}} e^{A_{\text{IR}}}\lvert\Omega_F\rangle$. Separately illustrates the $3p3h$ parity effect in a 161-dim 12-mode 1D separable-coupling **toy model** (`+28.85 k^5` single-step deficit vs `+667.6 k^6` two-step residual; **model illustration only**, not a proof for $-\Delta + V$) |
| **Unconditional microscopic upper & lower bounds at order $\rho^{8/3}$** | Open for spin-$\frac{1}{2}$ ($g = 2$); proved through $\rho^{7/3}$ (GHNS 2024/2025/2026) and for spin-polarized $g = 1$ at $\rho^{8/3}$ (Lauritsen–Seiringer 2024) | **Proposition 3 (limitation of our specific upper-bound estimates):** Quantifies $\epsilon\lVert K_{\text{ball},\epsilon}\rVert_{L^1}\to 3.05677$ and shows why the particular single-kernel $L^1$/CAR Duhamel estimate evaluated here exceeds $L^3 k_F^8$ ($O(L^3 k_F^{7.45})$ under Lemma 1 and $\gg L^3 k_F^{7.7857}$ even under ideal $k_F^5$ excitations for any $\alpha<6/7, \epsilon = o(k_F/\lvert\ln k_F\rvert)$), and why the naive Dirichlet surface-cost estimate requires $\ell \gg k_F^{-4}$; explicitly notes this is **not** an impossibility proof for all Duhamel–CAR or box-localization methods |
```

### D. Drop-In `### Result` (Untruncated, Synchronized with Revised `SOLUTION.md`)

```markdown
### Result

Consider $N = N_\uparrow + N_\downarrow$ spin-$\frac{1}{2}$ fermions with equal spin populations ($N_\uparrow = N_\downarrow = N/2$, spin degeneracy $g = 2$) in a 3D periodic box $\Lambda_L = [0, L]^3$, governed by the microscopic Hamiltonian
$$H_N = \sum_{i=1}^N (-\Delta_i) + \sum_{1 \le i < j \le N} V(x_i - x_j)$$
acting on $\bigwedge^{N_\uparrow} L^2(\Lambda_L) \otimes \bigwedge^{N_\downarrow} L^2(\Lambda_L)$, where $V \in L^2(\mathbb{R}^3)$ is a fixed nontrivial nonnegative, radial, compactly supported pair potential ($\operatorname{supp} V \subset B_{R_0}$). Let $\rho = N/L^3$, $k_F = (3\pi^2\rho)^{1/3}$, and $e_{\text{free}}(\rho) = \frac{3}{5}(3\pi^2)^{2/3}\rho^{5/3} = \frac{k_F^5}{5\pi^2}$. Let $a$, $r_s$, and $a_p^3$ denote the $s$-wave scattering length, $s$-wave effective range, and $p$-wave scattering volume of $-2\Delta + V$.

In perturbative many-body / effective field theory (e.g., Wellenhofer, Drischler, and Schwenk, `arXiv:2102.05966`, Eq. (136); Hammer–Furnstahl 2000; Kaiser 2011/2012/2017; Junge in Oberwolfach Report 2025/46, Sec. 2, p. 2525), the predicted fourth-order expansion through $O(k_F^3)$ (order $\rho^{8/3}$ in energy density) is
$$\frac{e(\rho)}{e_{\text{free}}(\rho)} = 1 + \frac{10}{9\pi} k_F a + \frac{4(11 - 2\ln 2)}{21\pi^2}(k_F a)^2 + \left[c_{3,s}(k_F a)^3 + \frac{1}{6\pi}(k_F a)^2(k_F r_s) + \frac{1}{\pi}(k_F a_p)^3\right] + o(k_F^3).$$
**Scope of proof:** We do **not** prove this fourth-order expansion with an $o(k_F^3)$ ($o(\rho^{8/3})$) remainder for $H_N$; controlling the non-perturbative fourth- and higher-order infrared remainders uniformly as $L \to \infty$ remains open. Instead, we establish four strictly demarcated results:

1. **Result 1 (22-Decimal-Place High-Precision Numerical Evaluation of All Fourth-Order Constants; NOT interval-arithmetic bounds):** Cross-quadrature agreement $\le 1.26 \times 10^{-27}$ (tanh–sinh $h=0.07, 0.05$ vs quintic-mapped Dec-GL $N=96$), independent representation agreement $5.33 \times 10^{-28}$ (Kaiser 2011 for $N_1$) and $4.46 \times 10^{-20}$ (Kaiser 2017 for $N_2$):

| Constant | Definition / Formula | High-Precision Value (22 decimal places) | `\|TS05 - GL96\|` |
| :--- | :--- | :--- | :--- |
| $C_2$ (benchmark) | $\frac{4(11 - 2\ln 2)}{35\pi^2}$ | `0.1113225182308971123503` | `1.14e-28` |
| $C_{3,\text{pp}}$ | Subtracted 3rd-order particle-particle ladder | `0.0640626565135914467974` | `3.33e-28` |
| $C_{3,\text{hh}}$ | 3rd-order hole-hole ladder | `0.0115106057519087053516` | `5.57e-28` |
| $N_1$ | $C_{3,\text{pp}} + C_{3,\text{hh}}$ | `0.0755732622655001521490` | `8.90e-28` |
| $N_2 = C_{3,\text{ph}}$ | 3rd-order particle-hole exchange | `0.0573879124989859782385` | `1.35e-28` |
| $c_{3,s}$ | $\frac{5}{3}(N_1 - N_2)$ | `0.0303089162775236231841` | `1.26e-27` |
| $a^3 \rho^{8/3}$ coeff | $\frac{9\pi^2}{5}(3\pi^2)^{2/3} c_{3,s}$ | `5.1533541829955230065920` | `2.14e-25` |
| $a^2 r_s \rho^{8/3}$ coeff | $\frac{3\pi}{10}(3\pi^2)^{2/3}$ | `9.0202476417284584256747` | exact |
| $a_p^3 \rho^{8/3}$ coeff | $\frac{9\pi}{5}(3\pi^2)^{2/3}$ | `54.1214858503707505540483` | exact |
| Hard-sphere $x_3$ | $c_{3,s} + \frac{1}{9\pi} + \frac{1}{\pi}$ | `0.3839865675928465915594` | `1.26e-27` |
| Kaiser (2011) $c_3$ | $\frac{3\pi^3}{8} N_1 = \frac{\pi^2}{12} + \frac{9}{160} + \delta c_3$ | `0.8787170547888598968251` | `1.04e-26` |
| Kaiser (2017) $\mathcal{N}_1$ | $\frac{3\pi^4}{4} N_2$ | `4.1925782946488185911257` | `9.86e-27` |

Resolves WDS (`0.0755732(0)`) vs Kaiser 2011 (`0.0755733`) in favor of `0.0755733`, documents Kaiser (2011) Eq. (6)'s sign typo (`[1+(s\pm\kappa)^2]` vs `[1-(s\pm\kappa)^2]`), and corrects Kaiser (2017) Eqs. (1) & (15) ($\mathcal{N}_1 = 4.1925783$ vs `4.1925784`, $\frac{2}{3}\mathcal{N}_1 = 2.7950522$ vs `2.7950523`, and 3-ladder `1.1716227` vs `1.1716223`).

2. **Theorem 1 (Rigorous Two-Body Smooth-Cutoff Exterior $L^2$-Scattering & Nonzero-$P$ Unitary Renormalization):** Unique $L^2$-regular exterior scattering solutions $(g_0, g_2, g_p)$ recovering $(a, r_s, a_p^3)$ for all radial compactly supported $V \ge 0$ in $L^2(\mathbb{R}^3)$, eliminating the nonzero-$P$ mixed-shell variational deficit via disjoint smooth relative-momentum cutoffs ($w_{\text{in}} w_{\text{UV}} \equiv 0$) with $O(k_F^{2.2})$ two-body variational error per pair ($O(\rho^{8/3+1/15})$ times $\rho^2$).
3. **Theorem 2 (Exact $\mathbb{Q}_3$-Parity Vanishing, $L$-Uniform Bounds for Two-Step Unitary States, Toy-Model Illustration, and Formal 3rd-Order Expansion):** Proves $\langle R^*\Psi_{2p2h} | \mathbb{Q}_3 | R^*\Psi_{2p2h} \rangle = 0$ identically for $-\Delta + V$ on every purely $2p2h$ state (not a non-perturbative proof of single-step failure for $-\Delta + V$), proves $L$-uniform bounds $\langle \Phi_s | \mathcal{N}_> | \Phi_s \rangle \le C s^2 L^3 a^{9/5} k_F^{4.80}$, $\langle \Psi_t | \mathcal{N}_{\text{UV}} | \Psi_t \rangle \le C L^3 a^{9/5} k_F^{4.80}$, and $\langle \Psi_t | H_0^{(\text{UV})} + \mathbb{V}_{\text{UV}} | \Psi_t \rangle \le C\|V\|_{L^1} L^3 k_F^6$ (Lemmas 1–2, for $k_F \le k_0(V)$, $L \ge \max(2R_0, a^{-2}k_F^{-3})$) for $\Psi = e^{A_{\text{UV}}} e^{A_{\text{IR}}} |\Omega_F\rangle$, illustrates the $3p3h$ parity effect in a 161-dim 12-mode 1D separable-coupling **toy model** (`+28.85 k^5` single-step deficit vs `+667.6 k^6` two-step residual; model illustration only, not a proof for $-\Delta + V$), and documents the formal third-order match to WDS Eq. (136).
4. **Proposition 3 (Limitation of Specific Single-Kernel $L^1$/CAR Duhamel and Naive Dirichlet Box-Localization Estimates at Order $\rho^{8/3}$):** Quantifies $\lim_{\epsilon\to 0}\epsilon\|K_{\text{ball},\epsilon}\|_{L^1(\mathbb{R}^3)} = \frac{4}{\pi^2}\int_0^\infty |\widehat{\theta'}(y)|\,dy > 0$ ($\approx 3.05677$ for the standard $C^\infty$ bump transition) and shows why the particular single-kernel $L^1$/CAR Duhamel upper-bound estimate ($O(L^3 k_F^5 \eta^{2.45}) \gg L^3 k_F^5 \eta^3$ under Lemma 1; $\gg L^3 k_F^5 \eta^{2.7857}|\ln\eta|$ even under ideal $k_F^5$ excitations for any $\alpha < 6/7, \epsilon = o(\eta/|\ln\eta|)$, where $\eta = k_F a$) and naive Dirichlet kinetic-surface estimate ($\ell \gg a^{-3} k_F^{-4}$) exceed $L^3 a^3 k_F^8$; explicitly notes this is a limitation of these specific bounds and **not** an impossibility proof that Duhamel–CAR or box-localization methods must fail.
```

### E. Drop-In `### Sources used` (Corrected DOIs & Directly Opened Primary Sources)

```markdown
### Sources used

1. **Problem statement (opened PDF):** L. Junge, *Dilute Fermions; Upper bound for the Huang–Yang formula*, Sec. 2, p. 2525 (and D. Desio, *The Huang–Yang Formula: Lower Bound*, pp. 2526–2529), in *Arbeitsgemeinschaft: Analysis of Many-body Quantum Systems*, Oberwolfach Reports **22**(4), 2491–2544 (2025/46), DOI: `https://doi.org/10.4171/OWR/2025/46`.
2. **Rigorous spin-½ order-$\rho^{7/3}$ (opened TeX sources):** E. L. Giacomelli, C. Hainzl, P. T. Nam, and R. Seiringer, *The Huang–Yang formula for the low-density Fermi gas: upper bound*, Commun. Pure Appl. Math. **79**(8), 1919–1972 (2026), `https://arxiv.org/abs/2409.17914`, DOI: `https://doi.org/10.1002/cpa.70040`; and *The Huang–Yang conjecture for the low-density Fermi gas*, `https://arxiv.org/abs/2505.22340` (2025).
3. **Rigorous spin-polarized ($g = 1$) order-$\rho^{8/3}$ (opened TeX sources):** A. B. Lauritsen and R. Seiringer, *Ground state energy of the dilute spin-polarized Fermi gas: Upper bound via cluster expansion*, J. Funct. Anal. **286**(7), 110320 (2024), `https://arxiv.org/abs/2301.04894`, DOI: `https://doi.org/10.1016/j.jfa.2024.110320`; and *Lower bound*, `https://arxiv.org/abs/2402.17558` (2024).
4. **Perturbative / EFT fourth-order literature (opened TeX sources):** C. Wellenhofer, C. Drischler, and A. Schwenk, *Effective field theory for dilute Fermi systems at fourth order*, Phys. Rev. C **104**, 014003 (2021), `https://arxiv.org/abs/2102.05966`, DOI: `https://doi.org/10.1103/PhysRevC.104.014003`, and *Dilute Fermi gas at fourth order in effective field theory*, Phys. Lett. B **802**, 135247 (2020), `https://arxiv.org/abs/1812.08444`, DOI: `https://doi.org/10.1016/j.physletb.2020.135247`; N. Kaiser, *Resummation of fermionic in-medium ladder diagrams to all orders*, Nucl. Phys. A **860**, 41–55 (2011), `https://arxiv.org/abs/1102.2154`, DOI: `https://doi.org/10.1016/j.nuclphysa.2011.05.005`, *Resummation of in-medium ladder diagrams: s-wave effective range and p-wave interaction*, Eur. Phys. J. A **48**, 148 (2012), `https://arxiv.org/abs/1210.0783`, DOI: `https://doi.org/10.1140/epja/i2012-12148-8`, and *Third-order particle-hole ring diagrams with contact-interactions and one-pion exchange*, Eur. Phys. J. A **53**, 104 (2017), `https://arxiv.org/abs/1703.07745`, DOI: `https://doi.org/10.1140/epja/i2017-12290-9`; H.-W. Hammer and R. J. Furnstahl, *Effective field theory for dilute Fermi systems*, Nucl. Phys. A **678**, 277–294 (2000), `https://arxiv.org/abs/nucl-th/0004043`, DOI: `https://doi.org/10.1016/S0375-9474(00)00325-0`.
5. **Prior submission & review thread (opened via GitHub API):** `OpenRSI-Foundation/physics-commons` Issue `#11658`, `https://github.com/OpenRSI-Foundation/physics-commons/issues/11658`.
```
