# Revision Summary for PC-003952 (Issue #12877 — Revision 1)

This document provides a point-by-point response to each reviewer request on [GitHub Issue #12877](https://github.com/OpenRSI-Foundation/physics-commons/issues/12877), together with additional mathematical-rigor fixes verified during our line-by-line audit.

---

## Response to Reviewer Requests

### Request 1: Missing hypothesis $\int_{(0,\infty)} s\,d\tau(s) = \infty$ when $M_\tau = 1$ in Theorem 1
> *"Please add to the statement of Theorem 1 the condition that the integral of s dτ diverges when M_τ = 1, which your converse proof already uses, because dτ = δ(s − 1) gives F_C = −1/(1+z) and G2 = Z(1+z)/z, which tends to Z rather than 0."*

- **Changes in `SOLUTION.md`:**
  - Added the explicit condition **"with $\int_{(0,\infty)} s\,d\tau(s) = \infty$ whenever $M_\tau = 1$"** directly into the biconditional statement of **Theorem 1** under (A1)–(A4).
  - Expanded Theorem 1 (statement and proof) to give the complete **three-way classification** when (A4) is relaxed to $G_2(z) \ge 0$ on $(0,\infty)$ (matching Umemoto's Definition 1 with contact term $b_0 \equiv \lim_{z\to+\infty} G_2(z) \ge 0$):
    1. $M_\tau < 1 \iff b_0 = 0$ and $\int_{[0,\infty)} d\mu = \frac{Z_{\mathrm{IR}}}{1 - M_\tau} < \infty$;
    2. $M_\tau = 1$ with $\int_{(0,\infty)} s\,d\tau(s) = \infty \iff b_0 = 0$ and $\int_{[0,\infty)} d\mu = \infty$;
    3. $M_\tau = 1$ with $\int_{(0,\infty)} s\,d\tau(s) < \infty \iff b_0 = \frac{Z_{\mathrm{IR}}}{\int_{(0,\infty)} s\,d\tau(s)} > 0$ (violating (A4)).
  - Explicitly included the reviewer's counterexample $d\tau(s) = \delta(s - 1)\,ds \implies F_C(z) = -\frac{1}{1+z}$, $G_2(z) = \frac{Z_{\mathrm{IR}}(1+z)}{z} = \frac{Z_{\mathrm{IR}}}{z} + Z_{\mathrm{IR}} \to Z_{\mathrm{IR}} \neq 0$ in both `## Result` and `## Derivation`, and noted that this contact-term propagator also provides exact pointwise $+1$ saturation of the Theorem 2(a) RG-rate inequality at every $p > 0$.
- **Verification in `verify.py`:**
  - Added `verify_theorem_1` Section 1c testing both $d\tau = \delta(s - 1)$ (verifying $G_2(z) = Z_{\mathrm{IR}}/z + Z_{\mathrm{IR}} \to Z_{\mathrm{IR}}$ to $< 10^{-14}$ on $\mathbb{C}_+$ and Herglotz positivity with $b_0 = Z_{\mathrm{IR}} > 0$) and the two-atom example $d\tau = \frac{1}{2}\delta(s-1) + \frac{1}{2}\delta(s-3)$ (verifying $b_0 = Z_{\mathrm{IR}}/I_1 = Z_{\mathrm{IR}}/2$ and $\int d\mu = Z_{\mathrm{IR}} I_2/I_1^2 = \frac{5}{4} Z_{\mathrm{IR}}$ to $< 10^{-13}$).
  - Added `verify_theorem_2` Model D verifying exact pointwise saturation $\frac{d\eta_{\mathrm{eff}}}{d\ln p} \equiv +\eta_{\mathrm{eff}}(2-\eta_{\mathrm{eff}})$ (to $< 10^{-12}$) for $G_2(z) = Z_{\mathrm{IR}}/z + Z_{\mathrm{IR}}$.

---

### Request 2: Extra UV assumption required by Item 4
> *"Please state the extra assumption that item 4 needs, for example a positive fixed-point anomalous dimension, because Theorems 1–3 alone also allow F_C = −0.5/(1+z), which gives the positive propagator G2 = Z[1/z + 1/(z+2)] with a normalizable spectral measure (M_τ = 0.5) and ultraviolet anomalous dimension 0."*

- **Changes in `SOLUTION.md`:**
  - Rewrote **Item 4** in `## Result` into two cleanly separated parts:
    - **Unconditional constraints (from Theorems 1–3 alone):** Excludes UV softening $G_2(z) = o(1/z)$ (hence $\eta_{\bar g}^* = -2$), confines any non-free Källén–Lehmann-positive propagator to $F_C(p^2) < 0$, $0 < M_\tau \le 1$, $0 < \eta_{\mathrm{eff}}(p) < 2$ at every finite $p > 0$ obeying the RG-rate speed limit, $\eta_h^* \in [0, 2]$ (when the limit exists, already forcing broken split symmetry $\eta_h^* \ge 0 \neq \eta_{\bar g}^* = -2$), and $-V_2(r) > \frac{G_N}{4\pi r}$.
    - **Conditional non-normalizability and super-$1/r$ short-distance divergence:** Explicitly states that Theorems 1–3 alone allow $M_\tau < 1$, normalizable spectral measures, $\eta_h^* = 0$, and $O(1/r)$ short-distance potentials—citing the reviewer's counterexample $F_C(z) = -\frac{1}{2(1+z)} \implies G_2(z) = Z_{\mathrm{IR}}[\frac{1}{z} + \frac{1}{z+2}]$ ($M_\tau = \frac{1}{2}$, $\int d\mu = 2 Z_{\mathrm{IR}}$, $\eta_h^* = 0$, $-V_2(r) \sim \frac{2 G_N}{4\pi r}$). Proves and states that non-normalizability ($M_\tau = 1$, $\int d\mu = \infty$) and strictly super-$1/r$ divergence ($\lim_{r\to 0^+} r|V_2(r)| = +\infty$) follow **if and only if** the additional UV hypothesis $\lim_{z\to+\infty} z G_2(z) = +\infty$ (equivalently $1 + z F_C(z) \to 0$) is imposed—which is implied in particular by a **strictly positive UV fixed-point anomalous dimension** $\eta_h^* \in (0, 2)$ (with power-law UV scaling $G_2(z) \sim c\,z^{-(1-\eta_h^*/2)}$ yielding $-V_2(r) \sim \frac{c\,\Gamma(\eta_h^*)\sin(\pi\eta_h^*/2)}{2\pi^2\,r^{1+\eta_h^*}}$).
- **Verification in `verify.py`:**
  - Added `verify_theorem_1` Section 1d and `verify_theorem_2` Model E explicitly testing $F_C(z) = -\frac{0.5}{1+z} \implies G_2(z) = Z_{\mathrm{IR}}[1/z + 1/(z+2)]$: confirms (A1)–(A4), total normalizable weight $2 Z_{\mathrm{IR}}$, exact $\eta_{\mathrm{eff}}(p) = \frac{2p^2}{(p^2+1)(p^2+2)} \to 0$ as $p \to \infty$, compliance with the RG-rate inequality, and $O(1/r)$ short-distance potential $4\pi r(-V_2(r)) \to 2 Z_{\mathrm{IR}}$.
  - Added `verify_theorem_1` Section 1e verifying a borderline $\eta_{\mathrm{UV}} = 2$, $b_0 = 0$ propagator ($G_2(z) \sim 1/\ln z \to 0$).

---

### Request 3: Honest revision of novelty claims and citation of earlier work
> *"Please revise the statement that the form-factor characterization and its dichotomy are new, and cite earlier work: Lemma 1 of Umemoto (Zenodo 24971735, December 2026) gives the Stieltjes criterion for a positive spin-2 propagator and calls it classical, and Becker and Reuter (arXiv:1407.5848) already note that a Källén–Lehmann representation excludes negative anomalous dimensions."*

- **Changes in `SOLUTION.md`:**
  - Removed the erroneous claim in `## Comparison with known results` (and throughout) that the Stieltjes / Complete-Bernstein form-factor characterization and its normalizability dichotomy are new.
  - Reframed **Theorem 1** explicitly as the Weyl form-factor ($F_C(z)$) translation of the classical Stieltjes–Complete Bernstein reciprocity theorem, citing **Umemoto ([doi:10.5281/zenodo.24971735](https://doi.org/10.5281/zenodo.24971735), December 2026, Sec. 2 Def. 1 & Lemma 1, p. 3, and Sec. 6)** and **Anonymous ([doi:10.5281/zenodo.24767903](https://doi.org/10.5281/zenodo.24767903), December 2026, Sec. 2 Prop. 1)**, both of which explicitly note its classical character.
  - Explicitly cited **Becker and Reuter ([arXiv:1407.5848](https://arxiv.org/abs/1407.5848), Sec. 1 Eqs. (1.1)–(1.6), Sec. 2)** in Theorem 2(a), `## Sources`, and `## Comparison with known results` for establishing that a positive Källén–Lehmann representation excludes negative anomalous dimensions ($\eta < 0$) and contrasting single-metric ($\eta_N < 0$, $\eta_N^* = -2$) with bi-metric flows (which admit a semi-classical regime with $\eta^{\mathrm{dyn}} > 0$).
  - Also explicitly attributed: **Nagao and Suzuki ([arXiv:2612.09887](https://arxiv.org/abs/2612.09887), Thm. 1, Eq. (3.16))** for the scale-by-scale lower bound $\eta_{\mathrm{eff}}(p) \ge 0$; **Bonanno–Denz–Pawlowski–Reichert ([arXiv:2102.02217](https://arxiv.org/abs/2102.02217), Sec. III.A, Eq. (27))** for the Oehme–Zimmermann vanishing total-weight sum rule; and **Matsui ([arXiv:2610.25994](https://arxiv.org/abs/2610.25994), Sec. III, Eq. (8))** (and Umemoto p. 3) for the Källén–Lehmann lower bound $-V_2(r) \ge \frac{G_N}{4\pi r}$.
  - Clearly delineated what **is** genuinely new in this submission: (1) the sharp second-order differential RG-rate inequality $\left|\frac{d\eta_{\mathrm{eff}}}{d\ln p}\right| \le \eta_{\mathrm{eff}}(2-\eta_{\mathrm{eff}})$ and integrated crossover speed limit (Theorem 2(a)); (2) the gapped Hankel criteria, zero-timelike-root Taylor truncation obstruction, and ghost-free $[N-1/N]$ Stieltjes–Padé resummation proved via the exact product remainder identity (Theorem 2(b)); and (3) the first-moment non-decoupling mass identity for $\eta_{\bar g}^* = -2$, sharp Cauchy–Schwarz Newtonian-core depth bound, and self-contained distributional/Tauberian short-distance divergence for arbitrary nonnegative measures (Theorem 3(b)–(c)).
- **Verification in `verify.py`:**
  - Added `verify_literature_audit` Section 4b cross-checking Umemoto's Eq. (10) UV phase/anomalous-dimension formula for Knorr's analytic propagator (`2606.18343`) at $g_* = 1/2$, reproducing $\alpha_\beta$ at $\beta \in \{-1, 2.0, 2.5, 2.8\}$ and the ceiling-crossing window $\beta \in (2.5823, 2.8216)$ where $\eta_{\mathrm{UV}} > 2$ violates Theorem 2(a).

---

## Additional Rigor Improvements Made During Proof Audit

1. **Self-contained proof of Theorem 1 Step 2:** Replaced the citation to an unopened textbook theorem (`Schilling–Song–Vondraček, Thm. 6.2`) with a direct 5-line derivation of the Complete-Bernstein representation of $f(z) = Z_{\mathrm{IR}}/G_2(z)$ from the Nevanlinna integral representation, ensuring every reference in `## Sources` was opened and verified.
2. **Fixed Gauss quadrature remainder proof in Theorem 2(b):** Replaced the classical $C^{2N}$ Peano remainder on $g(t) = 1/t$ (which fails at $t = 0$ when $\operatorname{supp}(d\tau)$ is unbounded) with the completely elementary, exact algebraic identity $M_\tau - \sum_{k=1}^N w_k = \int_{[m_{\mathrm{gap}}^2,\infty)} \prod_{k=1}^N (1 - s_k/s)^2 d\tau(s) > 0$. Verified in `verify.py` to $< 4 \times 10^{-13}$ for both a normalizable ($M_\tau = 0.72$) and an exact closed-form non-normalizable ($M_\tau = 1, \int s\,d\tau = \infty$, $G_2(z) = (\sqrt{z}\arctan\sqrt{z})^{-1}$) gapped model, alongside strict pole interlacing $m_{\mathrm{gap}}^2 < s_1 < M_1^2 < \cdots < s_N < M_N^2$ and the strengthened zero-timelike-root proof for all finite Taylor truncations.
3. **Measure-theoretic precision & self-contained Tauberian proof in Theorem 3:** Formulated Theorem 3 for finite signed Borel measures $d\mu_{\mathrm{cont}} = d\mu_+ - d\mu_-$ (so Stelle saturation by $d\mu_- = G_N\delta_{g_* M_{\mathrm{Pl}}^2}$ lies inside the stated class, with strict inequality for pole-free $L^1$ continua), justified the 3D Fourier transform rigorously via tempered-distribution duality for all $\eta_h^* \in (0, 2)$ (including $\eta_h^* \ge 1$ where the naive Riemann sine integral diverges), and replaced the heuristic pointwise Stieltjes-inversion step with a self-contained weak-$\ast$ Stone–Weierstrass Tauberian proof (establishing closed unital subalgebra closure of $\overline{\operatorname{span}\{f_w\}}$ via exact partial fractions) verified on both smooth and purely discrete atomic measures.
4. **Corrected bibliographic locators:** Verified every section/equation locator directly against the source TeX/PDF files (fixing `arXiv:2004.06810` to `Abstract, Sec. II.1, Sec. III.4, Sec. III.5, Secs. IX.1–IX.5, Sec. X`; `arXiv:2102.02217` to `Sec. III.A`; `arXiv:2606.13098` to `Secs. 6–7`; `arXiv:2606.19321` to `App. C`; and `arXiv:2610.25994` to `Sec. III Eqs. (7)–(8)`).
