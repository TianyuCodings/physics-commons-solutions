# Revision Summary (`CHANGES.md`) — Response to Reviewer Feedback on Issue #12920 (`PC-5303`)

This revision addresses every point raised by the reviewer on issue `#12920`, plus additional equation-number and normalization audits performed against the downloaded primary sources.

---

## Response to Reviewer Request 1: Prior-work attribution, EKO/NNPDF4.0 consistency, and transparent factorization of the $\approx 1.31$ enhancement

### What was wrong in issue #12920
- **Omitted prior credit for *Different Scales*:** Issue #12920 presented the threshold boundary condition $I_b^{(4)}/I_c^{(3)} = m_c^2/m_b^2$ as if prior literature only used common-scale scaling, overlooking Lyonnet et al. (`arXiv:1504.05156`, Sec. 2.3 Eq. (2.16) and Sec. 2.5 Fig. 4), who already introduced the *Different Scales* input $b_1(x,m_b) = (m_c^2/m_b^2)\,c_1(x,m_c)$.
- **False claim of EKO / NNPDF4.0 omission and spurious $-14\% / +16\%$ corrections:** Issue #12920 falsely asserted that EKO (`arXiv:2202.02338`) and NNPDF4.0 (`arXiv:2208.08372`) omitted the $\mathcal{O}(\alpha_s)$ heavy-quark matching kernels $K_{QQ}^{(1)}$ and $K_{gQ}^{(1)}$ from Ball et al. (`arXiv:1510.00009`), and consequently claimed a spurious $-14.1\%$ correction to $I_c^{(4)}$ and a $+16\%$ upward shift of NNPDF4.0's 3FNS charm momentum fraction ($0.62\% \to 0.72\%$).
- **Opaque framing of the $\approx 1.31$ enhancement:** The $T_{bb}(m_b)/T_{cc}(m_b) \approx 1.31$ ratio was presented without decomposing it into its two known physical factors.
- **Additional mis-cited equations fixed:** `arXiv:1510.00009` Appendix Eqs. (20a)–(20b) had been mis-cited as "Eq. (A.1)"; `arXiv:1510.02491` Sec. 4.1 Eqs. (4.4)–(4.5) had been mis-cited as "Eq. (3.11)".

### Changes made
1. **Explicit credit to Lyonnet et al. (`arXiv:1504.05156`):** In `SOLUTION.md` (`## Result`, `## Derivation` Sec. 1.1, `## Sources`, `## Comparison with known results`), we explicitly credit Lyonnet et al. [Sec. 2.3 Eq. (2.16), Eq. (2.17), Sec. 2.5 Fig. 4] for formulating the *Different Scales* boundary condition $b_1(x,m_b) = (m_c^2/m_b^2)\,c_1(x,m_c)$ alongside *Same Scales*.
2. **Withdrawal of the false EKO/NNPDF4.0 omission claim and $-14\% / +16\%$ corrections:** Direct audit of EKO's source (`src/ekore/operator_matrix_elements/unpolarized/space_like/as1.py`) and `verify.py` Module 1 (`eko_A_hh_n2`, `eko_A_gh_n2`) confirms that EKO **already implements** $A_{HH}^{(1)}$ and $A_{gH}^{(1)}$ from `1510.00009` Appendix Eqs. (20a)–(20b), and that at $N=2$ they equal $K_{QQ}^{(1)}(2,L) = \frac{32}{9}L - \frac{136}{27} = -K_{gQ}^{(1)}(2,L)$ identically (`< 1e-14`). We removed all claims of omission and the $-14\% / +16\%$ NNPDF4.0 correction from `SOLUTION.md` and `verify.py`.
3. **Positive consistency check against NNPDF4.0 Table S1 (`arXiv:2208.08372`):** In `SOLUTION.md` (Sec. 1.6) and `verify.py` Module 2, we verify that our $N=2$ transfer matrix *with* $A_{HH}^{(1)}$ included reproduces NNPDF4.0 Table S1's published 4FNS-to-3FNS PDF-uncertainty Jacobian $\sigma_{\rm pdf}^{(4)}/\sigma_{\rm pdf}^{(3)} = 0.815, 0.821, 0.857$ (at $m_c = 1.38, 1.51, 1.64\text{ GeV}$) to $1\text{--}2\%$ (our $0.7994, 0.8306, 0.8581$, versus $0.9385, 0.9665, 0.9913$ without $A_{HH}^{(1)}$).
4. **Transparent factorization of $\approx 1.31$ and honest restatement of novelty:** In `SOLUTION.md` (`## Result`, Sec. 1.4 table, `## Comparison with known results`) and `verify.py` Module 2, we explicitly factorize $T_{bb}(m_b)/T_{cc}(m_b) = 1.3144$ (Pole $1.51/4.92\text{ GeV}$) into:
   - LO non-singlet charm evolution from $m_c$ to $m_b$: $(\alpha_s^{(4)}(m_c)/\alpha_s^{(4)}(m_b))^{32/75} = \mathbf{1.2317}$ (full NNLO 4FNS $1/E_{cc}^{(4)} = 1.2445$), times
   - Known 1-loop heavy-quark matching ratio: $K_{bb}(m_b)/K_{cc}(m_c) = 0.91427/0.86049 = \mathbf{1.0625}$,
   giving $1.2317 \times 1.0625 = \mathbf{1.3087}$ (NNLO $\times$ 1L $= 1.3224$, residual $-0.6\%$ from singlet gluon return and $A_{qq,b}^{\rm NS,(2)}$; and analogously in $\overline{\text{MS}}$: $1.2564 \times 1.0753 = 1.3510$, or NNLO $1.2716 \times 1.0460 = 1.3301 \to 1.3230$). We clearly delimit what IS new beyond EKO/Lyonnet: the closed momentum-conserving $N=2$ $2\times 2$ VFNS transfer matrix for independent $x$-shapes, the RGE-fixed 2-loop heavy-quark matching logarithms $K_{iQ}^{(2),\rm log}$ and $\overline{\text{MS}}$–pole shift $\Delta K_{QQ}^{(2),\overline{\text{MS}}-\text{OS}} = (+\frac{1024}{27} - \frac{256}{9}L_{\overline{\text{MS}}})a_s^2$ (explicitly absent in EKO `as2.py`, cutting matching-scale spread at $M_Z$ from $11.69\%$ to $2.38\%$), and the radiative $T_{bc}$ floor / momentum-compensation decomposition ($R/r_0 \in [0.916, 1.632]$ at $M_Z$).
5. **Corrected equation citations:** Replaced `1510.00009` "Eq. (A.1)" with **Appendix Eqs. (20a)–(20b)** and `1510.02491` "Eq. (3.11)" with **Sec. 4.1, Eqs. (4.4)–(4.5)** throughout `SOLUTION.md` and `verify.py`.

---

## Response to Reviewer Request 2: Multi-operator interference in $r_0$ and actual printed equation numbers of `hep-ph/0002240`

### What was wrong in issue #12920
- **Unqualified OPE range $r_0 = (0.34\text{--}1.0)\,m_c^2/m_b^2$:** Issue #12920 quoted $(0.34\text{--}1.0)\,m_c^2/m_b^2$ as a general theoretical range without warning that opposite-sign operator interference can push $r_0$ outside this interval or flip its sign.
- **Non-existent TeX line numbers cited as equation numbers:** Issue #12920 cited `Eqs. (1030-1066), (1422), (1438), (1504)` of Franz, Polyakov, and Goeke (`arXiv:hep-ph/0002240`), which were raw LaTeX source line numbers rather than printed equation numbers.
- **Normalization ambiguity:** Issue #12920 wrote the $\mathcal{O}_{4q}$ coefficient as $-\alpha_s^2/(15 m_Q^2)$ in one place by absorbing the $\frac{1}{2}$ from $\frac{1}{2(P\cdot n)^2}$.

### Changes made
1. **Replaced all TeX line numbers with verified printed PDF equation numbers of `hep-ph/0002240`:** Checked directly against the compiled PDF (`paper.pdf`) of `hep-ph/0002240` and replaced every line-number citation with the true printed numbers:
   - `"Eqs. (1030-1066)"` $\to$ **Eq. (48)** (Sec. 2.2.6, pp. 10–11; alongside **Eq. (47)**),
   - `"Eq. (1422)"` $\to$ **Eq. (68)** (Sec. 3.4, p. 15; alongside **Eq. (67)**),
   - `"Eq. (1438)"` $\to$ **Eq. (69)** (Sec. 3.4, p. 15),
   - `"Eq. (1504)"` $\to$ **Eq. (72)** (Sec. 3.4, p. 16; alongside **Eqs. (70)–(71)**).
2. **Withdrawn as an unconditional range and replaced by an explicit multi-operator interference analysis:** In `SOLUTION.md` (`## Result`, Sec. 2.2–2.3) and `verify.py` Module 3, we:
   - State explicitly that the convex hull $r_0/(m_c^2/m_b^2) \in [r_{\alpha_s}^2, 1] = [0.3425, 1.0000]$ ($\overline{\text{MS}}$) / $[0.3775, 1.0000]$ (Pole) holds **only under single-operator dominance or same-sign contributions ($\xi_1, \xi_2 \ge 0$)** and is **not** a general theoretical bound.
   - Derive and verify numerically the exact interference formula $r_0/(m_c^2/m_b^2) = (1 + \xi_1 r_{\alpha_s} + \xi_2 r_{\alpha_s}^2)/(1 + \xi_1 + \xi_2)$, explicitly displaying the counterexamples requested by the reviewer (for $\xi_2 = 0$):
     - $\xi_1 = -0.5$ ($x_{\rm raw} = \xi_1/\alpha_s(m_c) = -1.30$): $r_0/(m_c^2/m_b^2) = \mathbf{+1.4147}$ ($\overline{\text{MS}}$) / $+1.3856$ (Pole), exceeding $1.0\,m_c^2/m_b^2$;
     - $\xi_1 = -1.2$ ($x_{\rm raw} = -3.13$): $r_0/(m_c^2/m_b^2) = \mathbf{-1.4885}$ ($\overline{\text{MS}}$) / $-1.3135$ (Pole), flipping sign;
     - Full sign-flip window $r_0 < 0$ for $\xi_1 \in (-1.7087, -1.0000)$ ($\overline{\text{MS}}$) / $(-1.6276, -1.0000)$ (Pole).
   - Clearly label the three single-operator numbers ($\mathcal{O}_{G^3}, \mathcal{O}_{qGq}, \mathcal{O}_{4q}$) strictly as conditional single-operator-dominance benchmarks, with exact operator definitions and unambiguous $\mathcal{M}_k \equiv \frac{1}{2(P\cdot n)^2}\langle N|\mathcal{O}_k|N\rangle$ normalization matching `verify.py` lines 996–1001.

---

## Response to Reviewer Request 3: Redone HERA correlated $\chi^2$ fit and removal of the unsourced "1–2% momentum sum rule ceiling"

### What was wrong in issue #12920
- **Naive signal-over-total-error calculation mislabeled as 95% CL bounds:** In issue #12920, `verify.py` simply compared $\Delta\sigma_{\rm IB}$ against each HERA bin's total error ($\sum_i (\Delta\sigma_i/\delta\sigma_i)^2 = 3.84$), with no perturbative QCD baseline, no data-minus-theory residuals, and no correlated systematic covariance matrix.
- **Unsourced "1–2% momentum sum rule ceiling":** Issue #12920 invoked a "1–2% momentum sum rule ceiling" with no derivation and no global-fit source.

### Changes made
1. **Redone as a genuine fixed-baseline correlated $\chi^2$ fit (`SOLUTION.md` Sec. 3, `verify.py` Module 4):**
   - Embedded all 27 combined H1+ZEUS beauty cross-section measurements (`arXiv:1804.01019` Table 3), the official 167-source correlated experimental systematic covariance matrix (xFitter / NNPDF4.0 commondata, cross-checked to $3.8\times 10^{-16}$), and all 5 published perturbative QCD baselines + HERAPDF2.0 FF3A theory uncertainty band extracted from Figs. 9 & 11 of `1804.01019`.
   - Validated the embedded covariance and all 5 baselines against Paper Table 4 of `1804.01019` (`chi2(t0) = 33.53` vs `33` [FF3A], `33.56` vs `33` [RTOPT NLO], `38.95` vs `37` [ABMP16 NLO], `43.92` vs `41` [ABMP16 NNLO], `46.22` vs `45` [RTOPT NNLO]).
   - Computed exact correlated $\chi^2$ fits on the 6 high-$Q^2$ points ($Q^2 \ge 200\text{ GeV}^2$) using the unbiased HERA/NNPDF $t_0$ theory-scaled covariance plus correlated FF3A theory band (`chi2_0 = 4.13`), reporting best-fit $\hat I_b \pm \sigma_I$, one-sided physical profile-likelihood 95% CL upper limits ($\Delta\chi^2 = 2.71, I_b\ge 0$), and truncated-Gaussian Bayesian 95% CL upper limits ($I_b\ge 0$) in both LO ACOT-$\chi$ and massless 5FNS:
     - **Sea-like:** $+0.01 \pm 0.22\%$, Prof95 $\le 0.38\%$, Bayes95 $\le 0.45\%$ (ACOT-$\chi$); $+0.03 \pm 0.17\%$, Prof95 $\le 0.31\%$, Bayes95 $\le 0.35\%$ (5FNS).
     - **BHPS:** $-0.85 \pm 8.15\%$, Prof95 $\le 12.57\%$, Bayes95 $\le 15.42\%$ (ACOT-$\chi$); $-1.38 \pm 8.90\%$, Prof95 $\le 13.33\%$, Bayes95 $\le 16.57\%$ (5FNS).
     - **Hard valence:** $-6.39 \pm 42.55\%$, Prof95 $\le 63.88\%$, Bayes95 $\le 79.29\%$ (ACOT-$\chi$); $-8.42 \pm 45.30\%$, Prof95 $\le 66.57\%$, Bayes95 $\le 83.43\%$ (5FNS).
   - Included explicit cross-checks with data-scaled covariance (diagnosing D'Agostini downward bias), `ABMP16 NNLO`, and `HERAPDF2.0 NNLO RTOPT`, and displayed the previous zero-residual uncorrelated numbers (`0.29%` Sea, `12.48%` BHPS, `64.36%` Hard) explicitly **relabeled as rough sensitivity estimates** side-by-side in the table.
   - Explicitly stated the fixed-baseline linear-approximation caveat for large $I_b$ (valence/hard shapes).
2. **Removed the unsourced "1–2% momentum sum rule ceiling":** Deleted the unsupported claim entirely. Replaced it in `SOLUTION.md` (`## Result`, Sec. 3.2) with the exact statement that $\sum_i I_i(\mu)=1$ alone imposes only $I_b \le 1$, that a tighter momentum-conservation bound requires a global PDF fit freeing $b^+(x)$ (not yet performed, `1504.05156`, `2402.11344`), and cited the continuum physical-point $N_f=2+1+1$ lattice QCD sum $\langle x\rangle_{u+d+s+c+g}(2\text{ GeV}) = 0.995(60)(29)$ ($\pm 6.7\%$ combined uncertainty; ETMC `arXiv:2607.21230`, Table II) for factual context.

---

## Files Updated
- `/workspace/submission/PC-005303/SOLUTION.md`: Fully revised solution implementing all changes above with exact required headings and verified printed citations.
- `/workspace/submission/PC-005303/verify.py`: Fully revised standalone verification script (Python 3 stdlib + `numpy` + `scipy`, zero network/external files, runs in `~4.5 s`, exits `0`) reproducing every equation, table, interference counterexample, NNPDF4.0 Table S1 consistency check, and correlated HERA $\chi^2$ fit.
- `/workspace/submission/PC-005303/CHANGES.md`: This itemized response to reviewer requests 1–3.
