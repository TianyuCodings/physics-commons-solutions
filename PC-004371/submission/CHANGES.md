# Revision Summary for PC-4371 (`PC-004371`, Issue #12890)

This document summarizes how each numbered reviewer request on issue #12890 was addressed, together with minor bibliographic/verification cleanups performed during the revision.

---

## Reviewer Request 1: Correct Theorem 5 and related summary sentences ($p^0 = 0$ slice vs full $\mathbb{R}^4$ Euclidean family, $n = 8, 9$ vs $n \ge 10$)

**Reviewer comment:**
> 1. Please correct Theorem 5 and the related summary sentences: the lower-bound argument averages only over purely spatial momenta ($p^0 = 0$), so it does not cover the other fixed-$D=4$ Euclidean points $p = (M k^0, i M \vec{k})$ with unit $k$ in $\mathbb{R}^4$; for example, the eight momenta with $k = \pm e_a$ satisfy $P_G \le 1 = n^2/64$ for every 1PI graph, so there is no strict excess there. Either restrict the no-go to the $p^0 = 0$ slice, or use averaging over $S^3$ (which excludes equal-mass points of this $\mathbb{R}^4$ family only for $n \ge 10$) and leave $n = 8, 9$ open unless you prove them.

**What changed (old vs. new):**
- **Old statement (`SOLUTION.md` Result item 5, Which open part, Derivation Sec. 5, Comparison):** Claimed that half-space averaging on $S^2 \subset \mathbb{R}^3$ strictly forbids equal-mass ($m_{\min} = M$) fixed-$D = 4$ Euclidean holomorphy points for all $n \ge 8$ via $P_G > n^2/64$, omitting the non-zero $p^0$ Euclidean points $p_i^{(*)} = (M k_i^0, i M \vec{k}_i)$ with $k_i \in S^3 \subset \mathbb{R}^4$.
- **New statement (`SOLUTION.md` Result item 5, Which open part, Derivation Sec. 5, Verification Suite 5, Comparison):**
  1. **Purely spatial slice ($p^0 = 0$, $d = 3$, $k_i \in S^2 \subset \mathbb{R}^3$):** Explicitly restricts the $S^2$ projection bound $\max_S P_{\mathrm{bub}} > \frac{n^2}{64}$ (and the refined Welch bound $> \frac{n}{16} + \frac{n(n-3)}{24\pi}$, giving $> 1.030516$ at $n = 8$) to the $p^0 = 0$ slice, where equal-mass Euclidean holomorphy points are strictly forbidden for all $n \ge 8$.
  2. **Full fixed-$D = 4$ Euclidean family ($p_i^{(*)} = (M k_i^0, i M \vec{k}_i)$, $d = 4$, $k_i \in S^3 \subset \mathbb{R}^4$, $\sum k_i = 0$):**
     - Proves the direct $S^3$ projection Cauchy–Schwarz bound ($c_4 = \frac{4}{3\pi}$): $\max_S P_{\mathrm{bub}}(S) > \frac{n^2}{9\pi^2}$, which gives $0.720506$ ($n=8$), $0.911891$ ($n=9$), and **$1.125791 > 1$** ($n = 10$, excluding $n \ge 10$).
     - **Proves $n = 9$ rigorously via a sharper 5-line exact half-space + Welch bound:** Using the exact dimension-independent identity
       $$\mathbb{E}_{u\in S^{d-1}}\big[P_{\mathrm{bub}}(S_u)\big] = \frac{n}{16} + \frac{1}{8\pi}\sum_{i\neq j}(k_i\cdot k_j)\arcsin(k_i\cdot k_j),$$
       the elementary strict inequality $t\arcsin(t) \ge t^2$ (strict for $t \neq 0$, with $\sum_{i\neq j} k_i\cdot k_j = -n < 0$), and the Welch bound $\sum_{i,j}(k_i\cdot k_j)^2 = \operatorname{Tr}((\sum_i k_i k_i^T)^2) \ge n^2/d$, we prove
       $$\sup_{G\text{ 1PI},\,\alpha} P_G(\alpha; K) \ge \max_S P_{\mathrm{bub}}(S) \ge \mathbb{E}_{u\in S^3}\big[P_{\mathrm{bub}}(S_u)\big] > \frac{n}{16} + \frac{n(n - 4)}{32\pi}.$$
       At **$n = 9$**, this yields $> \frac{18\pi + 45}{32\pi} \approx 1.010123 > 1$, rigorously excluding equal-mass Euclidean holomorphy points $\mathcal{V}_* < 0$ across the entire $\mathbb{R}^4$ Euclidean family for **all $n \ge 9$**.
  3. **Explicit analysis of $n = 8$ in $\mathbb{R}^4$ (left open):**
     - Reproduces and verifies the reviewer's cross-polytope example $K_{\mathrm{cross}} = (\pm e_0, \pm e_1, \pm e_2, \pm e_3) \in (S^3)^8$ (full Jacobian rank $12/12$ in $\mathcal{M}_{8,D=4}^{\mathbb{C}}$), confirming $P_G(\alpha; K_{\mathrm{cross}}) = R_{01}+R_{23}+R_{45}+R_{67} \le 1 = 8^2/64$ for every 1PI graph with equality attained on the 8 antipodal-choice 1-loop bubbles (**no strict excess** $> 1$; strict $\mathcal{V}_* < 0$ holds for all $m_{\min} > M$, matching Mizera's $D=7$ bound in fixed $D=4$, while sitting on the boundary $\mathcal{V}_* \le 0$ at $m_{\min} = M$).
     - Demonstrates via the explicit balanced antipodal-breaking family $K_p(\varepsilon)$ ($\varepsilon \in (0, 0.3]$) that 1-loop bubbles alone cannot exclude $n = 8$ in $\mathbb{R}^4$ ($\max_S P_{\mathrm{bub}} = 1 - \varepsilon^2 < 1$, e.g. $0.9900, 0.9600, 0.9100$), whereas the 1-loop 8-gon cycle $C_8$ (with $\max_\alpha P_{C_8} = R_{\mathrm{circ}}^2(\{Q_r\})$) jumps strictly above $1$ (`1.025175`, `1.075602`, `1.126178`).
     - Explicitly leaves **open** whether $\inf_{K\in (S^3)^8,\sum k_i = 0} \sup_{G\text{ 1PI},\,\alpha} P_G(\alpha; K)$ equals $1$ or is strictly less than $1$.
- **Updated verification (`verify.py` Suite 5):** Verifies $c_3 = 1/2$, $c_4 = 4/(3\pi)$, the exact half-space expectation identity against Monte Carlo on $S^2$ and $S^3$, random balanced ensembles on $S^2$ ($n = 8$) and $S^3$ ($n = 9, 10$), the $n = 8$ cross-polytope $K_{\mathrm{cross}}$ (Jacobian rank $12/12$, all-1PI bound $= 1$, sampled $C_8$ and $K_{4,4} \le 1$), and the explicit family $K_p(\varepsilon)$ (bubbles $= 1 - \varepsilon^2 < 1$, 1-loop $C_8$ Symanzik value $= R_{\mathrm{circ}}^2 > 1$).

---

## Reviewer Request 2: Narrow Theorem 6 and the matching gapless claim to what is shown

**Reviewer comment:**
> 2. Please narrow Theorem 6 and the matching gapless claim to what is shown, namely that in the one-loop photon-mass triangle the anomalous threshold moves to infinity (a regulated form of the mechanism in arXiv:2310.12199, Sec. 6), or else define a specific dressed or inclusive observable and show that the singularity survives in it after all contributions are included.

**What changed (old vs. new):**
- **Old statement (`SOLUTION.md` Result intro & item 6, Which open part, Derivation Sec. 6, Verification Suite 6, Comparison):** Claimed that because the one-loop photon-mass triangle $\mathrm{Tri}(s; \mu)$ is IR-finite with hard pinch energy $\ell_*^0 > 0$, no Faddeev–Kulish coherent dressing, Weinberg multiplicative subtraction, or Bloch–Nordsieck inclusive soft summation can remove or bound $s_*(\mu)$, and concluded that the connecting on-shell holomorphic domain for massive charged legs collapses to $\emptyset$ as $\mu \to 0^+$ even after passing to IR-finite prescriptions.
- **New statement (`SOLUTION.md` Result intro & item 6, Which open part, Derivation Sec. 6, Verification Suite 6, Comparison, and `verify.py` Suite 6 header):**
  - Narrowed Theorem 6 (`Anomalous Threshold Escape and IR-Finiteness of the One-Loop Massive-Photon Triangle`) and every matching summary sentence strictly to what is proved:
    1. In the one-loop massive-photon-regulated scalar triangle $\mathrm{Tri}(s; \mu)$ and its in-in combination $\mathrm{Exp}_2^{\mathrm{tri}}(s; \mu) = \mathrm{Tri}(s; \mu) + \mathrm{Cut}_{s_1}\mathrm{Tri}(s; \mu)$ (a strictly on-shell photon-mass-regulated realization of the mechanism in `arXiv:2310.12199`, Sec. 6), the anomalous threshold moves to infinity as $|s_*(\mu)| = \sqrt{\frac{m_2^2(s_1-m_1^2)^2}{\mu^2} + (m_1^2-m_2^2)(s_1-m_2^2)} \to +\infty$ as $\mu \to 0^+$.
    2. Along an upper-half-plane semicircle $|s| = R$ in the $s$-plane, $[\mathrm{Tri}^\dagger]_{\curvearrowright s} = \mathrm{Exp}_2^{\mathrm{tri}}$ ($\Delta = 0$) iff $R > |s_*(\mu)|$ (equivalently, in the $p_1$-rest-frame boost variable $|p_2^+| = z_0$, iff $z_0 > |p_{2,*}^+| = m_2\sqrt{\frac{1+v_\gamma(\mu)}{1-v_\gamma(\mu)}} \iff v_2(z_0) > v_\gamma(\mu)$), with mismatch $\Delta = \frac{4\pi^2}{\sqrt{\lambda(s, s_1, m_2^2)}}$ once $R < |s_*(\mu)|$.
    3. Both $\mathrm{Tri}(s; \mu)$ and $\mathrm{Cut}_{s_1}\mathrm{Tri}(s; \mu)$ are strictly IR-finite as $\mu \to 0^+$ with hard pinch photon energy $\ell_*^0(\mu) \to \frac{s_1 - m_1^2}{2\sqrt{s_1}} > 0$, showing that within this individual diagram the escape is a hard-photon, IR-finite effect unaffected by purely soft ($\Lambda < \ell_*^0$) multiplicative factors.
  - **Removed** all claims that this single-diagram calculation proves domain collapse for Faddeev–Kulish dressed observables, Bloch–Nordsieck inclusive observables, or full gapless QED, and **explicitly stated as open** whether the singularity at $s_*(\mu)$ survives or cancels once all virtual, real-emission, and dressing contributions are summed in a complete specified dressed or inclusive QED observable.

---

## Additional Verification & Citation Cleanups

1. **Theorem 4(b) exact rational dual certificate (`SOLUTION.md` Derivation Sec. 4, `verify.py` Suite 4):** Added the explicit 12-term zero-slack rational dual identity proving $\frac{2}{3}(S_1+S_2) - \frac{1}{3}S_0 \le \frac{11}{12}$ (verified in exact `fractions.Fraction` arithmetic in Suite 4) together with the 3-regime analytic interpolation proving $P_G(\alpha; K(\theta)) \le \frac{11}{12}$ across all $\theta \in [-\pi/3, \pi/3]$.
2. **Exact equation numbers and author metadata verified from arXiv sources (`SOLUTION.md`, `verify.py`):**
   - Fixed `arXiv:2502.13021` Sec. 2.3 waveform time-delay reference from `.tex` line number `Eq. (1360)` to exact per-section `Eq. (2.73)` (`jheppub-arxiv.sty`), and added missing co-author `C. Pasiecznik` to `## Sources`.
   - Fixed `arXiv:2505.04702` Sec. 6.2 sign-slip reference from `.tex` line number `Eq. (119)` to exact per-section `Eqs. (6.26)–(6.27)` (`jheppub.sty`).
   - Fixed `arXiv:2608.18205` author initials from `F. Brandts, S. Hollweck` to `K. Brandts, J. Hollweck` (verified from `main_arxiv1.tex`).
   - Updated `## Comparison with known results` to note issue #12890 accurately.
