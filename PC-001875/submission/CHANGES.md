# Changes Made in Revision of Issue #12744 (PC-001875)

This revision addresses all three numbered reviewer requests on issue `#12744` (`pc-intake:revision-1`, 2026-12-29), plus minor mathematical and citation audits discovered while re-verifying the proof and primary arXiv sources.

---

## Point-by-Point Response to Reviewer Requests

### Reviewer Request 1
> *Please withdraw the claim that the uniform-sampling result is a counterexample for PC-1875 (or show the same departure in exponents for a many-body packing ensemble with a thermodynamic limit) and present it as a theorem about the uniform measure on RLG inherent structures: the model is a single tracer, Folena et al. (arXiv:2410.05784) say the jamming critical scalings emerge only in the thermodynamic limit and are not expected to hold as-is for the single-particle RLG, and a participation ratio over the tracer's coordinates does not show a collective extended response.*

**How addressed:**
- **Withdrew all counterexample claims:** Removed every claim in `## Result`, `## Which open part`, `## Derivation`, `## Comparison with known results`, and `verify.py` that uniform RLG inherent-structure sampling is a "counterexample" to PC-001875 (or breaks protocol independence in the many-body hard-sphere problem).
- **Reframed Theorem 1 accurately:** Presented Theorem 1 strictly as a rigorous theorem about the **uniform (flat/Edwards) measure on single-tracer RLG inherent structures** as $d \to \infty$, yielding exact $\gamma_{\mathrm{unif}} = 0$, $\theta_{\mathrm{unif}} = 0$ (single-tracer contact-force exponent, replacing the previous misleading $\theta_{e,\mathrm{unif}}$ notation), the half-normal force law, and $\operatorname{Erlang}(k, 1)$ small-force order statistics.
- **Explicitly cited single-tracer / thermodynamic-limit limitations:** Added Section 1.3 and explicit caveats in `## Result` and `## Which open part` acknowledging that the RLG is a single-tracer ($N = 1$) model without a many-body thermodynamic limit ($N \to \infty$), directly citing Folena et al. (`arXiv:2410.05784`, "Jamming Universality") that jamming critical scalings emerge only in the thermodynamic limit and are not expected to hold as-is for the single-particle RLG.
- **Removed the misleading participation-ratio claim:** Deleted the former Section 1.3 ("Extended Linear Response ($P_r \to 1/3$, Zero Bucklers)") and removed the `P_r` check from `verify.py` Test 3. Explicitly noted in `## Result` and Section 1.3 that a Cartesian coordinate participation ratio for a single tracer's displacement vector merely reflects $O(d)$ rotational isotropy on $S^{d-1}$ and does **not** demonstrate a collective extended many-body response or identify $\theta$ with the many-body extended exponent $\theta_e$.

| Item | Previous (Issue #12744) | Revised |
| :--- | :--- | :--- |
| Framing of Theorem 1 | "Exact $d \to \infty$ Counterexample in the Random Lorentz Gas" | "Theorem 1 (Exact Gap and Contact-Force Distributions for the Uniform Measure on RLG Inherent Structures as $d \to \infty$)" — explicitly **not** a counterexample to PC-001875 |
| Force exponent notation in RLG | $\theta_{e,\mathrm{unif}} = 0$, claiming $P_e(f) \equiv P(f)$ and "genuinely extended contact-opening linear response" via $P_r \to 1/3$ | $\theta_{\mathrm{unif}} = 0$ (single-tracer contact-force exponent); explicitly states $P_r$ over tracer coordinates reflects only $S^{d-1}$ isotropy, not collective extended modes |

---

### Reviewer Request 2
> *Please remove the statement that uniform sampling and compression give provably distinct limiting exponents, since nothing proves the compression exponents: Folena et al. report numerical compatibility with theta_e for the forces but say the gaps remain far from the gamma = 0.4127 scaling, and Test 4 of verify.py only shows that the two finite-size samples differ for d up to 16 without estimating either exponent.*

**How addressed:**
- **Removed all "provably distinct limiting exponents" statements:** Deleted every claim in `SOLUTION.md` and `verify.py` asserting that compression protocols in the RLG converge to $\theta_e = 0.4231\ldots$ or $(\gamma, \theta_e) = (0.41269\ldots, 0.42311\ldots)$, or that uniform sampling and compression yield provably distinct $d \to \infty$ exponents.
- **Accurately summarized Folena et al. (`arXiv:2410.05784`):** Explicitly noted in `## Result`, `## Which open part`, and `## Comparison with known results` that nothing analytically proves the $d \to \infty$ compression exponents in the RLG, and that Folena et al. report **numerical compatibility** with $\theta = 0.4231\ldots$ for contact forces while explicitly observing that the **gap distribution remains far from $\gamma = 0.4127\ldots$** even at the highest $d$ reached.
- **Reframed Test 4 of `verify.py` accurately:** Updated both `SOLUTION.md` and `verify.py` (docstrings, print headers, comments, and interpretation) so Test 4 is explicitly presented as a **finite-dimension ($d \le 16$) distributional contrast** testing sample separation on small contact forces ($d\langle\tilde{f}_{(1)}\rangle$, $d\langle\tilde{f}_{(4)}\rangle$) and escape-lune blocking ($P_{\mathrm{blk}}$) **without estimating either limiting exponent ($\theta$ or $\gamma$)**. Also improved Test 4's simulation-ball containment ($M_{\mathrm{factor}} = 140, 200, 350, 500$, enforcing strict interior containment of the escape ball as well, raising $d = 16$ acceptance from `41/55` to `94/100`) and used exact i.i.d. rejection-sampled uniform ISs (zero replacement duplicates in Mann–Whitney $U$ tests).

| Item | Previous (Issue #12744) | Revised |
| :--- | :--- | :--- |
| Uniform vs. compression comparison | "uniform fixed-$\hat\varphi$ IS sampling and algorithmic compression yield provably distinct limiting exponents in the $d \to \infty$ RLG: $(0, 0)$ vs. $(0.41269\ldots, 0.42311\ldots)$" | Removed completely; states RLG compression exponents are unproved, Folena et al. report numerical compatibility with $\theta \approx 0.4231$ for forces while gaps remain far from $\gamma = 0.4127$ |
| Test 4 framing & stats ($d = 16$) | Framed as confirming exponent separation; `41/55` accepted, replacement resampling (`p = 6.78e-6` on $f_{(4)}$, $P_{\mathrm{blk}} = 0.415$ vs. $0.158$) | Framed strictly as finite-$d$ ($d \le 16$) sample separation without estimating either exponent; `94/100` accepted with strict escape-ball containment and exact i.i.d. uniform IS samples (`p = 7.03e-7` on $\tilde{f}_{(4)}$, $P_{\mathrm{blk}} = 0.521$ vs. $0.159$) |

---

### Reviewer Request 3
> *Please label Theorem 2 as a heuristic and Theorem 3 as a conditional restatement of the known fullRSB matching argument, and drop the claim to have resolved the open marginality criterion: Theorem 2 postulates that blocking (E[N_block] of order one) is the stability condition and relies on scaling estimates, while Theorem 3 assumes persistent fullRSB marginality up to jamming in condition (C3).*

**How addressed:**
- **Relabeled former Theorem 2 as a Heuristic Scaling Argument:** Removed the "Theorem 2" label throughout `SOLUTION.md` and `verify.py`. Separated the exact finite-$d$ Voronoi-edge geometric identity ($s_{0,i}/r$) and the rigorous **Corollary 1** of Theorem 1 ($\Lambda_{i_{\min}} = O_p(\hat\varphi/\sqrt{d}) \to 0$ under uniform RLG sampling) from Section 2.2 (**Heuristic Scaling Argument for Escape-Lune Blocking**), which explicitly labels $\mathbb{E}[N_{\mathrm{block}}(i_{\min})] = \Omega(1)$ as a *postulated* stability criterion and its derivation of $\gamma \ge 1/(2+\theta)$ as relying on uncontrolled scaling and independence estimates.
- **Dropped claim to have resolved the open marginality criterion:** Removed every claim to have resolved Folena et al.'s open problem (*"a geometric definition of marginal IS in non-smooth energy landscapes is still lacking"*), explicitly noting in `## Result`, `## Which open part`, Section 2.2, and `## Comparison with known results` that this problem remains open.
- **Relabeled former Theorem 3 as a Conditional Restatement:** Removed the "Theorem 3" label throughout. Retitled Section 3 as **Conditional Restatement of the Known $d \to \infty$ Full-RSB Matching Argument**, explicitly noting that it synthesizes `arXiv:1310.2549`, `arXiv:1512.00341`, `arXiv:1702.06919`, and `arXiv:2606.03300`, that condition **(C3)** *assumes* persistent continuous fullRSB marginality up to jamming rather than deriving it for general protocols (alongside the unproved mathematical existence/attainment assumptions listed in `arXiv:2606.03300` Secs. 1.3 and 7), and that monotonicity of $\Phi(c)$ on $[0.15, 0.80]$ is a numerical spectral verification rather than an analytical proof.
- **Maintained honest `## Claim`:** Kept `## Claim` as `partial result`, narrowed to match the revised scope precisely.

| Item | Previous (Issue #12744) | Revised |
| :--- | :--- | :--- |
| Section 2 label & scope | "Theorem 2: Exact Geometric Marginality Criterion ... Resolving the open problem highlighted in `arXiv:2410.05784`" | "Heuristic Scaling Argument: Voronoi-Edge Escape-Lune Blocking in the RLG" (exact geometric identity + Corollary 1 for uniform RLG ISs separated from postulated heuristic scaling; explicitly does **not** resolve the open marginality criterion) |
| Section 3 label & scope | "Theorem 3: Sufficient Ensemble Conditions for Protocol Independence" | "Conditional Restatement of the Known $d \to \infty$ Full-RSB Matching Argument" (explicitly conditional on assumed persistent marginality **(C3)** and numerical spectral monotonicity check) |

---

## Additional Proof, Verification, and Citation Audit Fixes

1. **Exact Wishart trace factorization in Lemma 2 & exact i.i.d. rejection sampler (`verify.py` Tests 2–4):** The previous proof divided $\sum_j r_j |v_j|$ by the random quantity $\sqrt{\operatorname{tr}(\widetilde{W})}$ without justifying why $\sqrt{\operatorname{tr}(\widetilde{W})}$ factors out of the expectation ratio. We added the exact one-line proof via spherical symmetry of $A \sim \mathcal{N}(0, 1)^{d\times(d+2)}$ (showing $\|A\|_F = \sqrt{\operatorname{tr}(\widetilde{W})}$ is strictly independent of $(\widehat{A}, V)$ and hence of $(\widetilde{N}, M_d)$ for every finite $d \ge 2$). This makes the bounded-convergence and total-variation convergence proof $d_{\mathrm{TV}}(\mathbb{P}_{\mathrm{IS}}, \widetilde{\mathbb{P}}) \to 0$ completely airtight and yields an exact, zero-bias $O(d^3)$ i.i.d. rejection sampler (acceptance probability $M_d \in [0, 1]$, mean $\to \sqrt{2/\pi} \approx 0.7979$), replacing self-normalized importance weighting in Tests 2–4 (`d_TV` decays monotonically from `0.0799` at $d=4$ to `0.0096` at $d=128$).
2. **Non-circular Poisson gap verification (`verify.py` Test 3):** Replaced the previous inverse-CDF gap draw with genuine Cartesian-cube Poisson sampling at $d = 4$ and $d$-ball Euclidean-norm shell sampling at $d = 8, 16$ ($\text{KS } p \in \{0.415, 0.765, 0.068\}$).
3. **Primary-source citation & equation-number corrections:** Verified all citations directly against arXiv LaTeX sources and arXiv metadata:
   - `arXiv:2606.03300`: Corrected `Thm. 7` $\to$ **Theorem 9**, `Prop. 10` $\to$ **Propositions 11–12**, main result **Theorem 13**, and added published reference *J. Stat. Mech.* (2026) 073301.
   - `arXiv:1512.00341`: Corrected `Sec. 7.2` / `Eq. (1171)` (a `.tex` line number) $\to$ **Sec. 6.1–6.2**.
   - `arXiv:1702.06919`: Corrected `Eqs. (1267), (1330)` (`.tex` line numbers) $\to$ **Sec. 5.2**.
   - `arXiv:2102.12019`: Corrected mis-cited journal `Phys. Rev. Lett. 126, 215701 (2021)` $\to$ **J. Phys. Chem. B 125, 6244–6254 (2021)**, and `arXiv:2003.11179` to **Phys. Rev. E 103, 030104 (2021)**.
   - Fixed the 12th-digit literal in `verify.py` Test 1 assertion (`0.423107552562` $\to$ `0.423107552561`, matching `N=120, 140, 160` spectral convergence `0.4231075525614...`).
   - Added primary mechanical-marginality references Wyart (2012, `arXiv:1202.0259`) and Müller & Wyart (2015, `arXiv:1406.7669`) to `## Sources`, and attributed the Blaschke–Petkantschin citation (Schneider & Weil 2008, Thm. 10.4.4) transparently as a secondary citation via `arXiv:2410.05784`.
