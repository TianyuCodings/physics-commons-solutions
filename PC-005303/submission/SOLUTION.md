## Result

In proton collinear factorization using the matched variable-flavour-number scheme (VFNS) with intrinsic heavy-quark boundary inputs $I_c^{(3)}$ (scale-independent in 3FNS) and $I_b^{(4)}$ (scale-independent in 4FNS) as formulated by Ball et al. [`arXiv:1510.00009`, `arXiv:1510.02491`] and implemented at $\mathcal{O}(\alpha_s)$ in EKO [`arXiv:2202.02338`], the intrinsic charm and bottom momentum fractions $I_Q^{\rm int}(\mu) = \int_0^1 dx\,x\,[Q_{\rm int}(x,\mu)+\bar Q_{\rm int}(x,\mu)]$ at any common 5FNS reference scale $\mu \ge m_b$ are governed by an **all-orders $x$-shape-independent $2\times 2$ linear transfer matrix** $T(\mu)$:
$$\begin{pmatrix} I_c^{\rm int}(\mu) \\ I_b^{\rm int}(\mu) \end{pmatrix} = \begin{pmatrix} T_{cc}(\mu) & T_{cb}(\mu) \\ T_{bc}(\mu) & T_{bb}(\mu) \end{pmatrix}\begin{pmatrix} I_c^{(3)} \\ I_b^{(4)} \end{pmatrix}, \qquad R(\mu) \equiv \frac{I_b^{\rm int}(\mu)}{I_c^{\rm int}(\mu)} = \frac{T_{bc}(\mu) + T_{bb}(\mu)\,r_0}{T_{cc}(\mu) + T_{cb}(\mu)\,r_0}, \qquad r_0 \equiv \frac{I_b^{(4)}}{I_c^{(3)}}.$$
Because the $N=2$ Mellin moments decouple from all $N \neq 2$ moments under $\overline{\text{MS}}$ DGLAP evolution and collinear threshold matching to all orders in $\alpha_s$, the perturbative mapping $r_0 \mapsto R(\mu)$ is strictly independent of the $x$-shapes of $c_{\rm int}(x)$ and $b_{\rm int}(x)$ (once a momentum-compensation prescription for the light/gluon background is fixed), whereas experimental DIS sensitivity depends dramatically on those shapes.

Our five quantitative findings are:

1. **Perturbative Enhancement $T_{bb}/T_{cc} \approx 1.31$ and Its Transparent Factorization.**
   For the Lyonnet et al. *Different Scales* threshold relation $r_0 = m_c^2/m_b^2$ [`arXiv:1504.05156`, Sec. 2.3 Eq. (2.16) and Sec. 2.5 Fig. 4], the evolved ratio $R(\mu)$ exceeds $r_0$ at $\mu = m_b$ by $T_{bb}(m_b)/T_{cc}(m_b) = \mathbf{1.3144}$ in the pole scheme ($m_c=1.51\text{ GeV}, m_b=4.92\text{ GeV}$, NNLO evolution + 1-loop heavy-quark matching $K_{QQ}^{(1)}$) and $\mathbf{1.3230}$ in the $\overline{\text{MS}}$ scheme ($\bar m_c(\bar m_c)=1.27\text{ GeV}, \bar m_b(\bar m_b)=4.18\text{ GeV}$, including the RGE-fixed 2-loop mass-scheme shift $\Delta K_{QQ}^{(2),\overline{\text{MS}}-\text{OS}} = (+\frac{1024}{27} - \frac{256}{9}L_{\overline{\text{MS}}})a_s^2$). Physically, this $\approx 1.31$ factor is essentially the product of two known ingredients:
   - **Leading-order charm evolution from $m_c$ to $m_b$:** $(\alpha_s^{(4)}(m_c)/\alpha_s^{(4)}(m_b))^{32/75} = \mathbf{1.2317}$ in the pole scheme (full NNLO 4FNS $1/E_{cc}^{(4)} = 1.2445$; in $\overline{\text{MS}}$, LO $= 1.2564$, NNLO $= 1.2716$), times
   - **Ratio of the known 1-loop heavy-quark matching factors** from [`arXiv:1510.00009`, Appendix Eqs. (20a)–(20b)] and EKO [`arXiv:2202.02338`]: $K_{bb}(m_b)/K_{cc}(m_c) = \frac{1 - \frac{136}{27}a_s^{(5)}(m_b)}{1 - \frac{136}{27}a_s^{(4)}(m_c)} = \frac{0.91427}{0.86049} = \mathbf{1.0625}$ in the pole scheme ($1.0753$ in $\overline{\text{MS}}$, or $1.0460$ with $\Delta K_{QQ}^{(2),\overline{\text{MS}}-\text{OS}}$).

   The product $1.2317 \times 1.0625 = \mathbf{1.3087}$ (NNLO $\times$ 1L $= 1.3224$) accounts for $99.6\%$ of the exact pole result (`1.3144`), with the remaining $-0.6\%$ from singlet gluon return and $A_{qq,b}^{\rm NS,(2)}$. Including the RGE-fixed 2-loop heavy-quark matching logarithms $K_{iQ}^{(2),\rm log}$ (not yet implemented in EKO) cuts matching-scale spread in $T_{bb}/T_{cc}$ at $\mu = M_Z$ from $35.09\%$ (no $K_{QQ}^{(1)}$) to $11.69\%$ ($+K_{QQ}^{(1)}$) to **$2.38\%$** ($+K_{QQ}^{(1)}+K^{(2),\rm log}$), leaving an estimated $\pm 1.2\%$ MHOU from the uncomputed 2-loop constant $c_{QQ}^{(2)}$. We also verify full numerical consistency with NNPDF4.0 Nature 2022 Table S1 [`arXiv:2208.08372`]: EKO already implements $A_{HH}^{(1)}$ and $A_{gH}^{(1)}$, reproducing NNPDF4.0's published 4FNS-to-3FNS PDF-uncertainty Jacobian $\sigma_{\rm pdf}^{(4)}/\sigma_{\rm pdf}^{(3)} = 0.815, 0.821, 0.857$ at $m_c=1.38, 1.51, 1.64\text{ GeV}$ to $1\text{--}2\%$ (our $0.799, 0.831, 0.858$, versus $0.939, 0.967, 0.991$ without $A_{HH}^{(1)}$).

2. **Radiative $c \to g \to b$ Feed-Through Floor and Momentum-Compensation Ambiguity.**
   Under single-proton singlet evolution (Single-Proton Split, where $I_Q^{\rm int}$ is read from the linear heavy-quark columns of $\mathbf{U}(\mu)$), intrinsic charm generates a strictly positive intrinsic-bottom floor $T_{bc}(\mu)/T_{cc}(\mu) = +0.88\%$ at $10\text{ GeV}$, $+3.23\%$ at $M_Z$, and $+5.37\%$ at $1\text{ TeV}$ (pole NNLO+$K_{QQ}^{(1)}$). At $\mu = M_Z$, this lifts $R(M_Z)/r_0$ from $1.292$ to **$1.632$** for $r_0 = m_c^2/m_b^2$. Conversely, comparing two distinct momentum-conserving proton fits ($\Delta I_l + \Delta I_g = -\Delta I_Q$) introduces a compensation-prescription dependence: at $\mu = M_Z$ for $r_0 = m_c^2/m_b^2$, $R/r_0$ spans **$0.916$** (gluon-compensated, $\alpha=0$, where reduced gluons suppress perturbative $g\to b\bar b$ to produce negative $T'_{bc}/T'_{cc} = -4.61\%$), **$1.198$** (proportional, $\alpha=0.58$), and **$1.381$** (light-quark-compensated, $\alpha=1$).

3. **Mass-Convention Ambiguity.**
   Even if $r_0 = m_c^2/m_b^2$ held exactly, the benchmark value varies substantially across standard mass conventions:
   $$(m_c/m_b)^2 = \begin{cases} 0.09231 & \overline{\text{MS}}\text{ self-scale }\bar m_c(\bar m_c)=1.27,\;\bar m_b(\bar m_b)=4.18\text{ GeV}, \\ 0.09419 & \text{NNPDF4.0 pole }m_c=1.51,\;m_b=4.92\text{ GeV}, \\ 0.11065 & \text{Ablinger et al. OS }m_c=1.59,\;m_b=4.78\text{ GeV}, \\ 0.08346 & \text{Lyonnet et al. }m_c=1.3,\;m_b=4.5\text{ GeV}, \\ 0.04926 & \overline{\text{MS}}\text{ common scale }\bar m_c(\mu)/\bar m_b(\mu)\;(\text{RG-invariant for }\mu\ge m_b). \end{cases}$$
   Evaluating both $\overline{\text{MS}}$ masses at a common scale $\mu \ge m_b$ reduces $(m_c/m_b)^2$ by a factor of $1.87\times$ relative to the threshold self-scale convention.

4. **First-Principles Audit of the $\mathcal{O}(1/m_Q^2)$ Decoupling OPE and Multi-Operator Interference.**
   An independent 4D polynomial-jet + 600-cell 1-loop heat-kernel calculation confirms the Euclidean expansion in Franz, Polyakov, and Goeke [`arXiv:hep-ph/0002240`, Eq. (48)] to $2.6\times 10^{-15}$, verifies the exact Bianchi + integration-by-parts reduction to three real, independent spin-2 twist-4 operators $(\mathcal{O}_{G^3}, \mathcal{O}_{qGq}, \mathcal{O}_{4q})$ to $5.5\times 10^{-16}$, and identifies an omitted colour-trace factor $\operatorname{tr}_c(T^a T^b) = \frac{1}{2}\delta^{ab}$ in Eqs. (69) and (72) of `hep-ph/0002240` (shifting $\frac{4}{3}\to\frac{2}{3}$ in Eq. (69) and $\frac{\alpha_s}{30\pi}\to\frac{\alpha_s}{60\pi}$ with a sign flip relative to literal Eq. (71) in Eq. (72)). Writing $\mathcal{M}_k \equiv \frac{1}{2(P\cdot n)^2}\langle N|\mathcal{O}_k|N\rangle$:
   $$I_Q^{\rm dec} = \frac{1}{m_Q^2}\left[-\frac{1}{480\pi^2}\,\mathcal{M}_{G^3} + \frac{\alpha_s(m_Q)}{15\pi}\,\mathcal{M}_{qGq} - \frac{2\alpha_s^2(m_Q)}{15}\,\mathcal{M}_{4q}\right] + \mathcal{O}\!\left(\frac{\Lambda_{\rm QCD}^4}{m_Q^4}\right).$$
   Parameterizing the relative charm-threshold weights of the $\mathcal{O}(\alpha_s)$ and $\mathcal{O}(\alpha_s^2)$ contributions by $\xi_1, \xi_2$, the intrinsic boundary ratio is
   $$\frac{r_0}{m_c^2/m_b^2} = \frac{1 + \xi_1 r_{\alpha_s} + \xi_2 r_{\alpha_s}^2}{1 + \xi_1 + \xi_2}, \qquad r_{\alpha_s} \equiv \frac{\alpha_s^{(5)}(m_b)}{\alpha_s^{(4)}(m_c)} = \begin{cases} 0.5853 & (\overline{\text{MS}}), \\ 0.6144 & (\text{Pole}). \end{cases}$$
   The convex hull $r_0 / (m_c^2/m_b^2) \in [r_{\alpha_s}^2, 1] = [0.3425, 1.0000]$ ($\overline{\text{MS}}$) / $[0.3775, 1.0000]$ (Pole) holds **only under single-operator dominance (or same-sign contributions, $\xi_1, \xi_2 \ge 0$)** and is **not** a general theoretical bound. Because the three operators carry distinct powers of $\alpha_s(m_Q)$, Wilson coefficients of both signs, and uncomputed nonperturbative matrix elements, destructive interference can drive $r_0$ arbitrarily outside this range or reverse its sign: for $\xi_2 = 0$, $\xi_1 = -0.5$ ($x_{\rm raw} \equiv \xi_1/\alpha_s(m_c) = -1.30$) gives **$+1.4147\,m_c^2/m_b^2$** ($\overline{\text{MS}}$) / $+1.3856\,m_c^2/m_b^2$ (Pole), and $\xi_1 = -1.2$ ($x_{\rm raw} = -3.13$) gives **$-1.4885\,m_c^2/m_b^2$** ($\overline{\text{MS}}$) / $-1.3135\,m_c^2/m_b^2$ (Pole), with $r_0 < 0$ across $\xi_1 \in (-1.7087, -1.0000)$ ($\overline{\text{MS}}$) / $(-1.6276, -1.0000)$ (Pole).

5. **Fixed-Baseline Correlated $\chi^2$ Analysis of HERA Combined Beauty DIS (`arXiv:1804.01019`).**
   Embedding all 27 combined H1+ZEUS beauty cross-section measurements (`1804.01019` Table 3), the official 167-source correlated experimental systematic covariance matrix (xFitter / NNPDF4.0 commondata), and all 5 published perturbative QCD baselines + HERAPDF2.0 FF3A theory uncertainty band (`1804.01019` Figs. 9 & 11; reproducing Paper Table 4 $\chi^2$ values), a fixed-baseline correlated $\chi^2$ fit on the 6 high-$Q^2$ points ($Q^2 \ge 200\text{ GeV}^2 \gg 4m_b^2$, $x \in [0.005, 0.050]$, unbiased $t_0$ covariance + correlated theory band, LO ACOT-$\chi$, HERAPDF2.0 NLO FF3A baseline, $\chi^2_0 = 4.13$) gives:
   - **Sea-like** $x^{-0.2}(1-x)^7$ ($\langle x\rangle=0.09$): $\hat I_b^{(5)}(m_b) = +0.01 \pm 0.22\%$, one-sided 95% CL upper limit $\le 0.38\%$ (profile, $I_b \ge 0$) / $\le 0.45\%$ (Bayesian, $I_b \ge 0$), corresponding to $I_b^{(4)}/I_c^{(3)} \le 0.67\text{--}0.79$ at NNPDF4.0 central $I_c^{(3)}=0.62\%$ (rough uncorrelated zero-residual sensitivity estimate: $0.29\%$).
   - **BHPS 5-quark valence** ($\langle x\rangle=0.29$): $\hat I_b^{(5)}(m_b) = -0.85 \pm 8.15\%$, 95% CL upper limit $\le 12.57\%$ (profile) / $\le 15.42\%$ (Bayesian) [$I_b^{(4)}/I_c^{(3)} \le 22.18\text{--}27.19$] (rough sensitivity estimate: $12.48\%$).
   - **Hard valence** $x^3(1-x)^2$ ($\langle x\rangle=0.57$): $\hat I_b^{(5)}(m_b) = -6.39 \pm 42.55\%$, 95% CL upper limit $\le 63.88\%$ (profile) / $\le 79.29\%$ (Bayesian) (rough sensitivity estimate: $64.36\%$).

   For valence-like and harder shapes, the linear fixed-baseline upper limits exceed the regime where holding the background PDFs fixed is self-consistent, demonstrating that existing beauty-tagged DIS ($x \le 0.050$) cannot empirically test the $m_c^2/m_b^2$ expectation ($I_b^{\rm int} \sim 0.06\%$) when $b_{\rm int}(x)$ has an independent valence-like shape. The momentum sum rule $\sum_i I_i(\mu)=1$ alone imposes only $I_b \le 1$; deriving a tighter global-fit constraint requires a dedicated global PDF fit freeing $b^+(x)$, which has not yet been performed.

---

## Claim

partial result

---

## Which open part

**Resolved in this work:**
- Collinear VFNS scheme definition and exact all-orders $x$-shape-independent $N=2$ transfer matrix $T(\mu)$ mapping $(I_c^{(3)}, I_b^{(4)})^T \mapsto (I_c^{\rm int}(\mu), I_b^{\rm int}(\mu))^T$ through NNLO evolution, 1-loop heavy-quark matching $K_{QQ}^{(1)}$, RGE-fixed 2-loop matching logarithms $K_{iQ}^{(2),\rm log}$, and the $\overline{\text{MS}}$–pole shift $\Delta K_{QQ}^{(2),\overline{\text{MS}}-\text{OS}}$; transparent factorization of the $\approx 1.31$ enhancement into LO charm evolution ($\approx 1.23$) times known 1-loop matching ratio ($\approx 1.06$); radiative $T_{bc}$ feed-through floor, momentum-compensation dependence, mass-convention spread, and numerical consistency check against NNPDF4.0 Table S1.
- First-principles 1-loop verification of the $\mathcal{O}(1/m_Q^2)$ heavy-quark decoupling OPE (`hep-ph/0002240` Eq. (48)), correction of the factor-of-2 colour-trace omission in Eqs. (69) and (72), and explicit proof that multi-operator interference among $(\mathcal{O}_{G^3}, \mathcal{O}_{qGq}, \mathcal{O}_{4q})$ prevents any model-independent OPE range on $r_0 / (m_c^2/m_b^2)$ without nonperturbative matrix elements.
- Fixed-baseline correlated $\chi^2$ analysis of the full combined HERA beauty dataset (`arXiv:1804.01019`) quantifying the independent-$x$-shape blind spot across sea-like, BHPS, and hard-valence shapes, contrasted side-by-side against rough zero-residual sensitivity estimates.

**Genuinely open (and not claimed solved):**
1. **Empirical determination of $I_b/I_c$ with independent $x$-shapes to test $m_c^2/m_b^2$:** Existing HERA beauty DIS ($x \le 0.050$) leaves valence-like intrinsic bottom unconstrained by over two orders of magnitude relative to $(m_c^2/m_b^2)I_c \approx 0.06\%$, and no global PDF fit has freed $b^+(x)$ (`1504.05156`, `2402.11344`). Testing $m_c^2/m_b^2$ empirically requires high-$x$ beauty-tagged measurements—such as topological $b$-tagging at the EIC ($x>0.1, Q^2>100\text{ GeV}^2$, `2402.11344`), rapidity-differential forward $Z+b$ at LHCb Run 3+, or ultra-forward $B$-production at FPF (`2403.04619`)—combined with a simultaneous global PDF fit freeing $b^+(x)$ and $c^+(x)$, or continuum $N_f=2+1+1+1$ lattice QCD.
2. **Nonperturbative twist-4 matrix elements and power corrections:** The nucleon matrix elements $\mathcal{M}_{G^3}, \mathcal{M}_{qGq}, \mathcal{M}_{4q}$, their twist-4 anomalous-dimension mixing between $m_c$ and $m_b$, and $\mathcal{O}(\Lambda_{\rm QCD}^2/m_c^2)$ power corrections are uncomputed from first principles, so QCD alone does not yet determine $r_0/(m_c^2/m_b^2)$ when multiple twist-4 operators interfere.
3. **Uncomputed 2-loop heavy-quark-initiated matching constants $c_{iQ}^{(2)}$:** While all 2-loop logarithms and the $\overline{\text{MS}}$–pole mass-scheme shift are fixed by the RGE, the finite non-logarithmic $\mathcal{O}(\alpha_s^2)$ matching constants in $K_{iQ}^{(2)}$ remain uncomputed in the literature (contributing an estimated $\pm 1.2\%$ MHOU to $T_{bb}/T_{cc}$ at $M_Z$).

---

## Derivation

### 1. Collinear VFNS Specification and Exact $N=2$ Transfer Matrix $T(\mu)$

#### 1.1 Scheme definition and prior-work attribution
We use the matched general-mass VFNS with intrinsic heavy flavours formulated by Ball, Bertone, Bonvini, Forte, Groth Merrild, Rojo, and Rottoli [`arXiv:1510.00009`, Eq. (7) and Appendix Eqs. (20a)–(20b)] and extended to bottom and top by Ball, Bonvini, and Rottoli [`arXiv:1510.02491`, Sec. 4.1, Eqs. (4.4)–(4.5)], which is implemented at $\mathcal{O}(\alpha_s)$ in EKO [`arXiv:2202.02338`] and used in NNPDF4.0 [`arXiv:2208.08372`]:

- **3FNS ($\mu < \mu_c$):** Active partons are $\{u,d,s,g\}$ with light-quark singlet $\Sigma_l = \sum_{q=u,d,s}(q+\bar q)$ and gluon $g$. Both charm and bottom are decoupled with scale-independent intrinsic PDFs $c^{+(3)}(x)$ and $b^{+(3)}(x) = b^{+(4)}(x)$, so $I_c^{(3)} = \int_0^1 dx\,x\,c^{+(3)}(x)$ and $I_b^{(4)} = \int_0^1 dx\,x\,b^{+(4)}(x)$ are exact RG invariants below their respective matching scales.
- **Charm threshold ($\mu_c \sim m_c$, $3\to 4$):** The 4FNS PDFs follow from the square matching matrix (`1510.00009`, Eq. (7)),
  $$f_i^{(4)}(\mu_c) = \sum_{j \in \{\Sigma_l, c^+, b^+, g\}} K_{ij}^{(3\to 4)}\!\left(a_s^{(4)}(\mu_c), L_c\right) \otimes f_j^{(3)}(\mu_c), \qquad L_Q \equiv \ln\!\frac{m_Q^2}{\mu_Q^2}, \qquad a_s \equiv \frac{\alpha_s}{4\pi},$$
  with bottom decoupled ($K_{bb}^{(3\to 4)} = \delta(1-z)$, $K_{bi}^{(3\to 4)} = K_{ib}^{(3\to 4)} = 0$ for $i\neq b$).
- **4FNS evolution ($\mu_c \to \mu_b$):** Standard 4-flavour NNLO $\overline{\text{MS}}$ DGLAP evolution (exact 3-loop splitting functions from Moch, Vermaseren, and Vogt [`hep-ph/0403192`, `hep-ph/0404111`]) evolves $(\Sigma_l, c^+, g)$ while $b^+$ remains decoupled and scale-independent.
- **Bottom threshold ($\mu_b \sim m_b$, $4\to 5$) and 5FNS evolution ($\mu_b \to \mu$):** The $4\to 5$ square matching matrix $K^{(4\to 5)}(a_s^{(5)}(\mu_b), L_b)$ (`1510.02491`, Eqs. (4.4)–(4.5)) activates bottom, followed by 5-flavour NNLO DGLAP evolution to a common reference scale $\mu \ge m_b$.

The canonical **Different Scales** threshold ansatz—already introduced in $x$-space by Lyonnet et al. [`arXiv:1504.05156`, Sec. 2.3 Eq. (2.16) and Sec. 2.5 Fig. 4] as $b_1(x, m_b) = (m_c^2/m_b^2)\,c_1(x, m_c)$—corresponds to $I_c^{(3)}$ entering at $\mu_c = m_c$ and $I_b^{(4)}$ entering at $\mu_b = m_b$ with bare boundary ratio $r_0 \equiv I_b^{(4)}/I_c^{(3)}$.

#### 1.2 All-orders $x$-shape independence theorem at $N=2$
Define the 4-component $N=2$ Mellin-moment momentum-fraction vector
$$\mathbf{V}^{(n_f)}(\mu) = \begin{pmatrix} I_l(\mu) \\ I_c(\mu) \\ I_b(\mu) \\ I_g(\mu) \end{pmatrix}, \qquad I_i(\mu) \equiv \int_0^1 dx\,x\,f_i(x,\mu).$$
Because $\overline{\text{MS}}$ DGLAP evolution $\mu^2 \frac{d}{d\mu^2}\mathbf{f}(N,\mu) = -\boldsymbol{\gamma}^{(n_f)}(N, a_s)\,\mathbf{f}(N,\mu)$ and collinear matching $\mathbf{f}^{(n_f+1)}(N,\mu_Q) = \mathbf{K}^{(n_f\to n_f+1)}(N, a_s, L_Q)\,\mathbf{f}^{(n_f)}(N,\mu_Q)$ are strictly diagonal in Mellin index $N$ to all orders in $\alpha_s$, the $N=2$ momentum-fraction vector evolves via a closed $4\times 4$ linear map:
$$\mathbf{V}^{(5)}(\mu) = \mathbf{U}(\mu; \mu_c, \mu_b)\,\mathbf{V}^{(3)}(\mu_c), \qquad \mathbf{U} \equiv \mathbf{E}^{(5)}(\mu,\mu_b)\,\mathbf{M}^{(4\to 5)}(\mu_b)\,\mathbf{E}^{(4)}(\mu_b,\mu_c)\,\mathbf{M}^{(3\to 4)}(\mu_c).$$
Momentum conservation holds identically at every order: $\mathbf{1}^T \boldsymbol{\gamma}^{(n_f)}(2, a_s) = \mathbf{0}^T$ and $\mathbf{1}^T \mathbf{M}^{(n_f\to n_f+1)} = \mathbf{1}^T$ ($\mathbf{1}^T=(1,1,1,1)$). Decomposing a single proton into its perturbative light-parton vector plus intrinsic heavy-quark inputs, $\mathbf{V}^{(3)} = \mathbf{V}^{(3)}_{\rm pert} + I_c^{(3)}\mathbf{e}_c + I_b^{(4)}\mathbf{e}_b$ (Single-Proton Split), yields the exact $(c,b)$ transfer block $T_{ij}(\mu) \equiv U_{ij}(\mu)$ ($i,j\in\{c,b\}$):
$$I_c^{\rm int}(\mu) = T_{cc}(\mu)\,I_c^{(3)} + T_{cb}(\mu)\,I_b^{(4)}, \qquad I_b^{\rm int}(\mu) = T_{bc}(\mu)\,I_c^{(3)} + T_{bb}(\mu)\,I_b^{(4)},$$
with **zero dependence on the $x$-shapes** of $c_{\rm int}(x)$ and $b_{\rm int}(x)$ to all perturbative orders. In `verify.py` Module 2, direct $x$-space Mellin inversion from $m_b$ to $M_Z$ for three disparate shapes (Sea-like, BHPS, and Hard valence) gives momentum integrals $0.776474, 0.776476, 0.776504$, matching the exact $N=2$ eigenvalue $0.776526$ to $< 6\times 10^{-5}$.

#### 1.3 Heavy-quark matching kernels, EKO audit, and RGE-fixed 2-loop terms
The 1-, 2-, and 3-loop light-parton massive OMEs ($A_{Qq}^{(2,3)}$, $A_{Qg}^{(1,2,3)}$, $A_{qq,Q}^{\rm NS,(2,3)}$, $A_{gq,Q}^{(2,3)}$, $A_{gg,Q}^{(1,2,3)}$) at $N=2$ are taken verbatim from Bierenbaum, Blümlein, and Klein [`arXiv:0904.3563`] in both on-shell (OS) and $\overline{\text{MS}}$ mass schemes (verified to $<10^{-13}$ for momentum conservation and 3-loop Callan–Symanzik RGE invariance in `verify.py` Module 1).

For the heavy-quark-initiated column, taking the $N=2$ Mellin moment of Appendix Eqs. (20a)–(20b) of Ball et al. [`arXiv:1510.00009`] gives:
$$K_{QQ}^{(1)}(2, L_Q) = C_F\!\left(\frac{8}{3}L_Q - \frac{34}{9}\right) = \frac{32}{9}\ln\!\frac{m_Q^2}{\mu_Q^2} - \frac{136}{27}, \qquad K_{gQ}^{(1)}(2, L_Q) = -K_{QQ}^{(1)}(2, L_Q), \qquad K_{qQ}^{(1)} = 0.$$
Direct inspection of EKO [`arXiv:2202.02338`, `src/ekore/operator_matrix_elements/unpolarized/space_like/as1.py`] confirms that EKO **already implements** $A_{HH}^{(1)}(N, L_{\rm EKO})$ and $A_{gH}^{(1)}(N, L_{\rm EKO})$ (with $L_{\rm EKO} = \ln(\mu_Q^2/m_Q^2) = -L_Q$), whose $N=2$ expressions equal $K_{QQ}^{(1)}(2, L_Q)$ and $K_{gQ}^{(1)}(2, L_Q)$ identically (verified to $<10^{-14}$ in `verify.py`).

EKO explicitly sets the $\mathcal{O}(a_s^2)$ heavy-quark column $(A_{qH}^{(2)}, A_{HH}^{(2)}, A_{gH}^{(2)})$ to zero (`as2.py` and `doc/source/theory/Matching.rst`). Even while the non-logarithmic constants $c_{iQ}^{(2)}$ remain uncomputed, enforcing the 2-loop RGE $-\partial_L \mathbf{K}^{(2)} + \Delta_L^{(1)}\partial_L \mathbf{K}^{(1)} - \beta_0^{(n_f+1)}\mathbf{K}^{(1)} = \mathbf{P}^{(0)}\mathbf{K}^{(1)} + \mathbf{P}^{(1)}\mathbf{K}^{(0)}$ (with $\Delta_L^{(1)} = 0$ in OS and $-6 C_F = -8$ in $\overline{\text{MS}}$) uniquely determines every 2-loop logarithmic term:
$$\begin{aligned}
n_f+1=4:\quad K_{lQ}^{(2),\rm log} &= -16 L + \frac{32}{9}L^2, & K_{QQ}^{(2),\rm log} &= \frac{4408}{81}L - \frac{592}{81}L^2, & K_{gQ}^{(2),\rm log} &= -\frac{3112}{81}L + \frac{304}{81}L^2, \\
n_f+1=5:\quad K_{lQ}^{(2),\rm log} &= -\frac{64}{3} L + \frac{128}{27}L^2, & K_{QQ}^{(2),\rm log} &= \frac{3880}{81}L - \frac{496}{81}L^2, & K_{gQ}^{(2),\rm log} &= -\frac{2152}{81}L + \frac{112}{81}L^2,
\end{aligned}$$
plus the exact $\overline{\text{MS}}$-to-OS mass-scheme shift obtained by substituting $m_Q^{\rm OS} = \bar m_Q(\mu_Q)[1 + C_F(4 - 3 L_{\overline{\text{MS}}})a_s + \mathcal{O}(a_s^2)]$, i.e. $L_{\rm OS} = L_{\overline{\text{MS}}} + (\frac{32}{3} - 8 L_{\overline{\text{MS}}})a_s + \mathcal{O}(a_s^2)$, into $a_s K_{QQ}^{(1)}(2, L_{\rm OS})$:
$$\Delta K_{QQ}^{(2),\overline{\text{MS}}-\text{OS}}(2, L_{\overline{\text{MS}}}) = -\Delta K_{gQ}^{(2),\overline{\text{MS}}-\text{OS}}(2, L_{\overline{\text{MS}}}) = \left(+\frac{1024}{27} - \frac{256}{9}L_{\overline{\text{MS}}}\right)a_s^2.$$
Both the 2-loop logarithmic RGE and the $\overline{\text{MS}}$ shift satisfy exact momentum conservation and RGE invariance to $<10^{-13}$ in `verify.py` Module 1.

#### 1.4 Transparent factorization of the $\approx 1.31$ enhancement and transfer-matrix results
Using $\alpha_s^{(5)}(M_Z) = 0.118$ with 3-loop running and exact decoupling across thresholds (`verify.py` Module 2), we obtain $\alpha_s^{(4)}(m_c)=0.34812$, $\alpha_s^{(5)}(m_b)=0.21389$ in the NNPDF4.0 pole scheme ($m_c=1.51, m_b=4.92\text{ GeV}$), and $\alpha_s^{(4)}(\bar m_c)=0.38332$, $\alpha_s^{(5)}(\bar m_b)=0.22434$ in the $\overline{\text{MS}}$ scheme ($\bar m_c(\bar m_c)=1.27, \bar m_b(\bar m_b)=4.18\text{ GeV}$).

At $\mu = m_b$, $T_{bb}(m_b)/T_{cc}(m_b)$ factorizes transparently into two known pieces plus a sub-percent singlet/matching residual:

| Mass scheme | LO-NS charm evol. $m_c\to m_b$ $(\alpha_s(m_c)/\alpha_s(m_b))^{32/75}$ | Full NNLO 4FNS $1/E_{cc}^{(4)}$ | Known 1-loop matching ratio $K_{bb}(m_b)/K_{cc}(m_c)$ | Product (LO $\times$ 1L) | Product (NNLO $\times$ $K$) | Exact $T_{bb}(m_b)/T_{cc}(m_b)$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Pole ($1.51, 4.92\text{ GeV}$) | **1.2317** | 1.2445 | **1.0625** ($0.91427/0.86049$) | **1.3087** | 1.3224 | **1.3144** |
| $\overline{\text{MS}}$ ($1.27, 4.18\text{ GeV}$) | **1.2564** | 1.2716 | **1.0753** ($1.0460$ w/ $\Delta K^{\overline{\text{MS}}-\text{OS}}$) | **1.3510** | 1.3301 | **1.3230** |

Thus the $\approx 1.31$ enhancement is not a mysterious new effect: it is quantitatively leading-order charm evolution from $m_c$ to $m_b$ ($\approx 1.23$) multiplied by the ratio of the known 1-loop heavy-quark matching factors ($\approx 1.06$), with NNLO evolution, singlet gluon return, and $A_{qq,b}^{\rm NS,(2)}$ shifting the product by less than $1\%$.

Full transfer-matrix entries across scales $\mu \in \{m_b, 10\text{ GeV}, M_Z, 1\text{ TeV}\}$ (Pole $1.51, 4.92\text{ GeV}$ and $\overline{\text{MS}}$ $1.27, 4.18\text{ GeV}$):

| Perturbative setup | $\mu$ (GeV) | $T_{cc}$ | $T_{bb}$ | $T_{bb}/T_{cc}$ | $T_{bc}$ | $T_{cb}$ | $T_{bc}/T_{cc}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| LO (no $K_{QQ}^{(1)}$) | 4.92 | 0.85102 | 1.00000 | 1.17507 | $+0.000000$ | $+0.000000$ | $+0.00000$ |
| LO (no $K_{QQ}^{(1)}$) | 91.19 | 0.67021 | 0.78123 | 1.16565 | $+0.009376$ | $+0.004705$ | $+0.01399$ |
| NLO (+$K_{QQ}^{(1)}$) | 4.92 | 0.70333 | 0.91452 | 1.30027 | $+0.000000$ | $+0.000000$ | $+0.00000$ |
| NLO (+$K_{QQ}^{(1)}$) | 91.19 | 0.54400 | 0.69589 | 1.27921 | $+0.016685$ | $+0.010240$ | $+0.03067$ |
| NNLO (no $K_{QQ}^{(1)}$) | 4.92 | 0.80277 | 1.00000 | 1.24569 | $-0.000125$ | $+0.000000$ | $-0.00016$ |
| NNLO (no $K_{QQ}^{(1)}$) | 91.19 | 0.61436 | 0.75574 | 1.23012 | $+0.013793$ | $+0.007737$ | $+0.02245$ |
| **NNLO (+$K_{QQ}^{(1)}$, Pole)** | **4.92** | **0.69560** | **0.91427** | **1.31435** | **$+0.000224$** | **$+0.000000$** | **$+0.00032$** |
| **NNLO (+$K_{QQ}^{(1)}$, Pole)** | **10.00** | **0.64104** | **0.83819** | **1.30755** | **$+0.005647$** | **$+0.002793$** | **$+0.00881$** |
| **NNLO (+$K_{QQ}^{(1)}$, Pole)** | **91.19** | **0.53748** | **0.69457** | **1.29227** | **$+0.017339$** | **$+0.010702$** | **$+0.03226$** |
| **NNLO (+$K_{QQ}^{(1)}$, Pole)** | **1000.0** | **0.47447** | **0.60771** | **1.28084** | **$+0.025468$** | **$+0.017383$** | **$+0.05368$** |
| N$^3$LO$_m$ (+$K_{QQ}^{(1)}$, Pole) | 91.19 | 0.53737 | 0.69457 | 1.29253 | $+0.017703$ | $+0.010702$ | $+0.03294$ |
| **NNLO (+$K_{QQ}^{(1)}+\Delta K^{\overline{\text{MS}}-\text{OS}}$, $\overline{\text{MS}}$)** | **4.18** | **0.69705** | **0.92216** | **1.32295** | **$-0.000378$** | **$+0.000000$** | **$-0.00054$** |
| **NNLO (+$K_{QQ}^{(1)}+\Delta K^{\overline{\text{MS}}-\text{OS}}$, $\overline{\text{MS}}$)** | **91.19** | **0.52766** | **0.68517** | **1.29851** | **$+0.018205$** | **$+0.011553$** | **$+0.03450$** |

**Matching-scale stability and 2-loop MHOU:** Varying $\mu_c \in [0.75, 2.0]\,m_c$ and $\mu_b \in [0.5, 2.0]\,m_b$ at $\mu = M_Z$ (Pole $1.51, 4.92\text{ GeV}$):
- Without $K_{QQ}^{(1)}$: $T_{bb}/T_{cc} \in [1.0190, 1.4422]$ (spread $35.09\%$; $T_{cc}$ spread $20.99\%$, $T_{bb}$ spread $18.38\%$).
- With $K_{QQ}^{(1)}$ (EKO): $T_{bb}/T_{cc} \in [1.2151, 1.3647]$ (spread $11.69\%$; $T_{cc}$ spread $9.49\%$, $T_{bb}$ spread $4.17\%$).
- With $K_{QQ}^{(1)} + K_{iQ}^{(2),\rm log}$: $T_{bb}/T_{cc} \in [1.2687, 1.2993]$ (spread **$2.38\%$**; $T_{cc}$ spread $2.07\%$, $T_{bb}$ spread $0.32\%$).
- Varying the uncomputed 2-loop constant $|c_{QQ}^{(2)}| \le (c_{QQ}^{(1)})^2 = (136/27)^2 = 25.37$ shifts $T_{bb}/T_{cc}$ at $M_Z$ within $[1.2766, 1.3086]$ ($\pm 1.2\%$).

#### 1.5 Radiative feed-through floor and momentum-sum-rule compensation
If one instead defines $I_Q^{\rm int}(\mu)$ by comparing two distinct momentum-conserving proton fits ($\Delta I_l^{(3)} = -\alpha\,\Delta I_Q$, $\Delta I_g^{(3)} = -(1-\alpha)\,\Delta I_Q$ with $\alpha\in[0,1]$), the effective transfer matrix becomes $T'_{ij} = U_{ij} - \alpha U_{il} - (1-\alpha) U_{ig}$. For Pole NNLO+$K_{QQ}^{(1)}$ with $r_0 = m_c^2/m_b^2 = 0.09419$:

| Prescription | $\mu=m_b$: $T'_{bb}/T'_{cc}$ ($R/r_0$) | $\mu=10\text{ GeV}$: $T'_{bc}/T'_{cc}$ ($R/r_0$) | $\mu=M_Z$: $T'_{bb}/T'_{cc}$, $T'_{bc}/T'_{cc}$ ($R/r_0$) | $\mu=1\text{ TeV}$: $T'_{bc}/T'_{cc}$ ($R/r_0$) |
| :--- | :---: | :---: | :---: | :---: |
| Single-Proton Split | 1.3144 (**1.318**) | $+0.0088$ (**1.400**) | 1.2923, $+0.0323$ (**1.632**) | $+0.0537$ (**1.844**) |
| Light-quark comp. ($\alpha=1$) | 1.3240 (**1.330**) | $+0.0025$ (**1.347**) | 1.3096, $+0.0066$ (**1.381**) | $+0.0092$ (**1.403**) |
| Proportional ($\alpha=0.58$) | 1.3518 (**1.345**) | $-0.0054$ (**1.296**) | 1.3435, $-0.0143$ (**1.198**) | $-0.0199$ (**1.135**) |
| Gluon comp. ($\alpha=0$) | 1.3923 (**1.366**) | $-0.0172$ (**1.220**) | 1.3952, $-0.0461$ (**0.916**) | $-0.0653$ (**0.713**) |

Thus at $\mu = M_Z$, the compensation prescription shifts $R/r_0$ across $[0.916, 1.632]$—a larger shift than all perturbative higher-order matching uncertainties combined.

#### 1.6 Consistency check with NNPDF4.0 Nature 2022 Table S1
Because NNPDF4.0 [`arXiv:2208.08372`] uses EKO (`2202.02338`) to transform fitted 4FNS charm at $Q = 1.65\text{ GeV}$ into 3FNS at $m_c$, and EKO already implements $A_{HH}^{(1)}$ and $A_{gH}^{(1)}$, our $N=2$ transfer matrix provides an immediate consistency check against Table S1 of `2208.08372`. Since the perturbative charm PDF uncertainty is negligible ($\pm 0.003\text{--}0.006\%$), the ratio $\sigma_{\rm pdf}^{(4)}/\sigma_{\rm pdf}^{(3)}$ isolates the 3FNS$\to$4FNS Jacobian $|dI_c^{(4)}(1.65)/dI_c^{(3)}|$ directly:

| $m_c$ (GeV) | NNPDF4.0 Table S1: $(I_c^{(4),\rm def}-I_c^{(4),\rm pert})/I_c^{(3)}$ | NNPDF4.0 Table S1: $\sigma_{\rm pdf}^{(4)}/\sigma_{\rm pdf}^{(3)}$ | Our $dI_c^{(4)}/dI_c^{(3)}$ **with** $A_{HH}^{(1)}$ | Our $dI_c^{(4)}/dI_c^{(3)}$ **without** $A_{HH}^{(1)}$ |
| :---: | :---: | :---: | :---: | :---: |
| 1.38 | $0.860$ ($(0.94-0.536)/0.47$) | **$0.815$** ($0.22/0.27$) | **$0.7994$** | $0.9385$ |
| 1.51 | $0.845$ ($(0.87-0.346)/0.62$) | **$0.821$** ($0.23/0.28$) | **$0.8306$** | $0.9665$ |
| 1.64 | $0.868$ ($(0.84-0.172)/0.77$) | **$0.857$** ($0.24/0.28$) | **$0.8581$** | $0.9913$ |

Our solver with $A_{HH}^{(1)}$ agrees with NNPDF4.0's published Jacobian to $1\text{--}2\%$ across all three charm masses (while omitting $A_{HH}^{(1)}$ overshoots by $14\text{--}17\%$), confirming directly that NNPDF4.0 already incorporated $A_{HH}^{(1)}$ via EKO and requires no 1-loop heavy-quark matching correction.

---

### 2. Mass-Convention Spread, First-Principles OPE Audit, and Multi-Operator Interference

#### 2.1 Heavy-quark mass conventions
Using 3-loop $\overline{\text{MS}}$ mass running from $\bar m_c(\bar m_c) = 1.27\text{ GeV}$ and $\bar m_b(\bar m_b) = 4.18\text{ GeV}$ (`1804.01019`, Sec. 5.1) gives $\bar m_c(\bar m_b) = 0.9277\text{ GeV}$, $\bar m_c(M_Z) = 0.6360\text{ GeV}$, and $\bar m_b(M_Z) = 2.8654\text{ GeV}$. Consequently:
- Threshold self-scale $\overline{\text{MS}}$: $(\bar m_c(\bar m_c)/\bar m_b(\bar m_b))^2 = \mathbf{0.09231}$.
- Common-scale $\overline{\text{MS}}$ (RG-invariant for $\mu \ge m_b$): $(\bar m_c(\mu)/\bar m_b(\mu))^2 = \mathbf{0.04926}$ ($1.87\times$ smaller!).
- Pole/OS masses: $0.09419$ (NNPDF4.0 $1.51/4.92$), $0.11065$ (Ablinger et al. `2510.02175` $1.59/4.78$), $0.08346$ (Lyonnet et al. `1504.05156` $1.3/4.5$).

Because the heavy-quark decoupling OPE expands each flavour's propagator at its own mass scale $\mu = m_Q$, the physically matched convention is the threshold self-scale mass ($\bar m_Q(\bar m_Q)$ or $m_Q^{\rm OS}$), whereas evaluating both masses at a common scale $\mu \ge m_b$ introduces large $\ln(m_b/m_c)$ mass-anomalous-dimension logarithms that suppress $(m_c/m_b)^2$ by nearly a factor of two.

#### 2.2 First-principles 1-loop OPE audit of `arXiv:hep-ph/0002240`
In Franz, Polyakov, and Goeke [`arXiv:hep-ph/0002240`], the heavy-quark energy-momentum tensor (Eq. (47)) is integrated out at 1-loop in a background gluon field (Eq. (48), pp. 10–11), projected onto the light-cone $N=2$ momentum fraction $M_2^{(Q)}(\mu^2) = \frac{i}{2(P\cdot n)^2}\langle N(P)|\bar Q\not{n}(n\cdot\nabla)Q(0)|N(P)\rangle$ (Eq. (67), p. 15; with $n^2=0$). Using a 4D polynomial-jet algebra (degree 5, arbitrary non-Abelian $SU(3)$ gauge field $A_\mu(x)$) integrated over $S^3$ with an exact 600-cell spherical 11-design (`verify.py` Module 3), we verify independently:

1. **Exact confirmation of Eq. (48) of `hep-ph/0002240`:** The $d=4$ UV logarithm reproduces the exact single-flavour QCD gluon-to-quark anomalous dimension $+\frac{2}{3}a_s\ln(\mu^2/m_Q^2)M_2^{(G)}$ to $7.0\times 10^{-16}$, and the full 8-term $d=6$ $\mathcal{O}(1/m_Q^2)$ expansion agrees with $(-i)\times\text{Eq. (48)}$ to $2.6\times 10^{-15}$.
2. **Exact reduction to 3 independent twist-4 operators (retaining equations of motion):** On a periodic $N=8$ 4D $SU(3)$ torus (`verify.py` Module 3c), Bianchi identities and integration by parts drop total derivatives in forward matrix elements and reduce the 8-term expression of Eq. (48) to exactly **three** real, independent spin-2 twist-4 operators (relative error $5.5\times 10^{-16}$):
   $$\begin{aligned}
   \mathcal{O}_{G^3} &= f^{abc}\,\mathcal{F}^a_{\alpha\nu}\mathcal{F}^b_{\beta\mu}\mathcal{F}^{c,\alpha\beta}\,n^\mu n^\nu = -4i\,\operatorname{tr}_c\!\left(\mathcal{F}_{\alpha\nu}\mathcal{F}_{\beta\mu}\mathcal{F}^{\alpha\beta}\right)n^\mu n^\nu, \\
   \mathcal{O}_{qGq} &= \left(D_\mu\left(\bar\psi\gamma_\alpha T^a\psi\right)\right)\mathcal{F}^{a,\alpha}{}_\nu\,n^\mu n^\nu = -\left(\bar\psi\gamma_\alpha T^a\psi\right)\left(D_\mu \mathcal{F}^{a,\alpha}{}_\nu\right)n^\mu n^\nu \quad\text{(forward IBP)}, \\
   \mathcal{O}_{4q} &= \left(\bar\psi\not{n}T^a\psi\right)\left(\bar\psi\not{n}T^a\psi\right),
   \end{aligned}$$
   where $\mathcal{F}_{\alpha\beta} \equiv g_s G_{\alpha\beta}^a T^a$ absorbs $g_s$ into the field strength and the QCD equation of motion $J_\beta \equiv [D^\alpha, \mathcal{F}_{\alpha\beta}] = -j_\beta^a T^a$ with $j_\beta^a = g_s^2\bar\psi\gamma_\beta T^a\psi = 4\pi\alpha_s\bar\psi\gamma_\beta T^a\psi$ links the EOM currents directly to light quarks. In Eq. (68) of `hep-ph/0002240`, the authors dropped $[\nabla^\alpha, G_{\alpha\beta}]$ EOM terms (retaining only $\mathcal{O}_{G^3}$ in Eq. (70)), whereas in a real nucleon containing valence quarks the EOM generates $\mathcal{O}_{qGq}$ and $\mathcal{O}_{4q}$.
3. **Correction of a factor-of-2 colour-trace omission in Eqs. (69) and (72) of `hep-ph/0002240`:** Because $\operatorname{tr}_c(T^a T^b) = \frac{1}{2}\delta^{ab}$, the forward gluon energy-momentum projection obeys $\operatorname{tr}_c(G^\alpha{}_\nu G_{\alpha\mu})n^\mu n^\nu = \frac{1}{2}G^{a\alpha}{}_\nu G^a_{\alpha\mu}n^\mu n^\nu = -\frac{1}{2}T^G_{\mu\nu}n^\mu n^\nu = -(P\cdot n)^2 M_2^{(G)}$ (rather than $-2(P\cdot n)^2 M_2^{(G)}$). Substituting into Eqs. (68)–(69) of `hep-ph/0002240` corrects the $d=4$ coefficient from $\frac{4}{3}$ to the exact QCD value $\frac{2}{3}$, and corrects Eq. (72) from $\frac{\alpha_s}{30\pi}\frac{\Lambda^2}{m_c^2}M_2^{(G)}$ to $-\frac{\alpha_s}{60\pi}\frac{\Lambda^2}{m_c^2}M_2^{(G)}$ (relative to literal Eq. (71)).

With the unambiguous normalization $\mathcal{M}_k \equiv \frac{1}{2(P\cdot n)^2}\langle N(P)|\mathcal{O}_k|N(P)\rangle$, the complete 1-loop $\mathcal{O}(1/m_Q^2)$ decoupling moment is:
$$I_Q^{\rm dec} = \frac{1}{m_Q^2}\left[-\frac{1}{480\pi^2}\,\mathcal{M}_{G^3} + \frac{\alpha_s(m_Q)}{15\pi}\,\mathcal{M}_{qGq} - \frac{2\alpha_s^2(m_Q)}{15}\,\mathcal{M}_{4q}\right] + \mathcal{O}\!\left(\frac{\Lambda_{\rm QCD}^4}{m_Q^4}\right).$$
(Note: $\mathcal{O}_{G^3}$ is written in terms of $\mathcal{F} = g_s G$; if $g_s$ is factored out explicitly as in Eq. (70) of `hep-ph/0002240`, the three terms scale as $g_s^3, g_s^3, g_s^4$, whereas in RG-invariant field-strength normalization $\mathcal{F} = g_s G$ they carry $\alpha_s^0, \alpha_s^1, \alpha_s^2$ explicitly, differing by one power of $\alpha_s$ per light-quark pair via the EOM.)

#### 2.3 Multi-operator interference and why $[0.34, 1.0]\,m_c^2/m_b^2$ is NOT a general bound
Evaluating $I_Q^{\rm dec}$ at $m_c$ and $m_b$ (neglecting twist-4 anomalous-dimension running of $\mathcal{M}_k$ between $m_c$ and $m_b$ and $\mathcal{O}(\Lambda_{\rm QCD}^4/m_c^4)$ power corrections) and defining the charm-threshold relative weights
$$\xi_1 \equiv \frac{+\frac{\alpha_s(m_c)}{15\pi}\mathcal{M}_{qGq}}{-\frac{1}{480\pi^2}\mathcal{M}_{G^3}} = -32\pi\,\alpha_s(m_c)\frac{\mathcal{M}_{qGq}}{\mathcal{M}_{G^3}}, \qquad \xi_2 \equiv \frac{-\frac{2\alpha_s^2(m_c)}{15}\mathcal{M}_{4q}}{-\frac{1}{480\pi^2}\mathcal{M}_{G^3}} = +64\pi^2\,\alpha_s^2(m_c)\frac{\mathcal{M}_{4q}}{\mathcal{M}_{G^3}},$$
gives the exact 1-loop OPE scaling ratio:
$$\frac{r_0}{m_c^2/m_b^2} = \frac{1 + \xi_1 r_{\alpha_s} + \xi_2 r_{\alpha_s}^2}{1 + \xi_1 + \xi_2}, \qquad r_{\alpha_s} \equiv \frac{\alpha_s^{(5)}(m_b)}{\alpha_s^{(4)}(m_c)} = \begin{cases} 0.58525 & (\overline{\text{MS}}:\; r_{\alpha_s}^2 = 0.34252), \\ 0.61441 & (\text{Pole}:\; r_{\alpha_s}^2 = 0.37750). \end{cases}$$

**Key structural caveat:** The interval $r_0/(m_c^2/m_b^2) \in [r_{\alpha_s}^2, 1] = [0.3425, 1.0000]$ ($\overline{\text{MS}}$) / $[0.3775, 1.0000]$ (Pole) is the convex hull of $\{1, r_{\alpha_s}, r_{\alpha_s}^2\}$ and holds **strictly and solely when all contributing operators have the same sign (or a single operator dominates)**, i.e., $\xi_1, \xi_2 \ge 0$. Because the three Wilson coefficients have both signs ($-, +, -$) and the nucleon matrix elements $\mathcal{M}_{G^3}, \mathcal{M}_{qGq}, \mathcal{M}_{4q}$ are unknown nonperturbative quantities, destructive interference ($\xi_1 < 0$ or $\xi_2 < 0$) breaks this interval completely:

| Interference / dominance case ($\xi_2 = 0$) | $\overline{\text{MS}}$ ($1.27, 4.18\text{ GeV}$): $r_0/(m_c^2/m_b^2)$ [$r_0$] | Pole ($1.51, 4.92\text{ GeV}$): $r_0/(m_c^2/m_b^2)$ [$r_0$] | Remark |
| :--- | :---: | :---: | :--- |
| Single-op $\mathcal{O}_{G^3}$ ($\xi_1=0$) | $+1.0000$ [$+0.09231$] | $+1.0000$ [$+0.09419$] | Upper edge of same-sign hull |
| Single-op $\mathcal{O}_{qGq}$ ($\xi_1\to\infty$) | $+0.5853$ [$+0.05402$] | $+0.6144$ [$+0.05787$] | Interior of same-sign hull |
| Single-op $\mathcal{O}_{4q}$ ($\xi_2\to\infty$) | $+0.3425$ [$+0.03162$] | $+0.3775$ [$+0.03556$] | Lower edge of same-sign hull |
| **Interference $\xi_1 = -0.5$** ($x_{\rm raw}=-1.30/-1.44$) | **$+1.4147$** [$+0.13060$] | **$+1.3856$** [$+0.13051$] | **Exceeds $1.0\,m_c^2/m_b^2$** |
| **Interference $\xi_1 = -1.2$** ($x_{\rm raw}=-3.13/-3.45$) | **$-1.4885$** [$-0.13740$] | **$-1.3135$** [$-0.12373$] | **Sign flip ($r_0 < 0$)** |
| Sign-flip window ($\xi_2 = 0$) | $\xi_1 \in (-1.7087, -1.0000)$ | $\xi_1 \in (-1.6276, -1.0000)$ | $I_c^{\rm dec}$ and $I_b^{\rm dec}$ have opposite signs |

Thus the three single-operator-dominance values below are strictly **conditional benchmarks** (assuming no destructive interference, no twist-4 RG mixing, and negligible $\mathcal{O}(\Lambda_{\rm QCD}^2/m_c^2)$ power corrections), NOT an unconditional theoretical interval:
- **Pole ($1.51, 4.92\text{ GeV}$, Single-Proton Split):**
  - $\mathcal{O}_{G^3}$ dominant ($r_0 = 0.0942$): $R(\mu) = 0.1241$ ($1.32\times$) at $m_b$, $0.1319$ ($1.40\times$) at $10\text{ GeV}$, $0.1537$ ($1.63\times$) at $M_Z$, $0.1737$ ($1.84\times$) at $1\text{ TeV}$.
  - $\mathcal{O}_{qGq}$ dominant ($r_0 = 0.0579$): $R(\mu) = 0.0764$ ($0.81\times$) at $m_b$, $0.0845$ ($0.90\times$) at $10\text{ GeV}$, $0.1069$ ($1.14\times$) at $M_Z$, $0.1275$ ($1.35\times$) at $1\text{ TeV}$.
  - $\mathcal{O}_{4q}$ dominant ($r_0 = 0.0356$): $R(\mu) = 0.0471$ ($0.50\times$) at $m_b$, $0.0553$ ($0.59\times$) at $10\text{ GeV}$, $0.0782$ ($0.83\times$) at $M_Z$, $0.0991$ ($1.05\times$) at $1\text{ TeV}$.
- **$\overline{\text{MS}}$ ($1.27, 4.18\text{ GeV}$, Single-Proton Split):**
  - $\mathcal{O}_{G^3}$ dominant ($r_0 = 0.0923$): $0.1216$ ($1.32\times$) at $\bar m_b$, $0.1316$ ($1.43\times$) at $10\text{ GeV}$, $0.1541$ ($1.67\times$) at $M_Z$, $0.1746$ ($1.89\times$) at $1\text{ TeV}$.
  - $\mathcal{O}_{qGq}$ dominant ($r_0 = 0.0540$): $0.0709$ ($0.77\times$) at $\bar m_b$, $0.0813$ ($0.88\times$) at $10\text{ GeV}$, $0.1045$ ($1.13\times$) at $M_Z$, $0.1257$ ($1.36\times$) at $1\text{ TeV}$.
  - $\mathcal{O}_{4q}$ dominant ($r_0 = 0.0316$): $0.0413$ ($0.45\times$) at $\bar m_b$, $0.0519$ ($0.56\times$) at $10\text{ GeV}$, $0.0755$ ($0.82\times$) at $M_Z$, $0.0970$ ($1.05\times$) at $1\text{ TeV}$.

---

### 3. Fixed-Baseline Correlated $\chi^2$ Analysis of HERA Combined Beauty DIS (`arXiv:1804.01019`)

#### 3.1 Dataset, correlated covariance, and Table 4 baseline validation
To go beyond naive signal-over-total-error estimates, we embed in `verify.py` Module 4 the complete 27-point combined H1+ZEUS beauty reduced cross-section dataset $\sigma_{\rm red}^{b\bar b}(x, Q^2)$ [`arXiv:1804.01019`, Table 3], the exact published 167-source relative correlated experimental systematic covariance $S_{\rm rel}$ (retrieved from the official xFitter repository and verified against NNPDF4.0 commondata to $3.8\times 10^{-16}$), and all 5 published perturbative QCD baseline predictions plus the HERAPDF2.0 NLO FF3A theory uncertainty band extracted from the vector plots Figs. 9 and 11 of `1804.01019`.

Using the unbiased HERA/NNPDF **$t_0$ theory-scaled covariance**,
$$C^{\rm exp, t_0}_{ij}(\mathbf{t}) = \delta_{ij}\left(\frac{\delta_{\rm stat,i}}{100}\,\sigma_i\right)^2 + \left(\delta_{ij}\frac{\delta_{\rm uncor,i}^2}{10^4} + \frac{S_{{\rm rel},ij}}{10^4}\right) t_i t_j,$$
avoids D'Agostini bias from multiplicative systematic uncertainties on downward-fluctuating points (notably bins `#25` at $(Q^2=650, x=0.013)$ and `#27` at $(Q^2=2000, x=0.050)$). Across all 27 beauty points, our embedded covariance and extracted baselines reproduce Paper Table 4 of `1804.01019`:

| Perturbative QCD baseline (`1804.01019` Table 4) | $\chi^2(C^{\rm exp,t_0})$ (27 pts) | $\chi^2(C^{\rm exp,data})$ (27 pts) | Published Table 4 $\chi^2$ |
| :--- | :---: | :---: | :---: |
| HERAPDF2.0 NLO FF3A (FFNS) | **33.53** | 33.04 | **33** |
| HERAPDF2.0 NLO RTOPT (VFNS) | **33.56** | 32.79 | **33** |
| ABMP16 NLO (FFNS) | **38.95** | 30.96 | **37** |
| ABMP16 appr. NNLO (FFNS) | **43.92** | 33.44 | **41** |
| HERAPDF2.0 appr. NNLO RTOPT (VFNS) | **46.22** | 36.69 | **45** |

#### 3.2 Fixed-baseline correlated $\chi^2$ fit with independent $x$-shapes
We restrict the fit to the 6 high-$Q^2$ points ($Q^2 \ge 200\text{ GeV}^2 \gg 4m_b^2$, $x \in [0.005, 0.050]$), where heavy-quark collinear factorization is well above threshold. Adding the fully correlated HERAPDF2.0 NLO FF3A theory uncertainty band $C^{\rm th}_{ij} = \delta t_i\,\delta t_j$ to $C^{\rm exp,t_0}$ yields a baseline $\chi^2_0 = 4.13$ for 6 points. For each unit-momentum intrinsic-bottom shape $b_0^+(x, m_b)$ evolved to $Q$ by exact Mellin-space LO non-singlet DGLAP evolution, the intrinsic-bottom contribution to $\sigma_{\rm red}^{b\bar b}$ is $\Delta\sigma_k^{\rm IB} = I_b^{(5)}(m_b)\,s_k$, computed in both **LO ACOT-$\chi$** (with rescaling variable $\chi = x(1 + 4m_b^2/Q^2)$ and exact massive-kinematic $F_2, F_L$ factors) and massless **5FNS** ($\Delta\sigma_k = e_b^2\,x b^+(x,Q)$, $e_b^2 = 1/9$). Minimizing
$$\chi^2(I_b) = (\mathbf{r} - I_b\,\mathbf{s})^T C^{-1} (\mathbf{r} - I_b\,\mathbf{s}), \qquad \mathbf{r} \equiv \boldsymbol{\sigma}_{\rm exp} - \mathbf{t}_{\rm pert},$$
yields exact analytic best-fit $\hat I_b = \frac{\mathbf{s}^T C^{-1}\mathbf{r}}{\mathbf{s}^T C^{-1}\mathbf{s}}$, uncertainty $\sigma_I = (\mathbf{s}^T C^{-1}\mathbf{s})^{-1/2}$, one-sided physical profile-likelihood 95% CL upper limit ($\Delta\chi^2 = 2.7055$ relative to $\min_{I_b\ge 0}\chi^2(I_b)$), and truncated-Gaussian Bayesian 95% CL upper limit (flat prior on $I_b \ge 0$).

| Shape at $\mu = m_b = 4.92\text{ GeV}$ | Mode | $\hat I_b^{(5)}(m_b) \pm \sigma_I$ | Prof 95% CL ($I_b\ge 0$) | Bayes 95% CL ($I_b\ge 0$) | Implied $I_b^{(4)}/I_c^{(3)}$ (at $I_c^{(3)}=0.62\%$) | Rough sens. estimate (zero-res, uncorr.) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Sea-like $x^{-0.2}(1-x)^7$ ($\langle x\rangle=0.09$) | ACOT-$\chi$ | $+0.01 \pm 0.22\%$ | $\le 0.38\%$ | $\le 0.45\%$ | $\le 0.67\text{--}0.79$ | $0.29\%$ |
| Flat-sea $(1-x)^5$ ($\langle x\rangle=0.14$) | ACOT-$\chi$ | $-0.01 \pm 0.35\%$ | $\le 0.56\%$ | $\le 0.67\%$ | $\le 0.99\text{--}1.19$ | $0.44\%$ |
| Soft-val $x^{0.5}(1-x)^4$ ($\langle x\rangle=0.23$) | ACOT-$\chi$ | $-0.06 \pm 0.77\%$ | $\le 1.22\%$ | $\le 1.48\%$ | $\le 2.14\text{--}2.61$ | $1.07\%$ |
| BHPS 5-quark valence ($\langle x\rangle=0.29$) | ACOT-$\chi$ | $-0.85 \pm 8.15\%$ | $\le 12.57\%$ | $\le 15.42\%$ | $\le 22.18\text{--}27.19$ | $12.48\%$ |
| Hard-val $x^3(1-x)^2$ ($\langle x\rangle=0.57$) | ACOT-$\chi$ | $-6.39 \pm 42.55\%$ | $\le 63.88\%$ | $\le 79.29\%$ | $\le 112.7\text{--}139.9$ | $64.36\%$ |
| Sea-like $x^{-0.2}(1-x)^7$ ($\langle x\rangle=0.09$) | 5FNS | $+0.03 \pm 0.17\%$ | $\le 0.31\%$ | $\le 0.35\%$ | $\le 0.54\text{--}0.62$ | $0.22\%$ |
| BHPS 5-quark valence ($\langle x\rangle=0.29$) | 5FNS | $-1.38 \pm 8.90\%$ | $\le 13.33\%$ | $\le 16.57\%$ | $\le 23.52\text{--}29.23$ | $13.51\%$ |
| Hard-val $x^3(1-x)^2$ ($\langle x\rangle=0.57$) | 5FNS | $-8.42 \pm 45.30\%$ | $\le 66.57\%$ | $\le 83.43\%$ | $\le 117.4\text{--}147.2$ | $68.21\%$ |

**Baseline and covariance cross-checks (ACOT-$\chi$, 6 high-$Q^2$ points):**
- `HERAPDF2.0 NLO FF3A (data-cov + th)`: Sea $-0.09\pm 0.22\%$ (P95 $\le 0.28\%$, B95 $\le 0.38\%$); BHPS $-2.56\pm 7.01\%$ (P95 $\le 9.25\%$, B95 $\le 12.15\%$); Hard $-15.68\pm 36.56\%$ (P95 $\le 46.47\%$, B95 $\le 62.10\%$) — showing the expected D'Agostini downward shift when multiplicative errors are scaled by downward-fluctuating data.
- `ABMP16 NNLO FFNS (t0-cov + th)`: Sea $+0.05\pm 0.22\%$ (P95 $\le 0.42\%$, B95 $\le 0.47\%$); BHPS $-2.66\pm 8.33\%$ (P95 $\le 11.31\%$, B95 $\le 14.68\%$); Hard $-15.67\pm 43.53\%$ (P95 $\le 57.62\%$, B95 $\le 75.64\%$).
- `HERAPDF2.0 NNLO RTOPT (t0-cov + th)`: Sea $+0.09\pm 0.22\%$ (P95 $\le 0.46\%$, B95 $\le 0.50\%$); BHPS $-4.17\pm 8.52\%$ (P95 $\le 10.45\%$, B95 $\le 14.18\%$); Hard $-23.45\pm 44.51\%$ (P95 $\le 53.43\%$, B95 $\le 73.20\%$).

**Important caveats on the fixed-baseline fit and momentum sum rule:**
1. *Fixed-baseline linear approximation:* Holding the perturbative gluon and light-quark PDFs fixed neglects background refitting compensations, and for BHPS/hard shapes where the linear limits reach $12\text{--}80\%$, perturbative linearity and momentum conservation break down. The quantitative conclusion is nevertheless robust: HERA beauty DIS ($x \le 0.050$) is completely blind to valence-like intrinsic bottom at the expected $\sim 0.06\%$ level—even after DGLAP evolution shifts BHPS weight into $x=0.032$ ($3.41\times$ at $Q^2=650\text{ GeV}^2$) and $x=0.050$ ($2.56\times$ at $Q^2=2000\text{ GeV}^2$).
2. *Momentum sum rule:* The QCD momentum sum rule $\sum_i I_i(\mu)=1$ alone imposes only the trivial bound $I_b \le 1$. Tightening this via momentum conservation requires a full global PDF fit with a freely parameterized $b^+(x)$ (not yet performed in the literature; [`1504.05156`, `2402.11344`]). For reference, the continuum physical-point $N_f=2+1+1$ lattice QCD sum at $\mu=2\text{ GeV}$ ($\overline{\text{MS}}$) gives $\langle x\rangle_{u+d+s+c+g} = 0.995(60)(29)$ ($\pm 6.7\%$ combined uncertainty; ETMC [`arXiv:2607.21230`, Table II]), which does not yet include dynamical bottom quarks.
3. *Other existing beauty datasets:* Integrated forward $Z+b$ at LHCb 7 TeV (`arXiv:1411.1264`, $295 \pm 60 \pm 51 \pm 10\text{ fb}$, $27\%$ total uncertainty, no rapidity binning) and central ATLAS 13 TeV $Z+b$ (`arXiv:2403.15093`, $|y|<2.5$, probing $x\lesssim 0.1$) likewise lack the high-$x$ sensitivity needed to test $I_b/I_c \sim m_c^2/m_b^2$.

---

## Verification

All analytical identities and numerical results above are verified end-to-end by the self-contained script `verify.py` (Python 3 using only the standard library, `numpy`, and `scipy`; zero network calls, zero external files; full execution time $\approx 4.5\text{ s}$; exits with status 0):

1. **Module 1 (Anomalous dimensions, 3-loop OMEs, EKO $A_{HH}^{(1)}/A_{gH}^{(1)}$, 2-loop RGE):**
   - Verifies exact rational + $\zeta_3$ momentum conservation of 1-, 2-, and 3-loop MVV $N=2$ anomalous dimensions (`hep-ph/0403192`, `hep-ph/0404111`) for $n_f=3,4,5$.
   - Verifies momentum conservation ($<8\times 10^{-14}$) and 3-loop Callan–Symanzik RGE invariance ($<2\times 10^{-13}$) of the Bierenbaum–Blümlein–Klein (`0904.3563`) massive OMEs in both OS and $\overline{\text{MS}}$ schemes.
   - Verifies numerically ($<10^{-13}$) that $N=2$ moments of Eqs. (20a)–(20b) of `1510.00009` equal EKO's implemented `A_hh(2, -L)` and `A_gh(2, -L)` (`2202.02338`) and verifies exact 2-loop RGE invariance of $K_{iQ}^{(2),\rm log}$ and $\Delta K_{QQ}^{(2),\overline{\text{MS}}-\text{OS}}$ ($<10^{-13}$).
2. **Module 2 (Coupled $N=2$ VFNS transfer matrix, factorization, stability, NNPDF4.0 check):**
   - Integrates the exact 4-component NNLO coupled DGLAP ODE (`DOP853`, `rtol=1e-13`) with exact threshold matching across $3\to 4\to 5$ flavours, printing the exact factorization ($1.2317 \times 1.0625 = 1.3087 \to 1.3144$ pole; $1.2564 \times 1.0753 \to 1.3230$ $\overline{\text{MS}}$), full order-by-order transfer-matrix tables, matching-scale spreads ($35.09\% \to 11.69\% \to 2.38\%$), unknown $c_{QQ}^{(2)}$ MHOU ($\pm 1.2\%$), momentum-compensation table, NNPDF4.0 Table S1 Jacobian consistency check (`0.815, 0.821, 0.857` vs `0.7994, 0.8306, 0.8581`), and direct $x$-space Mellin-inversion check of $x$-shape independence.
3. **Module 3 (First-principles 1-loop OPE audit & multi-operator interference):**
   - Executes the 4D polynomial-jet + 600-cell spherical 11-design 1-loop heat-kernel expansion for an arbitrary non-Abelian $SU(3)$ gauge field, verifying the $d=4$ UV log to $7.0\times 10^{-16}$ and `hep-ph/0002240` Eq. (48) to $2.6\times 10^{-15}$.
   - Verifies the exact Bianchi + IBP reduction to 3 real operators on an $N=8$ periodic 4D $SU(3)$ torus ($5.5\times 10^{-16}$) and confirms $\operatorname{tr}_c(G^\alpha{}_+ G_{\alpha+}) = -\frac{1}{2}T^G_{++}$ (fixing the factor-of-2 omission in Eqs. (69) and (72) of `hep-ph/0002240`).
   - Reproduces the multi-operator interference counterexamples ($\xi_1 = -0.5 \Rightarrow +1.4147$, $\xi_1 = -1.2 \Rightarrow -1.4885$ in $\overline{\text{MS}}$), sign-flip windows, and conditional single-operator-dominance benchmarks.
4. **Module 4 (HERA combined beauty DIS correlated $\chi^2$ fit):**
   - Validates the embedded 27-point dataset, 167-source correlated systematic covariance, and 5 published perturbative QCD baselines against `arXiv:1804.01019` Table 4.
   - Verifies Mellin-space BHPS inversion against its closed form ($<10^{-8}$) and computes the exact fixed-baseline correlated $\chi^2$ fits ($\hat I_b \pm \sigma_I$, Prof95, Bayes95), baseline/covariance cross-checks, and side-by-side rough sensitivity estimates for all 5 $x$-shapes in both LO ACOT-$\chi$ and massless 5FNS.

---

## Sources

Every source listed below was downloaded and inspected directly; all equation and table numbers are verified against the published/preprint text:

1. **T. Boettcher**, *Topological heavy-flavor tagging and intrinsic bottom at the Electron-Ion Collider*, Phys. Rev. D **109**, 092010 (2024), [`arXiv:2402.11344`](https://arxiv.org/abs/2402.11344) [Sec. I, Eq. (5)].
2. **F. Lyonnet, A. Kusina, T. Ježo, K. Kovařík, F. Olness, I. Schienbein, and J.-Y. Yu**, *On the intrinsic bottom content of the nucleon and its impact on heavy new physics at the LHC*, JHEP **07** (2015) 141, [`arXiv:1504.05156`](https://arxiv.org/abs/1504.05156) [Sec. 2.2 Eq. (2.11), Eq. (2.14); Sec. 2.3 Eqs. (2.16)–(2.17); Sec. 2.5 Fig. 4].
3. **R. D. Ball, V. Bertone, M. Bonvini, S. Forte, P. Groth Merrild, J. Rojo, and L. Rottoli**, *Intrinsic charm in a matched general-mass scheme*, Phys. Lett. B **754** (2016) 49, [`arXiv:1510.00009`](https://arxiv.org/abs/1510.00009) [Eq. (7); Appendix Eqs. (20a)–(20b)].
4. **R. D. Ball, M. Bonvini, and L. Rottoli**, *Charm in Deep-Inelastic Scattering*, JHEP **11** (2015) 122, [`arXiv:1510.02491`](https://arxiv.org/abs/1510.02491) [Sec. 4.1, Eqs. (4.4)–(4.5)].
5. **A. Candido, F. Hekhorn, and G. Magni**, *EKO: evolution kernel operators*, Eur. Phys. J. C **82** (2022) 976, [`arXiv:2202.02338`](https://arxiv.org/abs/2202.02338), and public EKO source repository <https://github.com/NNPDF/eko> (`src/ekore/operator_matrix_elements/unpolarized/space_like/as1.py`, `as2.py`, `doc/source/theory/Matching.rst`).
6. **R. D. Ball et al. (NNPDF Collaboration)**, *Evidence for intrinsic charm quarks in the proton*, Nature **608** (2022) 483, [`arXiv:2208.08372`](https://arxiv.org/abs/2208.08372) [Supplementary Information Table S1].
7. **M. Franz, M. V. Polyakov, and K. Goeke**, *Heavy quark mass expansion and intrinsic charm in light hadrons*, Phys. Rev. D **62** (2000) 074024, [`arXiv:hep-ph/0002240`](https://arxiv.org/abs/hep-ph/0002240) [Sec. 2.2.6 Eqs. (47)–(48); Sec. 3.4 Eqs. (67)–(72)].
8. **H. Abramowicz et al. (H1 and ZEUS Collaborations)**, *Combination and QCD analysis of charm and beauty production cross-section measurements in deep inelastic $ep$ scattering at HERA*, Eur. Phys. J. C **78** (2018) 473, [`arXiv:1804.01019`](https://arxiv.org/abs/1804.01019) [Tables 3–4, Sec. 5.1, Figs. 9 & 11], with published 167-source correlated uncertainty table from xFitter (`fitters/xfitter-datafiles`, `H1ZEUS_Beauty_combined.dat`) and NNPDF4.0 commondata (`NNPDF/nnpdf`, `HERA_NC_318GEV_EAVG/*BOTTOM-SIGMARED.yaml`).
9. **S. Moch, J. A. M. Vermaseren, and A. Vogt**, *The Three-Loop Splitting Functions in QCD: The Non-Singlet Case*, Nucl. Phys. B **688** (2004) 101, [`arXiv:hep-ph/0403192`](https://arxiv.org/abs/hep-ph/0403192), and *The Singlet Case*, Nucl. Phys. B **691** (2004) 129, [`arXiv:hep-ph/0404111`](https://arxiv.org/abs/hep-ph/0404111).
10. **I. Bierenbaum, J. Blümlein, and S. Klein**, *Mellin Moments of the $O(\alpha_s^3)$ Heavy Flavor Contributions to unpolarized Deep-Inelastic Scattering at $Q^2 \gg m^2$ and Anomalous Dimensions*, Nucl. Phys. B **820** (2009) 417, [`arXiv:0904.3563`](https://arxiv.org/abs/0904.3563).
11. **J. Ablinger et al.**, *The Single-Mass Variable Flavor Number Scheme at Three-Loop Order*, [`arXiv:2510.02175`](https://arxiv.org/abs/2510.02175).
12. **C. Alexandrou et al. (ETMC)**, *Spin and momentum fraction carried by partons in the nucleon*, [`arXiv:2607.21230`](https://arxiv.org/abs/2607.21230) [Table II].
13. **Y. N. Lima, A. V. Giannini, and V. P. Gonçalves**, *$B$-meson production at forward rapidities in $pp$ collisions at the LHC: Estimating the intrinsic bottom contribution*, [`arXiv:2403.04619`](https://arxiv.org/abs/2403.04619).
14. **R. Aaij et al. (LHCb Collaboration)**, *Measurement of the $Z+b$-jet cross-section in $pp$ collisions at $\sqrt{s}=7\text{ TeV}$ in the forward region*, JHEP **01** (2015) 064, [`arXiv:1411.1264`](https://arxiv.org/abs/1411.1264).
15. **ATLAS Collaboration**, *Measurements of $Z$-boson production in association with $b$- or $c$-jets at $\sqrt{s}=13\text{ TeV}$*, [`arXiv:2403.15093`](https://arxiv.org/abs/2403.15093).
16. **S. J. Brodsky et al.**, *A review of the intrinsic heavy quark content of the nucleon*, Adv. High Energy Phys. **2015**, 231547 (2015), [`arXiv:1504.06287`](https://arxiv.org/abs/1504.06287).
17. **M. Guzzi et al. (CTEQ-TEA Collaboration)**, *The persistent nonperturbative charm enigma*, Phys. Lett. B **843** (2023) 137975, [`arXiv:2211.01387`](https://arxiv.org/abs/2211.01387).

---

## Comparison with known results

- **Lyonnet et al. (`arXiv:1504.05156`) and Boettcher (`arXiv:2402.11344`) / Lima et al. (`arXiv:2403.04619`):** Lyonnet et al. already formulated both the *Different Scales* boundary condition $b_1(x,m_b) = (m_c^2/m_b^2)c_1(x,m_c)$ [Sec. 2.3, Eq. (2.16)] and the *Same Scales* ansatz [Eq. (2.17)], comparing them numerically for BHPS in Sec. 2.5 (Fig. 4) under decoupled NLO non-singlet evolution (explicitly noting momentum-sum-rule violation in Eq. (2.14)), while Boettcher (`2402.11344`, Eq. (5)) and Lima et al. (`2403.04619`) apply common-scale $m_c^2/m_b^2$ scaling at $Q^2$. Our contribution does *not* invent the Different Scales threshold ansatz; rather, it closes the momentum-conserving coupled NNLO singlet $N=2$ evolution and threshold-matching map for arbitrary independent $x$-shapes, shows transparently that the $\approx 1.31$ threshold enhancement is LO charm evolution ($\approx 1.23$) times the known 1-loop matching ratio ($\approx 1.06$), and quantifies the radiative $T_{bc}$ feed-through floor ($+3.2\%$ at $M_Z$) and momentum-compensation prescription spread ($R/r_0 \in [0.92, 1.63]$ at $M_Z$).
- **Ball et al. (`arXiv:1510.00009`, `1510.02491`), EKO (`arXiv:2202.02338`), and NNPDF4.0 (`arXiv:2208.08372`):** Ball et al. derived the $\mathcal{O}(\alpha_s)$ heavy-quark-initiated matching kernels $K_{hh}^{(1)}$ and $K_{gh}^{(1)}$ (`1510.00009`, Appendix Eqs. (20a)–(20b)) and extended the decoupling-scheme VFNS to bottom (`1510.02491`, Sec. 4.1 Eqs. (4.4)–(4.5)). EKO (`2202.02338`) already implements $A_{HH}^{(1)}$ and $A_{gH}^{(1)}$, and NNPDF4.0 (`2208.08372`) used EKO for its 3FNS charm determination; our $N=2$ transfer matrix reproduces NNPDF4.0 Table S1's 4FNS-to-3FNS PDF-uncertainty Jacobian (`0.815, 0.821, 0.857`) to $1\text{--}2\%$ (`0.799, 0.831, 0.858`), confirming consistency rather than any omission. What is genuinely new beyond EKO's current $\mathcal{O}(a_s)$ heavy-quark matching column is the derivation and inclusion of the RGE-fixed $\mathcal{O}(a_s^2)$ heavy-quark matching logarithms $K_{iQ}^{(2),\rm log}$ and the $\overline{\text{MS}}$–pole mass-scheme shift $\Delta K_{QQ}^{(2),\overline{\text{MS}}-\text{OS}} = (+\frac{1024}{27} - \frac{256}{9}L_{\overline{\text{MS}}})a_s^2$, which reduce matching-scale spread in $T_{bb}/T_{cc}$ at $M_Z$ from $11.7\%$ to $2.4\%$.
- **Franz, Polyakov, and Goeke (`arXiv:hep-ph/0002240`):** Our first-principles 4D polynomial-jet + 600-cell audit confirms their full 1-loop Euclidean expansion [Eq. (48)] to machine precision ($2.6\times 10^{-15}$), corrects the omitted factor-of-2 colour trace $\operatorname{tr}_c(T^a T^b) = \frac{1}{2}\delta^{ab}$ in Eqs. (69) and (72), retains the two light-quark EOM operators ($\mathcal{O}_{qGq}, \mathcal{O}_{4q}$) dropped in Eq. (68), and proves that multi-operator interference among the three twist-4 operators with $\alpha_s^0, \alpha_s^1, \alpha_s^2$ coefficients of both signs prevents any model-independent OPE range on $r_0/(m_c^2/m_b^2)$ (restricting $[0.34, 1.0]\,m_c^2/m_b^2$ strictly to single-operator dominance or same-sign contributions).
- **Combined HERA beauty DIS (`arXiv:1804.01019`) and ETMC lattice QCD (`arXiv:2607.21230`):** Whereas `1804.01019` evaluates only perturbative-bottom QCD baselines (Table 4), we perform a fixed-baseline correlated $\chi^2$ fit using the published 167-source covariance matrix and perturbative baselines to quantify the empirical $x$-shape blind spot across sea-like ($\le 0.38\text{--}0.45\%$), BHPS ($\le 12.6\text{--}15.4\%$), and hard-valence ($\le 64\text{--}79\%$) intrinsic bottom shapes, explicitly separated from rough zero-residual sensitivity estimates and without invoking any unsupported momentum-sum-rule ceiling.
