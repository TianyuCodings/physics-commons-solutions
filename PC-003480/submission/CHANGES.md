# Changes in Revision of PC-003480 (Issue #12811)

This revision addresses all three numbered reviewer requests on GitHub Issue `#12811` and corrects two technical errors uncovered during the audit (an overall sign error in $i\mathcal{M}^{[0,0]}$ affecting $\gamma_{R^4}$, the conditional 4-loop cascade, and $[1,3]$; and a wrong Schwinger-parameter off-diagonal term $B_3$ and omitted corner singularity in the nonplanar Box 3 of $[2,1]_{\Delta S}$). All claims and numbers are reproduced by [verify.py](file:///workspace/submission/PC-003480/verify.py) (8 suites, Python 3 stdlib + `numpy` + `scipy` only, zero network, passing cleanly from `/tmp` under `python3 -W error -u` in **208.72 s**, exit `0`).

---

## Point-by-Point Resolution of Reviewer Requests

### Request 1: `[3,1]` contribution of $\Delta S = S_{\mathrm{ct}} - (-\mathcal{O}_{F^3})$ vs. restricting `-11 zeta_3 / eps` to the $-\mathcal{O}_{F^3}$ model
> *"Please either compute the three-loop [3,1] contribution of Delta S = S_ct - (-O_F3), or remove the statement that -11 zeta3/eps remains under S_ct (title, summary and comparison section) and present -11 zeta3/eps and the related (++++) value only as results for the -O_F3 model, stating any assumption needed to extend them to S_ct."*

**Resolution:**
- Removed every statement claiming that `-11\zeta_3/\epsilon` (or `-275\zeta_3/\epsilon` / `-55\zeta_3/\epsilon`) remains under $S_{\mathrm{ct}}$ from the **Title**, **Result**, **Which open part**, **Derivation**, **Verification**, and **Comparison with known results** sections of [SOLUTION.md](file:///workspace/submission/PC-003480/SOLUTION.md) and from the print statements in `Suite 3` of [verify.py](file:///workspace/submission/PC-003480/verify.py).
- Presented the 3-loop `[3,1]` $\zeta_3/\epsilon$ results `(0, -44\zeta_3/\epsilon, -440\zeta_3/\epsilon)` and combined sums `(+\frac{11}{3}\zeta_3/\epsilon, -11\zeta_3/\epsilon, -275\zeta_3/\epsilon)` **strictly as results for the $-\mathcal{O}_{F^3}$ single-insertion double-copy model**.
- Explained explicitly why $[3,1]_{\Delta S}$ is not computed here (no local gauge-invariant dim-6 pure-YM operator exists besides $\mathrm{Tr}(F^3)$, so $\Delta S$ has no pure-YM double copy, and its fermionic/$D$-dimensional Lagrangian completion remains open in `arXiv:2612.41288` Sec. 6).
- Stated explicitly the exact assumptions required to extend each sector to $S_{\mathrm{ct}}$:
  - $(3,1)$ (`-+++`): $-11\zeta_3/\epsilon$ extends to $S_{\mathrm{ct}}$ iff $[3,1]_{\Delta S}(3,1)\big|_{\zeta_3/\epsilon} = 0$ (equivalently, $\Delta S$ preserves $4c_{4,0}+3c_{3,1}=0$).
  - $(4,0)$ (`++++`): the conditional value $-55\zeta_3/\epsilon = +165-220$ holds under $S_{\mathrm{ct}}$ iff $[3,1]_{\Delta S}(4,0)\big|_{\zeta_3/\epsilon} = +220\zeta_3/\epsilon$ (restoring $4c_{4,0}+3c_{3,1}=0$).
  - $(2,2)$ (`--++`): $+\frac{11}{3}\zeta_3/\epsilon$ extends to $S_{\mathrm{ct}}$ iff $[3,1]_{\Delta S}(2,2)\big|_{\zeta_3/\epsilon} = 0$.

---

### Request 2: Support for the induced three-loop $R^4$ divergence (`[2,1]_{-O_{F^3}}=0` code/output, `[2,1]_{\Delta S}` derivation/normalization, `arXiv:2503.01648` Sec. 3, and conditional status)
> *"Please support the induced three-loop R^4 divergence by adding code and output showing that the two-loop [2,1] insertion of -O_F3 vanishes, and a derivation of the integrand and normalisation used for [2,1] of Delta S, and by discussing the contrary expectation in Sec. 3 of arXiv:2503.01648; otherwise state this result, and the four-loop conclusions that depend on it, as conditional."*

**Resolution (all four components addressed):**
1. **Analytical proof + live code and output for $[2,1]_{-\mathcal{O}_{F^3}} = 0$:**
   - Added an analytical color-theory proof via `arXiv:1305.4876` Eq. (2.22): all dim-6 local gauge-invariant pure-YM operators ($\mathrm{Tr}(F^3)$ and EOM-vanishing $\mathrm{Tr}((D\cdot F)^2)$) carry strictly tree-level color tensors $b_1^{(0)}, b_2^{(0)}$, so the projection onto the two-loop color tensors $b_1^{(2)}, b_2^{(2)}$ vanishes identically.
   - Added a complete from-scratch modular 1-loop and 2-loop YM + $F^3$ double-copy engine over $\mathbb{F}_{2^{61}-1}$ in `Suite 4` of [verify.py](file:///workspace/submission/PC-003480/verify.py) (all 12 `P` & `NP` double-box graphs, all $V_3\dots V_6$ YM/$F^3$ vertices locked by 4-, 5-, and 6-point Ward identities in `Suite 2`, oriented ghost loops with Fermi sign $-1$, `mc=1` contact-edge masses, exact $D$-dim rank-0/2/4/6 tensor reduction, and exact 2-loop equal-mass IBP). Benchmarked against `1305.4876` Eqs. (2.18)–(2.20), (4.2)–(4.3), (5.4), 1-loop $[1,1]=0$, and 2-loop pure 4-gluon (`nf3=0`) $= 0$, it computes and verifies $(1/\epsilon^3, 1/\epsilon^2, 1/\epsilon) = (0, 0, 0)$ (and individual master poles `L1[-2]=L2[-2]=L1[-1]=L2[-1]=0`, ruling out $S_2/\epsilon$) at `orderk=4` across all 8 helicity/reference/Ward configurations (`--++`, `-+++`, `++++`, `L-++`, `L+++`, both FDH and CDR), plus live output at `orderk=2` demonstrating the nonzero, reference-spinor-dependent, Ward-violating quadratic $O(m^2/\epsilon)$ subdivergence.
2. **Step-by-step derivation of the $[2,1]_{\Delta S}$ integrand, normalization, and Box 3 fix:**
   - Derived the gluing of the 1-loop 3-box $\mu_q^4$ representation of `arXiv:1303.6219` Eqs. (D.4)–(D.7) to $i\mathcal{M}^{[0,1]}_{\Delta S} = \frac{+i}{(4\pi)^2}(\frac{\kappa}{2})^4\langle 34\rangle^4$, tracking every factor ($\frac{1}{2}$ identical scalars, $2$ from $L\leftrightarrow R$, $(+i)^2=-1$ from propagators, $(-2)$ from 3-box normalization, $(-1)$ from 2-loop Wick rotation $\implies$ net prefactor $-2$ times $\sum_{b=1}^3 J_b^{\mathrm{Eucl}}$).
   - Derived the full 6-propagator Symanzik polynomials $(U_1,F_1)$ for Box 1 and corrected $(U_3, F_3(s, k_2^2))$ for Box 3 (fixing `#12811`'s erroneous $B=a_4-a_3$ to $B_3 = +(a_3+a_4)$).
   - Performed a complete 62-sector power-counting scan plus massive and massless Cheng–Wu evaluations in `Suite 7`, uncovering that naive $\mu_q^4$ in Box 3 creates a spurious external-leg $k_2^2$ bubble in sector `[1,2,5,6]` (massive `-1/6`, massless `0`), whereas the $k_1\leftrightarrow k_2$-symmetric numerator $\mu_q^2\mu_{q+l}^2$ (identical to $\mu_q^4$ on the 4D cut $\mu_l=0$) eliminates `[1,2,5,6]` and gives $-\frac{1}{12\epsilon}(-s)^{-2\epsilon}+O(1)$ in both massive and massless dim reg.
3. **Discussion and resolution of `arXiv:2503.01648` Sec. 3 (line 325):**
   - Quoted Sec. 3 of `arXiv:2503.01648` directly and showed why both cited pillars hold for $-\mathcal{O}_{F^3}$ ($c_{04}=2$) and not for $S_{\mathrm{ct}}$ ($c_{04}=1$): (i) `arXiv:1905.05151` ("Implications at higher loops") explicitly restricted 3-loop finiteness to *anomalous* amplitudes and flagged non-anomalous `[2,1]`/`[1,2]` cuts as *"These require further study"*; (ii) the heterotic string $R^4$ non-renormalization theorem (`arXiv:1202.3692`) applies to the strictly linear $\mathcal{H}_{\mathrm{Het.}}(\tau) = -\frac{i\alpha'}{8\kappa^2}\tau$ (`arXiv:2612.41288` Sec. 4, Eq. 71), which matches $-\mathcal{O}_{F^3}$ ($\partial_\tau^2\mathcal{H}=0$, proved 3-loop finite here) rather than the logarithmic $\mathcal{H}_{S_{\mathrm{ct}}}(\tau)\propto 1+\log\frac{\tau+i}{2i}$ ($\partial_\tau^2\mathcal{H}\neq 0$).
4. **Explicit conditional status:**
   - Stated the induced 3-loop $R^4$ physical logarithm $+\frac{1}{2}\ln\frac{-s}{\mu^2}$ (and the 4-loop cascade depending on it) explicitly as **conditional** on absence of an induced $\mathcal{O}(\epsilon^0)$ rational 1-loop $M^{[1,1]}_{\Delta S}(1^{++},2^{++},3^{--},4^{--})$ from the unknown $D$-dimensional / fermionic completion of $\Delta S$, and stated $a_2 = +\frac{1}{2}$ (and total 3-loop UV pole $-\frac{1}{\epsilon}$) as further **conditional** on the canonical IR-free 3-box $D$-dimensional completion.

---

### Request 3: Conditional status of the 4-loop $1/\epsilon^2$ coefficient (plus critical QFT sign correction)
> *"Please state the -55/36 coefficient of 1/eps^2 as conditional on the assumed nested-subdivergence formulas and on the D-dimensional completion of Delta S (which your text says can change the [2,1] pole), or compute the relevant four-loop diagrams that fix it."*

**Resolution:**
- **Sign correction:** Auditing the tree amplitude convention uncovered a sign error in `#12811` ($i\mathcal{M}^{[0,0]} = -i \to +i$, now locked four independent ways in `Suite 2` and `Suite 8`: KLT `1706.01486` Eq. 3.9, `1905.05151` Eq. 3, scalar-graviton Feynman rules, and Weinberg's universal IR pole `1706.01486` Eq. 3.8). This flips $\gamma_{R^4}$ from $-\frac{11}{3}$ to **$+\frac{11}{3}$** (now also proved analytically in closed form via the rank-4 chiral 1-mass triangle $J_{k_2}+J_{k_3} = \frac{1}{\epsilon^2}+\frac{11}{6\epsilon}$ in `Suite 8`), shifting the conditional MS $1/\epsilon^2$ pole from $-\frac{55}{36}$ to **$+\frac{55}{36}$**, conditional $\ln^2\mu^2$ from $+\frac{11}{12}$ to **$-\frac{11}{12}$**, finite-$R^4$ scheme shift from $-\frac{11}{3}\delta c_{R^4}^{\mathrm{fin}}$ to **$+\frac{11}{3}\delta c_{R^4}^{\mathrm{fin}}$**, and `[1,3]` from `(0, -3/\epsilon, -3c_{04}/\epsilon)` to **`(0, +3/\epsilon, +3c_{04}/\epsilon)`**. (`[1,2]`, bare `[4,0]`, and `[3,1]_{-O_{F^3}}` are unaffected.)
- **Explicit conditional statement:** Stated **$+\frac{55}{36}\frac{1}{\epsilon^2}$** (and the general formula $(-\frac{1}{2}a_1-\frac{2}{3}a_2)\frac{11}{3} = (\frac{3}{4}-\frac{2}{3}a_2)\frac{11}{3}$) explicitly as **conditional** on BOTH:
  1. the assumed nested-subdivergence BPHZ formulas ($A_2 = \frac{1}{2}a_1\gamma_{R^4}$, $A_3 = \frac{1}{3}a_2\gamma_{R^4}$, not computed from explicit 4-loop Feynman diagrams), AND
  2. the $D$-dimensional / off-shell completion of $\Delta S$ (which fixes $a_2 = +\frac{1}{2}$ in the canonical IR-free completion, whereas any shift $\delta a_2$ changes the $1/\epsilon^2$ coefficient by $-\frac{22}{9}\delta a_2$, and assumes $M^{[1,1]}_{\Delta S}(2,2)=0$).

---

## Summary Table: Old (Issue `#12811`) vs. Revised Values & Status

| Quantity | Old (`#12811`) | Revised | Status / Reason for Change |
| :--- | :--- | :--- | :--- |
| $i\mathcal{M}^{[0,0]}(1^{++},2^{++},3^{--},4^{--})$ | $-i\frac{[12]^4\langle 34\rangle^4}{stu}$ | **$+i\frac{[12]^4\langle 34\rangle^4}{stu}$** | Sign bug fixed (KLT, `1905.05151` Eq. 3, Feynman rules, Weinberg IR `1706.01486` Eq. 3.8) |
| $i\mathcal{M}_3^{[0,1]}$, $i\mathcal{M}_4^{[0,2]}$ | $-ic_{13}[12]^4$, $+ic_{13}^2\frac{[12]^4\langle 34\rangle^4}{s_{12}}$ | **$-ic_{13}[12]^4$, $-ic_{13}^2\frac{[12]^4\langle 34\rangle^4}{s_{12}}$** | Propagated from $i\mathcal{M}_3^{[0,0]}=-2i(k\cdot\varepsilon)^2$ & $+i/s_{12}$ (`Suite 2`) |
| $[1,2]\big|_{\mathrm{UV}}$ ($L_{\mathrm{tot}}=3$, $(2,2)$) | $\frac{c_{04}^2-4}{2\epsilon}$ (`0`, $-\frac{3}{2\epsilon}$) | **Unchanged** (`0`, $-\frac{3}{2\epsilon}$) | Both factors in Cut B flip sign; unconditional |
| $[2,1]_{-\mathcal{O}_{F^3}}$ ($L_{\mathrm{tot}}=3$) | Asserted `0` (no code) | **Proved `0`** (analytic + `Suite 4` code/output) | Request 2a: 12 graphs, 8 configs, FDH & CDR, `orderk=4` (`+ orderk=2` check) |
| Box 3 of $[2,1]_{\Delta S}$ | Wrong $B=a_4-a_3$; claimed unconditional `-\frac{1}{12\epsilon}` | **$B_3=+(a_3+a_4)$**; naive $\mu_q^4$: $-\frac{1}{6\epsilon}$ (m) / $0$ (m=0); sym $\mu_q^2\mu_{q+l}^2$: **$-\frac{1}{12\epsilon}$** | Request 2b: fixed Box 3, 62-sector & Cheng–Wu scan; stated as **conditional** |
| Induced $L_{\mathrm{tot}}=3$ $R^4$ under $S_{\mathrm{ct}}$ | Claimed unconditional $+\frac{1}{2}\ln\frac{-s}{\mu^2}$, $-\frac{1}{\epsilon}$ | **$+\frac{1}{2}\ln\frac{-s}{\mu^2}$, $-\frac{1}{\epsilon}$ (conditional)** | Request 2b & 2c: conditional on $M^{[1,1]}_{\Delta S}(2,2)=0$ & IR-free 3-box completion; `2503.01648` Sec. 3 addressed |
| $[1, 1_{R^4}]$ anomalous dim $\gamma_{R^4}$ | $-\frac{11}{3}$ | **$+\frac{11}{3}$** (unconditional) | Sign bug fixed; proved analytically via rank-4 triangle + Weinberg IR + Forde |
| 4-loop MS $1/\epsilon^2$ pole (`(2,2)`) | $-\frac{55}{36}$ (claimed exact) | **$+\frac{55}{36}$** (conditional: $(\frac{3}{4}-\frac{2}{3}a_2)\frac{11}{3}$) | Request 3 + sign fix: conditional on BPHZ nested formulas & $D$-dim $\Delta S$ |
| 4-loop $\ln^2\mu^2$ coeff (`(2,2)`) | $+\frac{11}{12}$ (claimed unconditional) | **$-\frac{11}{12}$** (conditional) | Sign fix + Request 2/3: conditional on $\beta^{\mathrm{phys}}_{R^4}=+\frac{1}{2}$ & RG pole eq |
| Finite-$R^4$ shift of 4-loop rat. $1/\epsilon$ | $-\frac{11}{3}\delta c_{R^4}^{\mathrm{fin}}$ | **$+\frac{11}{3}\delta c_{R^4}^{\mathrm{fin}}$** (unconditional) | Sign fix from $\gamma_{R^4}=+\frac{11}{3}$ |
| $[1,3]$ at $L_{\mathrm{tot}}=4$ (`--++, -+++, ++++`) | `(0, -3/\epsilon, -3c_{04}/\epsilon)` | **`(0, +3/\epsilon, +3c_{04}/\epsilon)`** (unconditional) | Sign fix from $i\mathcal{M}^{[0,2]}=-i$ (`Suite 8`) |
| $[4,0]+[3,1]_{-\mathcal{O}_{F^3}}$ $\zeta_3/\epsilon$ (`-+++`, `++++`) | `-11` claimed to remain under $S_{\mathrm{ct}}$ | **`-11`, `-275` strictly for $-\mathcal{O}_{F^3}$ model** | Request 1: removed $S_{\mathrm{ct}}$ claim; explicit extension assumptions stated |
| `arXiv:2612.41288` citations | $\mathcal{D}\mathcal{H}X_1+\mathcal{D}^2\mathcal{H}X_2$ in Eq. (B.14) | **$\partial_\tau\mathcal{H}X_1+\partial_\tau^2\mathcal{H}X_2$** in App. B, Eq. (102); added **Sec. 4, Eq. (71)** $\mathcal{H}_{\mathrm{Het.}}$ | Verified verbatim against downloaded LaTeX (sequential numbering) |
| `verify.py` runtime & scope | 7 suites, 4.93 s (no 2-loop code) | **8 suites, 208.72 s** (from-scratch 1- & 2-loop engine + 62-sector Box 3 + analytic triangle) | Zero warnings under `python3 -W error -u` from `/tmp`, exit `0` |
