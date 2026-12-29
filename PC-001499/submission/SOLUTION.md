# PC-001499 (PC-1499): Nonperturbative Charm in the Proton at Large Momentum Fraction

## Result

We perform a complete exact three-loop single-mass variable-flavor-number-scheme (VFNS) and two-loop next-to-next-to-leading-logarithmic (NNLL) Sudakov re-evaluation of the large-$x$ nonperturbative ("intrinsic") charm evidence budget across all eight public LHAPDF6 ensembles relevant to the 2022–2026 dispute (`NNPDF40` NNLO, NNLO+MHOU, aN3LO, aN3LO+MHOU, and perturbative-charm `pch`; `MSHT20` NNLO and aN3LO; and `CT18FC`), together with exact three-loop perturbative $c - \bar{c}$ asymmetry matching and a correlated reassessment of LHCb 13 TeV forward $Z+c$ data under NLO+PS/MPI/shower systematics. All NNPDF4.0 uncertainties are evaluated strictly with their **native Monte Carlo replica uncertainties** (without any ad hoc Hessian tolerance multiplier, in accord with `arXiv:2109.02653` Sec. 5.3), and compared transparently against `CT18FC`'s own published tolerance-based bounds (`arXiv:2211.01387` Eq. `(FC-moments)`). All results are reproduced by the standalone verification script `verify.py` (stdlib + `numpy` + `scipy` only, zero network or external-file dependencies, passing `python3 -W error` with exit code 0).

### Summary of Core Quantitative Findings

1. **Exact 3-loop VFNS $\to$ 3FNS total momentum-fraction audit (`arXiv:2510.02175` `libome`):**
   Using the exact three-loop single-mass unpolarized operator matrix elements (OMEs) of Ablinger et al. (`arXiv:2510.02175`, benchmarked to $4.00\times 10^{-11}$ on all 28 Table 2 entries, $3.76\times 10^{-8}$ on all 24 Table 4 moments, and $1.45\times 10^{-9}$ on $N=2$ momentum sum rules), the exact three-loop matching shift $\Delta_{3\mathrm{L}-2\mathrm{L}}\langle x\rangle_{c^+}^{\mathrm{3FNS}}$ at $Q_c = m_c = 1.51\text{ GeV}$ ($\overline{\text{MS}}$ factorization, on-shell pole mass) is **$-0.3203\%$ (expanded) / $-0.3557\%$ (exact matrix inverse)** on `NNPDF40_an3lo_as_01180_mhou` (and **$-0.3295\%$ / $-0.3647\%$** on backward-evolved `NNPDF40_nnlo_as_01180`, 32–39% smaller than the pre-2024 approximate $\pm 0.54\%$ matching MHOU quoted in Table S1 of `arXiv:2208.08372`). In the scale-independent 3FNS at $Q_c = m_c = 1.51\text{ GeV}$, the total charm momentum fraction under native NNPDF4.0 Monte Carlo uncertainties is:
   - `NNPDF40_an3lo_as_01180_mhou`:
     $$\langle x\rangle_{c^+}^{\mathrm{3FNS}} = +0.6769 \pm 0.2718_{\mathrm{pdf}} \pm 0.3203_{\mathrm{2L\to 3L}}\% \quad (\text{EKO3 expanded: } +1.61\sigma),$$
     $$\langle x\rangle_{c^+}^{\mathrm{3FNS}} = +0.6683 \pm 0.2933_{\mathrm{pdf}} \pm 0.3203_{\mathrm{2L\to 3L}} \pm 0.0542_{\mathrm{Sud}}\% \quad (\text{NNLL Sudakov: } +1.53\sigma).$$
   - `NNPDF40_an3lo_as_01180`: $\langle x\rangle_{c^+}^{\mathrm{3FNS}} = +0.6279\%$ (EKO3, $+1.58\sigma$) / $+0.6156\%$ (NNLL, $+1.50\sigma$).
   - `NNPDF40_nnlo_as_01180_mhou`: $\langle x\rangle_{c^+}^{\mathrm{3FNS}} = +0.5336\%$ (EKO3, $+1.32\sigma$) / $+0.5120\%$ (NNLL, $+1.22\sigma$).
   - `MSHT20nnlo_as118` ($m_c = 1.40\text{ GeV}$): closes to zero at NNLO ($-0.0037 \pm 0.0001\%$), validating zero intrinsic charm.
   - `MSHT20an3lo_as118` ($m_c = 1.40\text{ GeV}$): 4FNS $+0.6225 \pm 0.0314\%$ inverts under exact three-loop matching to **$+0.1332 \pm 0.0254\%$ (exact inverse) / $+0.2020 \pm 0.0258\%$ (expanded)**, quantifying the positive charm momentum absorbed by MSHT20aN3LO's data-fitted pre-2024 nuisance parameter $a_{Hg}^{(3)}$ beyond exact perturbative three-loop matching.
   - `CT18FC` ($m_c = 1.27\text{ GeV}$, `arXiv:2211.01387` Eq. `(FC-moments)`): pre-matching 3FNS best-fit values span $+0.4078\%$ (`CT18X BHPS3`) to $+0.6060\%$ (`MCME`), consistent with zero within CT18's tolerance intervals (e.g., BHPS3 $0.48^{+0.63}_{-0.43}\%$ at $\Delta\chi^2=10$ and $0.48^{+0.90}_{-0.48}\%$ at $\Delta\chi^2=30$).

2. **Discovery of the unresummed large-$x$ $A_{HH}$ pathology in `EKO`/NNPDF and exact 2-loop NNLL Sudakov correction (3FNS moments $N = 2\text{--}10$):**
   Direct audit and analytical matching show that `EKO` (`v0.15.7`) sets the entire heavy-quark-initiated matching column $(A_{qH}, A_{gH}, A_{HH})^T \equiv 0$ at $\mathcal{O}(a_s^2)$ and $\mathcal{O}(a_s^3)$. Because $A_{HH}^{(1)}(N, L=0) \sim -4 C_F S_1^2(N-1)$ is large and negative at large $N$, fixed-order backward inversion suffers two severe pathologies:
   - `BACKWARD_EXACT` hits a **spurious pole** $1 + a_s A_{HH}^{(1)}(N) = 0$ at $N \approx 11.4$ ($\alpha_s(1.51) = 0.3462$, `NNPDF40`) and $N \approx 9.8$ ($\alpha_s(1.27) = 0.3832$), violating Hausdorff moment monotonicity ($M_{10}=+0.0455\% > M_9=+0.0379\%$) and turning negative ($M_{12}=-0.0511\%$ in `NNPDF40_an3lo_mhou`).
   - `BACKWARD_EXPANDED` omits the exact two-loop NNLL Sudakov exponent of space-like $A_{HH}(N, L=0)$ (Gardi `hep-ph/0501257` Eq. (3.18) plus the exact eikonal heavy-quark loop cut $-\frac{448}{81} S_1$), which we verify to machine precision ($\le 7.1\times 10^{-14}$ on $L_N^4, L_N^3, L_N^2, L_N^1$) directly against the exact two-loop time-like heavy-quark fragmentation kernel `heavy2heavy.m` of Biello, Generet, & Niggetiedt (`arXiv:2612.38700`) / Melnikov & Mitov (`hep-ph/0404143`):
     $$G_2(N) = -32.000000\,S_1^3(N-1) - 0.695443\,S_1^2(N-1) - 76.764008\,S_1(N-1).$$
   - Because `EKO` omits $A_{HH}^{(2)}$, its NNLO-vs-aN3LO matching-MHOU diagnostic (`dEKO23`) is **blind to the dominant large-$x$ matching uncertainty**: for `NNPDF40_an3lo_as_01180_mhou`, the Sudakov shift `dSud` $= |M_N^{\mathrm{NNLL}} - M_N^{\mathrm{ExpNLL}}|$ exceeds `dEKO23` by **$3.5\times$ at $N=3$** ($0.0621\%$ vs. $0.0175\%$), **$17.2\times$ at $N=4$** ($0.0481\%$ vs. $0.0028\%$), **$4.8\times$ at $N=6$** ($0.0265\%$ vs. $0.0055\%$), and **$3.8\times$ at $N=8$** ($0.0161\%$ vs. $0.0042\%$).
   - Under native NNPDF4.0 MC uncertainties, restoring `dSud` leaves the **$N=3$ moment pull right at $3.0\sigma$** across all three modern ensembles (**$+3.06\sigma$** for `nnlo_mhou`, **$+3.04\sigma$** for `an3lo`, and **$+3.00\sigma$** for `an3lo_mhou`, down from $+3.48\text{--}3.57\sigma$ in `EKO3`), while reducing **all higher moments ($N \ge 4$) below $3\sigma$** (e.g., on `an3lo_mhou`: **$+3.43\sigma \to +2.68\sigma$** at $N=4$, **$+3.06\sigma \to +2.28\sigma$** at $N=5$, and **$+2.64\sigma \to +1.95\sigma$** at $N=6$; similarly $N=4$: $+2.71\sigma$ on `nnlo_mhou` and $+2.66\sigma$ on `an3lo`).

3. **Exact $A_{HH}$-independent 4FNS Null-Hypothesis Test ($H_0: c_{\mathrm{3FNS}}^+ \equiv 0$) and Forward-Matched Regularized 3FNS Reconstruction:**
   Because the unknown regular piece of space-like $A_{HH}^{(2)}$ and the $u=1/2$ pole-mass IR renormalon make direct backward Sudakov inversion mathematically ill-posed on spline-interpolated PDFs, we decouple the *existence test* from $A_{HH}$ completely via exact direct $x$-space three-loop convolution in the 4FNS ($H_0$ predicts $x c_{\mathrm{pert}}^{+(4)} = A_{Qg}^{\mathrm{3L}} \otimes x g^{(3)} + A_{Qq}^{\mathrm{PS,3L}} \otimes x\Sigma^{(3)}$ with **zero $A_{HH}$ dependence**). Because this 4FNS test is strictly independent of $A_{HH}$, restoring $A_{HH}$ Sudakov terms **cannot** alter or lower it. Under native NNPDF4.0 MC uncertainties plus exact 2L$\to$3L matching MHOU:
   - **Integrated large-$x$ 4FNS excess** $\int_{0.20}^{0.70} (x c_4^+ - x c_{\mathrm{pert}}^{\mathrm{3L}})\,dx$: exceeds **$3.6\sigma$** for all three newer NNPDF4.0 ensembles — **$+0.643 \pm 0.163_{\mathrm{pdf}} \pm 0.009_{\mathrm{mhou}}\%$ ($3.93\sigma$)** on `nnlo_mhou`, **$+0.638 \pm 0.174 \pm 0.007\%$ ($3.66\sigma$)** on `an3lo`, and **$+0.625 \pm 0.169 \pm 0.008\%$ ($3.70\sigma$)** on `an3lo_mhou` (while baseline `nnlo` at $Q=1.65\text{ GeV}$ gives $+0.573 \pm 0.194 \pm 0.008\%$, **$2.96\sigma$**).
   - **Pointwise peak pull** against exact three-loop perturbative charm: exceeds **$3.5\sigma$** for all three newer ensembles — **$+3.70\sigma$** ($x = 0.30$, `nnlo_mhou`), **$+3.71\sigma$** ($x = 0.40$, `an3lo`), and **$+3.51\sigma$** ($x = 0.35$, `an3lo_mhou`), vs. **$+2.65\sigma$** ($x = 0.45$, baseline `nnlo`).
   - **Multi-point correlated $\chi^2$ tests:** across the 5 points $x \in \{0.2, 0.3, 0.4, 0.5, 0.6\}$ (including correlated rank-1 2L-vs-3L MHOU), $\chi^2/5 = 16.68/5$ ($p = 5.14\times 10^{-3}$, **$2.80\sigma$**) on `nnlo_mhou`, $14.43/5$ ($p = 1.31\times 10^{-2}$, **$2.48\sigma$**) on `an3lo`, $14.80/5$ ($p = 1.13\times 10^{-2}$, **$2.53\sigma$**) on `an3lo_mhou`, and $8.84/5$ ($p = 0.116$, **$1.57\sigma$**) on baseline `nnlo`; across the 7 points $x \in [0.15, 0.70]$, $\chi^2/7 = 22.54/7$ ($p = 2.05\times 10^{-3}$, **$3.08\sigma$**) on `nnlo_mhou` and $17.18/7$ ($p = 1.63\times 10^{-2}$, **$2.40\sigma$**) on `an3lo_mhou`.
   - **Forward-matched 3FNS shape/momentum reconstruction:** Forward-matching smooth 3FNS shapes through $A_{HH}^{\mathrm{NNLL}}$ (super-exponentially convergent) shows that Sudakov soft-gluon radiation shifts an exact BHPS peak from **$x_{\mathrm{peak}} = 0.315 \to 0.240$** in the 4FNS and suppresses $x c^+(0.45)$ by **$-49.7\%$**. Fitting the correlated 7-point 4FNS residual ($x \in [0.15, 0.70]$) reveals an unacknowledged **scheme/shape tension**: without $A_{HH}$ (`no_ahh`, matching `CT18FC`'s threshold convention), BHPS gives an excellent fit ($\chi^2/6 = 3.72/6$, free Beta $x_{\mathrm{peak}}^{\mathrm{3FNS}} = 0.309$), whereas with NNLL Sudakov matching (`exp_nnll`), BHPS $\chi^2/6$ doubles to **$7.41/6$** ($10.01/6$ in `nnlo_mhou`) and a free Beta 3FNS profile shifts hard to **$x_{\mathrm{peak}}^{\mathrm{3FNS}} = 0.419$** ($\langle x\rangle_{c^+}^{\mathrm{3FNS}} = 0.856\%$, truncated $\int_{0.2}^1 = 0.770\%$, $\int_{0.3}^1 = 0.647\%$, $\chi^2/4 = 4.02/4$).

4. **Matching-Scale ($Q_c$) Invariance Audit ($Q_c \in [m_c, 4.0\text{ GeV}]$) and Exact `CT18FC` Threshold-Matching Accounting:**
   Deriving and implementing the exact two-loop RGE-mandated logarithmic terms $\Delta\mathbf{A}_{\cdot H}^{(2)}(N, L)$ for the heavy-quark column (exact momentum sum rule verified to $< 10^{-13}$) collapses the artificial `EKO3` scale drift across $Q_c \in [1.51, 4.00\text{ GeV}]$ in `NNPDF40_an3lo_as_01180_mhou` by **$15.3\times$ at $N=4$** ($0.0252\% \to 0.0017\%$) and **$105.0\times$ at $N=6$** ($0.0141\% \to 0.0001\%$). Conversely, at $N=2$, even exact three-loop + exact RGE retains a monotonic **$+0.225\%$ (`RGE_N3LO`) to $+0.265\%$ (`RGE_NNLL`)** drift ($+0.370\%$ in purely perturbative `MSHT20nnlo`), providing an independent scale-variation proof of an irreducible $\sim \pm 0.25\text{--}0.35\%$ $\mathcal{O}(\alpha_s^4)$ MHOU on the total 3FNS momentum fraction $\langle x\rangle_{c^+}^{\mathrm{3FNS}}$.
   - **Resolution of the `CT18FC` $Q = 1.27 \to 1.334159\text{ GeV}$ threshold step:** Direct analysis of `CT18FC.tar.gz` confirms that subgrid 1's lower boundary knot $Q = m_c = 1.27\text{ GeV}$ stores the **pre-matching ($n_f=3$)** boundary PDF (continuous with subgrid 0, mirroring the $b$-quark threshold at $Q = 4.75\text{ GeV}$), while the first strictly above-threshold knot $Q = 1.334159\text{ GeV}$ stores the post-matching ($n_f=4$) evolved PDF. Across all four central `CT18FC` sets (`BHPS3`, `MBMC`, `MCME`, `CT18X`), the observed rise between $Q = 1.27$ and $1.334159\text{ GeV}$ ($+0.366\text{--}0.369\%$ at $N=2$, $+0.016\text{--}0.022\%$ at $N=4$, $+0.0026\text{--}0.0051\%$ at $N=6$) is **completely explained** (with no grid error) by: (i) exact $\mathcal{O}(\alpha_s^2)$ light-to-heavy matching ($A_{Qg}^{(2)}, A_{Qq}^{\mathrm{PS},(2)}$, with $A_{HH}^{(1)} = 0$: $+0.201\text{--}0.204\%$ at $N=2$, $+0.018\text{--}0.022\%$ at $N=4$, $+0.0034\text{--}0.0053\%$ at $N=6$), (ii) 2-loop 4FNS DGLAP evolution ($+0.100\text{--}0.104\%$ at $N=2$), and (iii) CTEQ's standard small-$x$ positivity clipping ($xc^+ \ge 0$ for $x \lesssim 0.015$ where $A_{Qg}^{(2)} \otimes g < 0$: $+0.054\text{--}0.060\%$ at $N=2$, matching the $+0.052\text{--}0.058\%$ total momentum-sum uptick $100.014\% \to 100.072\%$). After subtracting these three physical effects, the residual is only **$+0.0057\text{--}0.0059\%$ at $N=2$** (consistent with $\mathcal{O}(\alpha_s^3)$ NNLO DGLAP evolution) and **$< 0.0002\%$ at $N=4, 6$**. Evaluating `CT18FC` scale stability properly over its post-matching 4FNS knots $Q_c \in [1.334, 4.00\text{ GeV}]$ yields smooth behavior (`N3LO_noAHH` spread $0.0075\%$ at $N=4$ and $0.0008\%$ at $N=6$).

5. **Exact 3-loop Perturbative $c - \bar{c}$ Asymmetry (`arXiv:2512.13508`, erratum caught) and LHCb 13 TeV $Z+c$ Reassessment (`arXiv:2109.08084` + `arXiv:2302.12844`):**
   - We catch a factor-of-3 color-factor comment typo in `arXiv:2512.13508/anc/Nspace.m` (`dabcdabc = 40/9` vs. exact $d_{abc}d^{abc} = 40/3$ in `PAPER.tex`, `OME.f` line 58, and MVV `hep-ph/0403192` $\hat{\gamma}_{qq}^{\mathrm{NS,s,(2)}}(3) = +6.327160$). With the corrected normalization, exact three-loop perturbative odd moments $\langle x^2\rangle_{c^-}^{\mathrm{pert,3L}}$ on `NNPDF40_an3lo_as_01180_mhou` span $+7.27\times 10^{-6}$ ($Q=1.51\text{ GeV}$) to $-1.98\times 10^{-6}$ ($Q=10\text{ GeV}$), **50–340$\times$ smaller** than `CT18FC MBMC(d0)` ($-3.55\times 10^{-4}$), `MCME(d0)` ($-6.67\times 10^{-4}$), and NNPDF `arXiv:2311.00743` ($\sim 10^{-3}$), establishing $c - \bar{c}$ as an essentially background-free probe of nonperturbative charm.
   - Incorporating Gauld et al.'s (`arXiv:2302.12844` Figs. 7a and 10c) MPI shifts ($+1.5\%, +4.5\%, +7.2\%$) and scale + Pythia8/Herwig7 shower/IRC + MPI uncertainties — without double-counting the NNLO $K$-factor on top of NLO+Pythia8 — reduces the LHCb 3-bin correlated tension from $\chi^2/3 = 14.41$ ($3.04\sigma$, $\rho_{\mathrm{sys}}=0$) / $12.96$ ($2.83\sigma$, $\rho_{\mathrm{sys}}=1$) to **$9.17\text{--}11.93/3$ ($2.16\text{--}2.67\sigma$)** across the Pythia8 and midpoint-proxy scenarios (rising to $13.40\text{--}15.44/3$, $2.89\text{--}3.18\sigma$, for Herwig7 alone), and reduces the normalization-free ratio $r_j^c(\text{high/mid})$ pull from $+2.96\sigma$ to **$+2.52\text{--}2.83\sigma$**. In the forward-most bin 3 ($3.50 < y^Z < 4.50$), the pull drops from $+3.40\sigma$ to **$+2.81\sigma$** (`Gauld NLO+Py8 w/ MPI`) and **$+2.94\sigma$** (`LHCb NLO+Py8 + MPI`), while **remaining above $3\sigma$ at $+3.15\sigma$** under the **Pythia8/Herwig7 midpoint (w/ MPI) proxy for NNLO+MPI** (and $+3.49\sigma$ under `Gauld NLO+Hw7 w/ MPI` alone). Because LHCb's experimental jet-flavour tag is IRC-unsafe (`arXiv:2302.12844` App. A), no fixed-order massless NNLO calculation exists for the published bins, and MPI modelling carries $>50\%$ theoretical uncertainty (`arXiv:2302.12844` App. B).

### Overall Quantitative Conclusion on PC-001499

Once exact three-loop single-mass heavy-quark OME matching (`arXiv:2510.02175`), exact two-loop NNLL $A_{HH}$ Sudakov resummation (`hep-ph/0501257`, `arXiv:2612.38700`), matching-scale invariance ($Q_c$), and NLO+PS/MPI/IRC systematics on LHCb $Z+c$ (`arXiv:2302.12844`) are rigorously accounted for — **using strictly native NNPDF4.0 Monte Carlo uncertainties without any ad hoc tolerance rescaling** — the evidence budget for nonperturbative charm splits sharply by observable and PDF-uncertainty methodology:

1. **Total 3FNS charm momentum fraction $\langle x\rangle_{c^+}^{\mathrm{3FNS}}$ ($N = 2$):** **Not statistically required at $3\sigma$ in any ensemble.** On `NNPDF40_an3lo_as_01180_mhou` ($Q_c = m_c = 1.51\text{ GeV}$, $\overline{\text{MS}}$ factorization, pole mass), $\langle x\rangle_{c^+}^{\mathrm{3FNS}} = +0.6683 \pm 0.2933_{\mathrm{pdf}} \pm 0.3203_{\mathrm{2L\to 3L}} \pm 0.0542_{\mathrm{Sud}}\%$ (**$+1.53\sigma$**; EKO3 $+0.6769\%$, $+1.61\sigma$; `nnlo_mhou` $+1.22\sigma$; `an3lo` $+1.50\sigma$), accompanied by an irreducible $\pm 0.25\text{--}0.35\%$ $\mathcal{O}(\alpha_s^4)$ $Q_c$-scale drift. Likewise, `CT18FC` (`arXiv:2211.01387`, pre-matching 3FNS at $Q_0 = 1.27\text{ GeV}$) gives $0.41\text{--}0.61\%$ best fits consistent with zero within CT18 tolerance ($\Delta\chi^2 = 10$ and $30$, upper bound $\lesssim 1.3\%$ at $\Delta\chi^2 = 30$).
2. **Large-$x$ valence-region observables ($x \gtrsim 0.2$) in native `NNPDF40` ensembles:** **Exceed $3\sigma$ in key $A_{HH}$-independent 4FNS and $N=3$ observables, while falling below $3\sigma$ in high-$N$ 3FNS moments ($N \ge 4$) and 5-point correlated 4FNS $\chi^2$.** Specifically, because the direct $x$-space 4FNS null test ($H_0: c_{\mathrm{3FNS}}^+ \equiv 0$) is **strictly independent of $A_{HH}$**, restoring $A_{HH}$ Sudakov terms cannot reduce it: for `NNPDF40` `nnlo_mhou`, `an3lo`, and `an3lo_mhou`, the **integrated large-$x$ 4FNS excess** $\int_{0.20}^{0.70}(xc_4^+ - xc_{\mathrm{pert}}^{\mathrm{3L}})\,dx = +0.625\text{--}0.643\%$ reaches **$3.66\text{--}3.93\sigma$** ($2.96\sigma$ for baseline `nnlo`), the **pointwise 4FNS peak pull** reaches **$3.51\text{--}3.71\sigma$** ($2.65\sigma$ for baseline `nnlo`), and the 7-point 4FNS $\chi^2/7$ reaches **$3.08\sigma$** on `nnlo_mhou` ($2.40\sigma$ on `an3lo_mhou`), while the 5-point correlated $\chi^2/5$ sits at **$2.48\text{--}2.80\sigma$** ($1.57\sigma$ for baseline `nnlo`). In the 3FNS Mellin moments, restoring `dSud` leaves the **$N=3$ pull at $3.00\text{--}3.06\sigma$** across all three modern NNPDF4.0 ensembles, while reducing **$N \ge 4$ pulls below $3\sigma$** ($2.66\text{--}2.71\sigma$ at $N=4$, $2.25\text{--}2.31\sigma$ at $N=5$, $1.94\text{--}2.02\sigma$ at $N=6$).
3. **LHCb 13 TeV $Z+c$ and global-fit methodological dispute:** On LHCb $Z+c$, restoring Gauld et al.'s MPI/shower/scale systematics brings 3-bin correlated $\chi^2/3$ ($2.16\text{--}2.67\sigma$ for Py8 and the Py8/Hw7 midpoint proxy) and $r_j^c(\text{hi/mid})$ ($2.52\text{--}2.83\sigma$) below $3\sigma$, while bin 3 remains at **$+3.15\sigma$** under the Py8/Hw7 midpoint proxy (and $+3.49\sigma$ for Herwig7 alone, vs. $+2.81\text{--}2.94\sigma$ for Pythia8). Meanwhile, unlike native NNPDF4.0 uncertainties (`arXiv:2109.02653` Sec. 5.3), Hessian global fits with tolerance (`CT18FC` `arXiv:2211.01387`, MSHT stress test `arXiv:2407.07944`) and alternative replica-sampling audits (`arXiv:2205.10444`) yield wider PDF uncertainties consistent with zero nonperturbative charm.

**Bottom line:** Exact three-loop matching and two-loop NNLL $A_{HH}$ Sudakov resummation **do not eliminate** the $>3\sigma$ large-$x$ charm excess present within native `NNPDF40` ensembles ($3.66\text{--}3.93\sigma$ integrated 4FNS excess, $3.51\text{--}3.71\sigma$ 4FNS peak pull, $3.00\text{--}3.06\sigma$ $N=3$ 3FNS pull) or the $+3.15\sigma$ LHCb bin-3 pull under the Pythia8/Herwig7 midpoint proxy; rather, they prove that (i) the **total 3FNS momentum fraction $\langle x\rangle_{c^+}^{\mathrm{3FNS}}$** ($0.51\text{--}0.67\%$ in NNPDF4.0, $1.22\text{--}1.53\sigma$; $0.41\text{--}0.61\%$ in CT18FC) is **not established above $\sim 1.6\sigma$** and is limited by an irreducible $\pm 0.25\text{--}0.35\%$ $\mathcal{O}(\alpha_s^4)$ $Q_c$-scale uncertainty, (ii) large-$x$ high-moment ($N \ge 4$) 3FNS extractions carry an omitted Sudakov uncertainty up to $17\times$ larger than `EKO`'s 2L-vs-3L MHOU and require a harder 3FNS peak ($x_{\mathrm{pk}} \approx 0.42$) than `no_ahh`/BHPS ($x_{\mathrm{pk}} \approx 0.31$), and (iii) definitively establishing or ruling out nonperturbative charm at large $x$ remains **open**, hinging on resolving the global PDF uncertainty methodology dispute (`arXiv:2109.02653` vs. `arXiv:2211.01387`, `arXiv:2205.10444`, `arXiv:2407.07944`) and obtaining IRC-safe, MPI-controlled forward $Z+c$ and EIC charm-tagged DIS data.

---

## Claim

**`improvement of the published record`**

This contribution does not claim a `full solution` to PC-001499 because settling the experimental existence and exact momentum fraction of nonperturbative charm requires (i) future IRC-safe, MPI-controlled Run-3 LHCb $Z+c$ / SMOG2 and EIC charm-tagged $F_2^c, xF_3^c$ measurements, (ii) resolving the methodological uncertainty disagreement between neural-network Monte Carlo fits (`arXiv:2109.02653`) and tolerance-based Hessian global fits (`arXiv:2211.01387`, `arXiv:2407.07944`) alongside exact three-loop DIS coefficient functions (`arXiv:2509.16124`, `arXiv:2606.25498`), and (iii) computing the still-uncomputed non-Sudakov regular/constant piece of space-like $A_{HH}^{(2)}$ (`arXiv:2601.02916`). Rather, we substantially **improve and correct the published 2022–2026 record** by:
1. Performing the first exact complete three-loop (`arXiv:2510.02175`) VFNS $\to$ 3FNS re-evaluation across all eight modern LHAPDF6 PDF ensembles, replacing the pre-2024 approximate matching MHOUs in `arXiv:2208.08372` and `arXiv:2402.18635`;
2. Discovering and quantifying the omitted $\mathcal{O}(a_s^2)$ heavy-to-heavy Sudakov uncertainty, `BACKWARD_EXACT` spurious pole catastrophe, and `EKO` $Q_c$-scale non-invariance, and deriving exact RGE-consistent and NNLL-resummed remedies;
3. Formulating the exact $A_{HH}$-independent 4FNS null-hypothesis test and forward-matched regularized 3FNS reconstruction that cleanly separates the existence test from the unknown space-like $A_{HH}^{(2)}$ regular constant and $u=1/2$ pole-mass IR renormalon — showing transparently which observables remain $>3\sigma$ ($3.5\text{--}3.9\sigma$ 4FNS large-$x$ excess, $3.00\text{--}3.06\sigma$ $N=3$ moment) and which drop below $3\sigma$ ($N=2$ and $N \ge 4$ 3FNS moments, 5-point 4FNS $\chi^2$);
4. Catching a concrete factor-of-3 comment typo in `arXiv:2512.13508/anc/Nspace.m` ($d_{abc}d^{abc} = 40/9$ vs. exact $40/3$) and quantitatively accounting for the `CT18FC` threshold step between $Q = 1.27$ and $1.334159\text{ GeV}$ via exact $\mathcal{O}(\alpha_s^2)$ matching + DGLAP evolution + small-$x$ positivity clipping; and
5. Providing a correlated statistical reassessment of LHCb 13 TeV $Z+c$ data integrating Gauld et al.'s NLO+PS/MPI/shower systematics without double-counting the NNLO $K$-factor, explicitly labeling the Pythia8/Herwig7 midpoint as a proxy for NNLO+MPI.

---

## Which open part

PC-001499 asks two coupled open questions (posed in Snowmass 2021 `arXiv:2209.14872` Sec. VI.4.2, claimed at $\sim 2.5\text{--}3\sigma$ by NNPDF4.0 `arXiv:2208.08372` / `arXiv:2402.18635`, and restated as open by CT18FC `arXiv:2211.01387` and MSHT `arXiv:2407.07944`):
1. **Do current scattering and forward charm data require a nonperturbative charm component at $x \gtrsim 0.1$ once perturbative heavy-quark matching and its uncertainties are properly accounted for?**
2. **If so, what is its momentum fraction $\langle x\rangle_{c^+}$ in a specified factorization scheme and scale?**

Within this open problem, our work directly resolves five concrete theoretical and quantitative gaps left open in the 2022–2026 literature:
- **Gap 1 (Pre-2024 approximate 3-loop matching):** Both `arXiv:2208.08372` (NNPDF4.0 Nature) and `arXiv:2402.18635` (NNPDF4.0 aN3LO, submitted two days before exact $A_{Qg}^{(3)}$ in `arXiv:2403.00513`) used approximate pre-2024 $A_{Qg}^{(3)}$ matching conditions and did not tabulate updated 3FNS momentum fractions; `MSHT20an3lo` (`arXiv:2207.04739`) fitted an effective nuisance parameter $a_{Hg}^{(3)}$ to data prior to the exact calculation.
- **Gap 2 (Omitted large-$x$ $A_{HH}$ Sudakov corrections and scheme mismatch):** Every published NNPDF 3FNS extraction (`arXiv:2208.08372`, `arXiv:2311.00743`, `arXiv:2402.18635`) relied on `EKO`'s truncation $A_{HH}^{(2)} = A_{HH}^{(3)} = 0$, leaving its large-$x$ MHOU blind to the dominant two-loop Sudakov logarithms while creating an unacknowledged $\mathcal{O}(\alpha_s)$ matching mismatch against `CT18FC` (which omits $A_{HH}^{(1)}$ at threshold).
- **Gap 3 (Unchecked $Q_c$ matching-scale invariance and `CT18FC` threshold-grid convention):** No prior study audited whether the extracted scale-independent 3FNS charm distribution is invariant under varying the matching scale $Q_c \in [m_c, m_b]$, nor quantitatively verified `CT18FC`'s pre-matching $Q = m_c$ boundary-knot + small-$x$ positivity-clipping convention.
- **Gap 4 (Perturbative three-loop $c-\bar{c}$ background):** Behring et al. (`arXiv:2512.13508`) computed $A_{Qq}^{(3),\mathrm{PS,s}}$ in December 2025, but its exact Mellin-moment size relative to `CT18FC` meson-baryon models and NNPDF valence charm (`arXiv:2311.00743`) had not been quantified (and `anc/Nspace.m` carried a factor-of-3 header error).
- **Gap 5 (Quantitative LHCb $Z+c$ significance after NLO+PS/MPI/shower systematics):** Gauld et al. (`arXiv:2302.12844`) demonstrated large NNLO, MPI, and IRC-unsafety effects on LHCb $R_j^c$ (`arXiv:2109.08084`) but explicitly refrained from computing the resulting correlated $\chi^2$ and residual significance.

---

## Derivation

### Strict Separation of Mathematically Exact vs. Unknown / Bracketed Ingredients

To avoid overclaiming, we strictly separate every equation used in this study into two categories:

- **Category I — Mathematically exact published results (verified numerically to $10^{-14}\text{--}10^{-8}$ in `verify.py`):**
  1. All eight single-mass unpolarized 1-, 2-, and 3-loop OMEs ($A_{Qg}, A_{Qq}^{\mathrm{PS}}, A_{gg,Q}, A_{gq,Q}, A_{qg,Q}, A_{qq,Q}^{\mathrm{NS},\pm}, A_{qq,Q}^{\mathrm{PS}}$) with exact $\ln^k(m_Q^2/Q^2)$ dependence from Ablinger et al. (`arXiv:2510.02175` `libome`).
  2. Exact 1-loop heavy-quark-initiated space-like OMEs $A_{HH}^{(1)}(N, L)$ and $A_{gH}^{(1)}(N, L)$ from Ball et al. (`arXiv:1510.00009`, `arXiv:1510.02491`).
  3. Exact 1-loop and 2-loop massless $n_f = 4$ DGLAP splitting matrices $\mathbf{P}^{(0,4)}(N)$, $\mathbf{P}^{(1,4)}(N)$ (Moch, Vermaseren, & Vogt `hep-ph/0403192`, `hep-ph/0404111`) and the **exact RGE-mandated $\mathcal{O}(a_s^2)$ logarithmic terms** $\Delta \mathbf{A}_{\cdot H}^{(2)}(N, L)$ derived below.
  4. Exact 2-loop NNLL Sudakov exponent $G_2(N)$ of space-like $A_{HH}(N, L=0)$ (`hep-ph/0501257` Eq. (3.18) + eikonal heavy-quark pair cut) and exact 2-loop time-like heavy-quark fragmentation functions $d_{Q\to Q}^{(2)}(z, L)$, $d_{Q\to\bar{Q}}^{(2)}(z, L)$ (`hep-ph/0404143`, `arXiv:2612.38700`).
  5. Exact 3-loop perturbative $c-\bar{c}$ OME $A_{Qq}^{(3),\mathrm{PS,s}}(N)$ (`arXiv:2512.13508`, with exact color factor $d_{abc}d^{abc} = 40/3$).

- **Category II — Currently unknown / nonperturbatively ambiguous pieces (bracketed explicitly, never claimed exact):**
  1. The **non-Sudakov regular and constant $\mathcal{O}(a_s^2)$ part** of space-like $A_{HH}^{(2)}(N, L=0)$ and $A_{gH}^{(2)}(N, L=0)$ (still forthcoming in the literature per Kudashkin `arXiv:2601.02916`). We bracket this explicitly via: (a) the exact 2-loop time-like reciprocity benchmark `TL_Exp` ($G_2^{\mathrm{TL}}(N)$ including exact $d_{Q\to Q}^{(2)} + d_{Q\to\bar{Q}}^{(2)}$ regular and constant pieces), and (b) the spread between `ExpNLL` and `NNLL` (`dSud`).
  2. The **leading $u = 1/2$ pole-mass IR renormalon ambiguity** in on-shell heavy-quark matching at large $N$ (`hep-ph/0501257`, $\delta\Lambda \sim \mathcal{O}(N \Lambda_{\mathrm{QCD}}/m_c)$ becoming $\mathcal{O}(1)$ near $N \sim m_c/\Lambda_{\mathrm{QCD}} \approx 5$). We bracket this via the pole-to-$\overline{\text{MS}}$ mass-scheme shift `MSbNNLL` at $\mu = m_c$ ($\delta\ln A_{HH} = -8 C_F a_s^2\,\partial A_{HH}^{(1)}/\partial L$), and we completely bypass both Category II uncertainties for the existence question via the exact $A_{HH}$-independent 4FNS null test.

### 1. Exact Three-Loop Singlet VFNS Matching Conventions

In the flavor-singlet basis $\mathbf{v}(N, Q) = \big(\Sigma_3(N, Q),\, G(N, Q),\, H^+(N, Q)\big)^T$, where $\Sigma_3 = \sum_{q=u,d,s}(q+\bar{q})$, $G = g$, and $H^+ = c + \bar{c}$, the forward matching relation from the 3FNS ($n_f = 3$) to the 4FNS ($n_f + 1 = 4$) at matching scale $Q_c$ reads:
$$\mathbf{v}^{(4)}(N, Q_c) = \mathbf{A}(N, Q_c, m_c)\,\mathbf{v}^{(3)}(N, Q_c), \qquad \mathbf{A} = \mathbf{I} + \sum_{k=1}^{3} a_s^k\,\mathbf{A}^{(k)}(N, L_M),$$
with $a_s \equiv \alpha_s^{(4)}(Q_c^2)/(4\pi)$, $L_M \equiv \ln(m_c^2/Q_c^2) = -L$, and
$$\mathbf{A}^{(k)} = \begin{pmatrix} A_{qq,Q}^{\mathrm{NS},+,(k)} + A_{qq,Q}^{\mathrm{PS},(k)} & A_{qg,Q}^{(k)} & A_{qH}^{(k)} \\ A_{gq,Q}^{(k)} & A_{gg,Q}^{(k)} & A_{gH}^{(k)} \\ A_{Qq}^{\mathrm{PS},(k)} & A_{Qg}^{(k)} & A_{HH}^{(k)} \end{pmatrix}.$$
Exact momentum conservation at $N=2$ requires every column of $\mathbf{A}^{(k)}$ ($k \ge 1$) to sum to zero. At $Q_c = m_c$ ($L_M = 0$, $n_f = 3$), exact integration of `libome` gives for row 3 (charm) and column 3:
- Order 1: $A_{Hq}^{(1)}(2) = 0$, $A_{Hg}^{(1)}(2) = 0$, $A_{HH}^{(1)}(2) = -5.037037 = -A_{gH}^{(1)}(2)$.
- Order 2: $A_{Hq}^{(2)}(2) = -2.666667$, $A_{Hg}^{(2)}(2) = +9.960905$ (generating the small positive perturbative NNLO threshold charm).
- Order 3: $A_{Hq}^{(3)}(2) = +15.680877$, $A_{Hg}^{(3)}(2) = +362.184722$ (a large positive 3-loop gluonic threshold jump, $a_s^3 A_{Hg}^{(3)}(2) \cdot M_2(G) \approx +0.30\%$, which explains the universal $-0.32\%$ to $-0.36\%$ downward shift in $\langle x\rangle_{c^+}^{\mathrm{3FNS}}$ from NNLO to N$^3$LO).

The `EKO` backward matching operator uses either the truncated series (`BACKWARD_EXPANDED`, default in `NNPDF40_nnlo_mhou`/`an3lo`/`an3lo_mhou`):
$$\mathbf{B}_{\mathrm{EKO3}} = \mathbf{I} - a_s \mathbf{A}^{(1)} + a_s^2\big(-\mathbf{A}^{(2)} + (\mathbf{A}^{(1)})^2\big) + a_s^3\big(-\mathbf{A}^{(3)} + \mathbf{A}^{(1)}\mathbf{A}^{(2)} + \mathbf{A}^{(2)}\mathbf{A}^{(1)} - (\mathbf{A}^{(1)})^3\big),$$
or the matrix inverse (`BACKWARD_EXACT`): $\mathbf{B}_{\mathrm{ex}} = \big(\mathbf{I} + \sum_{k=1}^{3} a_s^k \mathbf{A}^{(k)}\big)^{-1}$, in both cases setting column 3 to zero at $k = 2, 3$.

### 2. Exact Two-Loop NNLL Sudakov Exponent of Space-Like $A_{HH}(N, L=0)$ and Proof of Spurious Pole

From Ball et al. (`arXiv:1510.00009`), the exact 1-loop heavy-to-heavy OME at $L = 0$ is:
$$A_{HH}^{(1)}(N, 0) = -C_F\left[ \frac{2\big(2 + 5N + N^2 - 6N^3 - 2N^4 - 2N(-1 - 2N + N^3)S_1\big)}{N^2(1+N)^2} + 4\big(S_1^2 + S_2\big) \right],$$
where $S_k \equiv S_k(N-1)$. As $N \to \infty$ ($L_N \equiv \ln N + \gamma_E$),
$$A_{HH}^{(1)}(N, 0) = -4 C_F L_N^2 + 4 C_F L_N + C_F(4 - 4\zeta_2) + \mathcal{O}(1/N).$$
Because $A_{HH}^{(1)}(N, 0)$ grows as $-4 C_F \ln^2 N$, at $m_c = 1.51\text{ GeV}$ ($a_s = 0.02755$) the fixed-order 1-loop factor $1 + a_s A_{HH}^{(1)}(N, 0)$ vanishes at $N \approx 11.4$ (and at $N \approx 9.8$ for $m_c = 1.27\text{ GeV}$, $a_s = 0.03049$). Hence `BACKWARD_EXACT` develops an unphysical pole on the real Mellin axis, destroying moment positivity and Hausdorff monotonicity ($M_{10} > M_9$, $M_{12} < 0$).

By soft-collinear factorization and space-like/time-like reciprocity in the threshold limit $z \to 1$ (`hep-ph/0501257`, `hep-ph/0404143`, `arXiv:2612.38700`), all leading, next-to-leading, and next-to-next-to-leading logarithms of $N$ exponentiate identically in the space-like OME $A_{HH}(N, 0)$ and the time-like fragmentation function $d_{Q\to Q}(N, 0)$:
$$\ln A_{HH}(N, 0) = a_s A_{HH}^{(1)}(N, 0) + a_s^2 G_2(N) + \mathcal{O}(a_s^2 N^0, a_s^3),$$
where $G_2(N) = c_{23} S_1^3 + c_{22} S_1^2 + c_{21} S_1$ (using $S_1 \equiv S_1(N-1)$ so $G_2(1) = 0$ preserves heavy-quark number identically) with exact analytical coefficients (`hep-ph/0501257` Eq. (3.18) with $n_l = 3$ light flavors, plus the exact $\mathcal{O}(C_F T_R)$ eikonal heavy-quark loop cut $-\frac{224}{27} C_F T_R S_1$):
$$c_{23} = 16 C_F\left(-\frac{11}{18} C_A + \frac{n_l}{9}\right) = -32.000000,$$
$$c_{22} = 16 C_F\left[\left(-\frac{17}{18} + \frac{\pi^2}{12}\right) C_A + \frac{n_l}{9}\right] = -0.695443,$$
$$c_{21} = 16 C_F\left[\left(-\frac{55}{108} + \frac{9}{4}\zeta_3 - \frac{7\pi^2}{18}\right) C_A + \left(-\frac{1}{54} + \frac{\pi^2}{18}\right) n_l\right] - 4 C_F T_R \frac{56}{27} = -76.764008.$$
Expanding the Mellin transform of the distributional part of `heavy2heavy.m` (`arXiv:2612.38700`) via the exact generating identity $\int_0^1 (z^{N-1}-1)\frac{\ln^m(1-z)}{1-z}\,dz = m!\,[\epsilon^{m+1}]\big(\exp(-\epsilon L_N + \frac{1}{2}\epsilon^2\zeta_2 - \frac{1}{3}\epsilon^3\zeta_3 + \dots) - 1\big)$ and subtracting $\frac{1}{2}[A_{HH}^{(1),\mathrm{as}}(L_N)]^2$, we verify that:
- The $L_N^4$ term cancels identically to **`0.00e+00`** (exact non-Abelian exponentiation), and
- The $L_N^3, L_N^2, L_N^1$ coefficients match $(c_{23}, c_{22}, c_{21})$ to **`7.11e-15`, `1.07e-14`, `7.11e-14`**.

To preserve exact $N=2$ momentum conservation in the resummed forward matching matrix $\mathbf{F}^{\mathrm{res}}$, we set $F_{HH}(N) = \exp\!\big(a_s A_{HH}^{(1)}(N,0) + a_s^2 G_2(N)\big)$ and $F_{gH}(N) = \big(1 - F_{HH}(N)\big)\frac{A_{gH}^{(1)}(N,0)}{-A_{HH}^{(1)}(N,0)}$, which reduces exactly to $a_s A_{gH}^{(1)}$ at $\mathcal{O}(a_s)$ and satisfies $F_{HH}(2) + F_{gH}(2) \equiv 1$ to all orders. Because $G_2(N)$ is large and negative, backward inversion $[A_{HH}^{\mathrm{NNLL}}]^{-1} \sim \exp(+32 a_s^2 \ln^3 N)$ grows faster than any polynomial in $N$, rendering direct Bromwich inversion on spline-interpolated 4FNS PDFs mathematically ill-posed; conversely, **forward matching** $M^{\mathrm{4FNS}}(N) = A_{HH}^{\mathrm{NNLL}}(N)\,M^{\mathrm{3FNS}}(N)$ is super-exponentially damped along the Bromwich contour $N = 2 + it$ (tail $< 4\times 10^{-8}$ at $t = 50$).

### 3. Exact $A_{HH}$-Independent 4FNS Null-Hypothesis Test ($H_0$) and Uncertainty Prescription

Under the null hypothesis of purely perturbative charm, $H^{+(3)}(x) \equiv 0$, column 3 of $\mathbf{A}$ multiplies zero and drops out identically:
$$x c_{\mathrm{pert}}^{+(4)}(x, Q_c) = \int_x^1 dz\,\Big[A_{Qg}^{\mathrm{3L}}(z; a_s, L_M, n_f)\,\frac{x}{z} g^{(3)}\!\left(\frac{x}{z}, Q_c\right) + A_{Qq}^{\mathrm{PS,3L}}(z; a_s, L_M, n_f)\,\frac{x}{z}\Sigma_3^{(3)}\!\left(\frac{x}{z}, Q_c\right)\Big].$$
Evaluating this exact direct $x$-space integral across all 100 replicas $r = 1,\dots,100$ of a fitted-charm ensemble yields the residual $\Delta_r(x) = x c_r^{+(4)}(x, Q_c) - x c_{\mathrm{pert},r}^{+(4)}(x, Q_c)$ and the exact 2-loop-to-3-loop matching shift vector $m(x) = x c_{\mathrm{pert},0}^{\mathrm{3L}}(x) - x c_{\mathrm{pert},0}^{\mathrm{2L}}(x)$, from which the correlated test statistic
$$\chi^2_{H_0} = \bar{\boldsymbol{\Delta}}^T \big(\mathbf{C}_{\mathrm{pdf}} + \mathbf{m}\mathbf{m}^T\big)^{-1} \bar{\boldsymbol{\Delta}}$$
tests $H_0$ with **zero dependence on $A_{HH}$**, zero Bromwich oscillation, and exact rank-1 MHOU correlation, using NNPDF4.0's native Monte Carlo replica covariance $\mathbf{C}_{\mathrm{pdf}}$.

**Uncertainty-prescription note (NNPDF MC vs. Hessian tolerance):** As explicitly stated in `arXiv:2109.02653` (Sec. 5.3), tolerance inflation ($T^2 = \Delta\chi^2 > 1$) is a prescription for fixed-parametrization Hessian global fits (`CT18`, `MSHT20`) intended to make their uncertainties directly comparable to NNPDF's neural-network Monte Carlo replica ensemble. Accordingly, we **do not** apply any extra $T^2$ rescaling factor to NNPDF4.0's covariance $\mathbf{C}_{\mathrm{pdf}}$ or replica standard deviations. Instead, we report native NNPDF4.0 pulls faithfully and compare them directly against `CT18FC`'s published $\Delta\chi^2 = 10$ and $\Delta\chi^2 = 30$ intervals (`arXiv:2211.01387` Eq. `(FC-moments)`) and the methodological stress tests of `arXiv:2205.10444` and `arXiv:2407.07944`.

### 4. Exact Two-Loop RGE Derivation of $\Delta \mathbf{A}_{\cdot H}^{(2)}(N, L)$ and `CT18FC` Threshold Decomposition

Differentiating $\mathbf{v}^{(4)}(N, Q) = \mathbf{A}(N, Q, m_c)\,\mathbf{v}^{(3)}(N, Q)$ with respect to $L = \ln(Q^2/m_c^2)$ and using that $H^{+(3)}(N)$ is $Q$-independent ($\frac{d}{dL} H^{+(3)} = 0$) while $\mathbf{v}^{(4)}$ satisfies 4FNS DGLAP evolution $\frac{d\mathbf{v}^{(4)}}{dL} = \big(a_s \mathbf{P}^{(0,4)} + a_s^2 \mathbf{P}^{(1,4)} + \dots\big)\mathbf{v}^{(4)}$ with $\frac{da_s}{dL} = -\beta_0^{(4)} a_s^2 - \beta_1^{(4)} a_s^3 - \dots$ ($\beta_0^{(4)} = 25/3$), the heavy-quark column $\mathbf{A}_{\cdot H}(N, L) = (A_{qH}, A_{gH}, A_{HH})^T$ obeys:
$$\frac{\partial \mathbf{A}_{\cdot H}^{(1)}}{\partial L} = \mathbf{P}^{(0,4)} \mathbf{e}_H, \qquad \frac{\partial \mathbf{A}_{\cdot H}^{(2)}}{\partial L} = \beta_0^{(4)} \mathbf{A}_{\cdot H}^{(1)}(L) + \mathbf{P}^{(0,4)} \mathbf{A}_{\cdot H}^{(1)}(L) + \mathbf{P}^{(1,4)} \mathbf{e}_H,$$
where $\mathbf{e}_H = (0, 0, 1)^T$. Integrating from $L = 0$ to $L$ yields the **exact** $\mathcal{O}(a_s^2)$ logarithmic piece omitted by `EKO`:
$$\Delta \mathbf{A}_{\cdot H}^{(2)}(N, L) = L\Big[\beta_0^{(4)}\mathbf{A}_{\cdot H}^{(1)}(0) + \mathbf{P}^{(0,4)}\mathbf{A}_{\cdot H}^{(1)}(0) + \mathbf{P}^{(1,4)}\mathbf{e}_H\Big] + \frac{1}{2} L^2 \Big[\beta_0^{(4)}\mathbf{P}^{(0,4)} + \big(\mathbf{P}^{(0,4)}\big)^2\Big]\mathbf{e}_H.$$
Because $\mathbf{1}^T \mathbf{P}^{(0,4)}(2) = \mathbf{1}^T \mathbf{P}^{(1,4)}(2) = \mathbf{0}^T$ and $\mathbf{1}^T \mathbf{A}_{\cdot H}^{(1)}(2, 0) = 0$, $\Delta\mathbf{A}_{\cdot H}^{(2)}(2, L)$ conserves momentum identically ($\mathbf{1}^T \Delta\mathbf{A}_{\cdot H}^{(2)}(2, L) = 0$). For our resummed scale-invariant benchmark (`RGE_NNLL`), we evolve the threshold NNLL column $\mathbf{F}_{\cdot H}(N, 0)$ from $Q = m_c$ to $Q_c$ directly via 4th-order Runge-Kutta integration of the exact 2-loop 4FNS matrix ODE $\frac{d\mathbf{F}_{\cdot H}}{dL} = \big(a_s(L)\mathbf{P}^{(0,4)} + a_s(L)^2 \mathbf{P}^{(1,4)}\big)\mathbf{F}_{\cdot H}$.

For `CT18FC` (`m_c = 1.27 GeV`), subgrid 1 stores the pre-matching ($n_f=3$) PDF at its lower knot $Q_0 = 1.27\text{ GeV}$ and the post-matching ($n_f=4$) PDF at $Q_1 = 1.334159\text{ GeV}$ ($\Delta L = \ln(Q_1^2/Q_0^2) = 0.09857$). The change in charm moments between $Q_0$ and $Q_1$ decomposes into:
$$\Delta M_N^{\mathrm{pred}} = \underbrace{\big[(\mathbf{I} + a_s^2(Q_0)\mathbf{A}^{(2)}_{\mathrm{no\,}A_{HH}})\mathbf{v}^{(3)}(Q_0) - \mathbf{v}^{(3)}(Q_0)\big]_{H}}_{\mathcal{O}(a_s^2)\text{ light}\to\text{heavy matching}} + \underbrace{\Delta M_N^{\mathrm{2L\,DGLAP}}(Q_0 \to Q_1)}_{\text{4FNS evolution}} + \underbrace{\int_0^1 x^{N-2}\big(\max(0, x c_{\mathrm{raw}}^{+(4)}(x, Q_1)) - x c_{\mathrm{raw}}^{+(4)}(x, Q_1)\big)\,dx}_{\text{small-}x\text{ positivity clip }(x \lesssim 0.015)},$$
where $x c_{\mathrm{raw}}^{+(4)}(x, Q_1) = x c^{+(3)}(x, Q_0) + \big[A_{Qg}^{(1,2)}(L_M=-\Delta L) \otimes g^{(3)} + A_{Qq}^{\mathrm{PS},(2)}(L_M=-\Delta L) \otimes \Sigma_3^{(3)}\big](x)$ turns negative below $x \approx 0.015$ because $A_{Qg}^{(2)}(z, L_M\approx 0) < 0$ at small $z$.

### 5. Exact Three-Loop Perturbative $c - \bar{c}$ Asymmetry and Normalization Erratum in `arXiv:2512.13508`

From Behring et al. (`arXiv:2512.13508`), the perturbative charm-anticharm asymmetry in the 4FNS starts at $\mathcal{O}(a_s^3)$ for odd integer Mellin moments $N = 3, 5, 7, \dots$ (vanishing at $N = 1$ by charm-number conservation):
$$M_N\big(c - \bar{c}; Q\big) = a_s^3(Q)\left[\frac{1}{2}\hat{\gamma}_{qq}^{\mathrm{NS,s,(2)}}(N)\,\ln\left(\frac{m_c^2}{Q^2}\right) + a_{Qq}^{\mathrm{PS,s,(3)}}(N)\right] M_N\big(\Sigma^-; Q\big),$$
where $\Sigma^- = (u-\bar{u}) + (d-\bar{d}) + (s-\bar{s})$, $\hat{\gamma}_{qq}^{\mathrm{NS,s,(2)}} = \gamma_{qq}^{\mathrm{NS,s,(2)}}(n_f)/n_f$, and $d_{abc}d^{abc} = (N_c^2-1)(N_c^2-4)/N_c = 40/3$ for $N_c = 3$. **Erratum identified:** line 1 of the ancillary file `2512.13508/anc/Nspace.m` states `(* dabcdabc = 40/9 *)` even though the formulas inside `Nspace.m` already divide explicitly by `Nc = 3` (which would falsely reduce all outputs by $3\times$). Cross-checking against `PAPER.tex`, `OME.f` (lines 58, 185, 291, 608: `dabcdabc=40.0D0/3.0D0`), and Moch–Vermaseren–Vogt (`hep-ph/0403192`) confirms $d_{abc}d^{abc} = 40/3$ and $\hat{\gamma}_{qq}^{\mathrm{NS,s,(2)}}(3) = +6.327160$.

---

## Verification

All numerical results in this submission are computed and asserted from embedded primary kernels and LHAPDF6 data slices in `/workspace/submission/PC-001499/verify.py`. Running `cd /tmp && python3 -W error /workspace/submission/PC-001499/verify.py` passes every assertion with zero warnings and exit code 0 in ~1–2 minutes (well under 5 minutes).

### Module 1 — Exact 3-Loop OME Benchmark (`arXiv:2510.02175` `libome`)
- Table 2 (all 28 unpolarized entries at $a_s = 0.1, n_f = 3, L_M = 10, x = 0.1$): max relative error **`4.000e-11`** (assert `< 1e-10`).
- Table 4 (all 24 unpolarized moments $N = 2, 4, 6$ and $3, 5, 7$): max relative error **`3.759e-08`** (assert `< 1e-7`).
- Exact $N=2$ momentum sum rules across $L_M \in \{0, -2, +10\}$ and orders $1, 2, 3$: max $|q\text{-sum} - 1|, |g\text{-sum} - 1| =$ **`1.450e-09`** (assert `< 1e-8`).

### Module 2 — Full 8-Ensemble $N=2$ Audit (All Values in $\%=100\langle x\rangle_{c^+}$)

| PDF Ensemble | $Q_{\text{match}}$ / $m_c$ (GeV) | 4FNS $\langle x\rangle_{c^+}$ | Pub. 3FNS | 3FNS NNLO (exp / ex) | 3FNS N$^3$LO (exp / ex) | $\Delta_{\mathrm{3L-2L}}$ (exp / ex) |
|---|---|---|---|---|---|---|
| `NNPDF40_nnlo_as_01180` | 1.65 / 1.51 | $+0.8702 \pm 0.2310$ | — | $+0.6745$ / $+0.6372$ | $+0.3562$ / $+0.2909$ | $-0.3183$ / $-0.3463$ |
| `NNPDF40_nnlo` (evol. $1.65\to 1.51$) | 1.51 / 1.51 | $+0.7120$ | — | $+0.6601$ / $+0.6368$ | $+0.3306$ / $+0.2722$ | $-0.3295$ / $-0.3647$ |
| `NNPDF40_nnlo_pch_as_01180` | 1.65 / 1.51 | $+0.3389 \pm 0.0050$ | $+0.0000$ | $+0.0529$ / $+0.0127$ | $-0.2678$ / $-0.3343$ | $-0.3206$ / $-0.3470$ |
| `NNPDF40_nnlo_as_01180_mhou` | 1.51 / 1.51 | $+0.8868 \pm 0.2034$ | $+0.8627 \pm 0.2359$ | $+0.8627$ / $+0.8401$ | $+0.5336$ / $+0.4755$ | $-0.3290$ / $-0.3646$ |
| `NNPDF40_an3lo_as_01180` | 1.51 / 1.51 | $+0.9539 \pm 0.2025$ | $+0.6265 \pm 0.2358$ | $+0.9482$ / $+0.9274$ | $+0.6279$ / $+0.5718$ | $-0.3203$ / $-0.3556$ |
| `NNPDF40_an3lo_as_01180_mhou` | 1.51 / 1.51 | $+0.9963 \pm 0.2336$ | $+0.6749 \pm 0.2718$ | $+0.9971$ / $+0.9765$ | $+0.6769$ / $+0.6208$ | $-0.3203$ / $-0.3557$ |
| `MSHT20nnlo_as118` | 1.40 / 1.40 | $+0.1789 \pm 0.0091$ | $0$ | — / $-0.0037 \pm 0.0001$ | $-0.3570$ / $-0.4305$ | — |
| `MSHT20an3lo_as118` | 1.40 / 1.40 | $+0.6225 \pm 0.0314$ | $0$ | — / $+0.5426 \pm 0.0288$ | $+0.2020$ / $+0.1332 \pm 0.0254$ | — |
| `CT18FC BHPS3(d0)` *(from 1st 4FNS knot)* | 1.334 / 1.27 | $+0.8436$ | $+0.4748$ *(at 1.27)* | $+0.5449$ *(no-$A_{HH}$)* | $+0.1332$ *(no-$A_{HH}$)* / $+0.1578$ *(RGE)* | — |
| `CT18FC BHPS3(d10)` *(from 1st 4FNS knot)* | 1.334 / 1.27 | $+1.3549$ | $+0.9939$ *(at 1.27)* | $+1.0634$ *(no-$A_{HH}$)* | $+0.6528$ *(no-$A_{HH}$)* / $+0.7735$ *(RGE)* | — |
| `CT18FC MBMC(d0)` *(from 1st 4FNS knot)* | 1.334 / 1.27 | $+0.9329$ | $+0.5660$ *(at 1.27)* | $+0.6360$ *(no-$A_{HH}$)* | $+0.2249$ *(no-$A_{HH}$)* / $+0.2665$ *(RGE)* | — |
| `CT18FC MCME(d0)` *(from 1st 4FNS knot)* | 1.334 / 1.27 | $+0.9720$ | $+0.6060$ *(at 1.27)* | $+0.6761$ *(no-$A_{HH}$)* | $+0.2653$ *(no-$A_{HH}$)* / $+0.3143$ *(RGE)* | — |
| `CT18FC CT18X(d0)` *(from 1st 4FNS knot)* | 1.334 / 1.27 | $+0.7749$ | $+0.4078$ *(at 1.27)* | $+0.4726$ *(no-$A_{HH}$)* | $+0.0588$ *(no-$A_{HH}$)* / $+0.0697$ *(RGE)* | — |

Exact verification benchmarks: `NNPDF40_nnlo_as_01180_mhou` matches its published 3FNS subgrid to all 4 decimals (`+0.8627 ± 0.2359%`); `NNPDF40_nnlo_as_01180` matches Table S1 of `arXiv:2208.08372` (`0.87 ± 0.23%` at $Q=1.65\text{ GeV}$ and `0.62 ± 0.28%` vs. our `+0.6368%` at $Q=1.51\text{ GeV}$); `MSHT20nnlo` closes to $-0.0037\%$; and `CT18FC`'s `NNLO_noAHH` inversion from $Q=1.334159\text{ GeV}$ exceeds its pre-matching $Q=1.27\text{ GeV}$ input by $+0.065\text{--}0.070\%$, matching the $+0.054\text{--}0.060\%$ small-$x$ positivity clip plus $\sim 0.01\%$ 3-loop evolution verified in Module 5.

### Module 3 — Exact 2-Loop Sudakov Verification, EKO Pole Audit, & 100-Replica Mellin Moments (Native NNPDF MC)

- **Distributional verification of $G_2(N)$ vs. `arXiv:2612.38700/heavy2heavy.m`:** $|c_{L_N^4}| = 0.00$, $|\Delta c_{L_N^3}| = 7.11\times 10^{-15}$, $|\Delta c_{L_N^2}| = 1.07\times 10^{-14}$, $|\Delta c_{L_N^1}| = 7.11\times 10^{-14}$ (assert `< 1e-12`).
- **Exact $N=1$ fermion-number conservation** $4\int_0^1 (d_{Q\to Q}^{(2)} - d_{Q\to\bar{Q}}^{(2)})\,dz = -7.969\times 10^{-5}$ ($< 3\times 10^{-7}$ relative vs. $\sim 280$ canceling pieces; assert `< 1e-4`).
- **Time-like reciprocity check:** $G_2^{\mathrm{TL}}(N)$ agrees with $G_2^{\mathrm{Gardi}}(N)$ to $2.48\text{--}6.51\%$ across $N = 2\text{--}40$ ($-102.77$ vs. $-109.46$ at $N=2$; $-543.50$ vs. $-559.84$ at $N=6$; $-2733.92$ vs. $-2801.75$ at $N=40$).
- **EKO `BACKWARD_EXACT` pole breakdown:** `NNPDF40_an3lo_mhou`: $M_8=+0.0402\%$, $M_9=+0.0379\%$, $M_{10}=+0.0455\%$, $M_{12}=-0.0511\%$ (vs. strictly monotone `Exp_NNLL`: $+0.0367, +0.0273, +0.0211, +0.0136\%$); operator pole test at $m_c=1.27\text{ GeV}$ ($\alpha_s=0.3832$, `CT18FC mem0` profile): `EKO_EXACT` $M_{10}=-0.1435\%$ (vs. `Exp_NNLL` $+0.0057\%$).

**Full 100-replica Mellin moment audit on `NNPDF40_an3lo_as_01180_mhou` ($Q_c = m_c = 1.51\text{ GeV}$, native NNPDF MC uncertainties, values in $\%$):**

| $N$ | `EKO2` | `EKO3` | `ExpNLL` | `NNLL` | `TL_Exp` | `MSbNNLL` | `NoAHH` | $\sigma_{\mathrm{EKO3}}$ | $\sigma_{\mathrm{NNLL}}$ | `dEKO23` | `dSud` | $p_{\mathrm{EKO}}$ | $p_{\mathrm{Sud}}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | $+0.9971$ | $+0.6769$ | $+0.6141$ | $+0.6683$ | $+0.6649$ | $+0.6490$ | $+0.5333$ | $0.2718$ | $0.2933$ | $0.3203$ | $0.0542$ | $+1.61\sigma$ | $+1.53\sigma$ |
| 3 | $+0.3746$ | $+0.3571$ | $+0.3340$ | $+0.3962$ | $+0.3945$ | $+0.3787$ | $+0.2549$ | $0.1012$ | $0.1153$ | $0.0175$ | $0.0621$ | $+3.48\sigma$ | **`+3.00\sigma`** |
| 4 | $+0.1768$ | $+0.1796$ | $+0.1633$ | $+0.2113$ | $+0.2100$ | $+0.1997$ | $+0.1108$ | $0.0523$ | $0.0625$ | $0.0028$ | $0.0481$ | $+3.43\sigma$ | $+2.68\sigma$ |
| 5 | $+0.0937$ | $+0.0992$ | $+0.0866$ | $+0.1220$ | $+0.1209$ | $+0.1143$ | $+0.0528$ | $0.0320$ | $0.0397$ | $0.0055$ | $0.0354$ | $+3.06\sigma$ | $+2.28\sigma$ |
| 6 | $+0.0544$ | $+0.0599$ | $+0.0500$ | $+0.0765$ | $+0.0756$ | $+0.0712$ | $+0.0277$ | $0.0220$ | $0.0283$ | $0.0055$ | $0.0265$ | $+2.64\sigma$ | $+1.95\sigma$ |
| 8 | $+0.0226$ | $+0.0268$ | $+0.0206$ | $+0.0367$ | $+0.0360$ | $+0.0337$ | $+0.0096$ | $0.0133$ | $0.0183$ | $0.0042$ | $0.0161$ | $+1.92\sigma$ | $+1.48\sigma$ |
| 10 | $+0.0114$ | $+0.0145$ | $+0.0103$ | $+0.0211$ | $+0.0206$ | $+0.0192$ | $+0.0041$ | $0.0098$ | $0.0144$ | $0.0031$ | $0.0108$ | $+1.40\sigma$ | $+1.16\sigma$ |

Across the other two modern ensembles in `verify.py` (native NNPDF MC uncertainties):
- `NNPDF40_nnlo_as_01180_mhou`: $p_{\mathrm{EKO}} \to p_{\mathrm{Sud}}$ shifts $+1.32 \to +1.22\sigma$ ($N=2$), $+3.57 \to$ **`+3.06\sigma`** ($N=3$), $+3.49 \to +2.71\sigma$ ($N=4$), $+3.15 \to +2.31\sigma$ ($N=5$), $+2.80 \to +2.02\sigma$ ($N=6$).
- `NNPDF40_an3lo_as_01180`: $p_{\mathrm{EKO}} \to p_{\mathrm{Sud}}$ shifts $+1.58 \to +1.50\sigma$ ($N=2$), $+3.53 \to$ **`+3.04\sigma`** ($N=3$), $+3.37 \to +2.66\sigma$ ($N=4$), $+2.99 \to +2.25\sigma$ ($N=5$), $+2.61 \to +1.94\sigma$ ($N=6$).

### Module 4 — Exact $A_{HH}$-Independent 4FNS Null Test ($H_0$) & Forward-Matched 3FNS Reconstruction

| Ensemble ($Q$ GeV) | Peak $H_0$ pull (native NNPDF MC) | 5-pt $\chi^2/5$ ($x=0.2\text{--}0.6$) | 7-pt $\chi^2/7$ ($x=0.15\text{--}0.70$) | $\int_{0.2}^{0.7}(xc_4^+ - xc_{\mathrm{pert}}^{\mathrm{3L}})\,dx$ (%) |
|---|---|---|---|---|
| `NNPDF40_nnlo_as_01180` (1.65) | $+2.65\sigma$ ($x=0.45$) | $8.84/5$ ($p=0.116$, $1.57\sigma$) | — | $+0.573 \pm 0.194_{\mathrm{pdf}} \pm 0.008_{\mathrm{mhou}}$ ($2.96\sigma$) |
| `NNPDF40_nnlo_as_01180_mhou` (1.51) | **`+3.70\sigma`** ($x=0.30$) | $16.68/5$ ($p=5.14\times 10^{-3}$, $2.80\sigma$) | $22.54/7$ ($p=2.05\times 10^{-3}$, **`3.08\sigma`**) | $+0.643 \pm 0.163_{\mathrm{pdf}} \pm 0.009_{\mathrm{mhou}}$ (**`3.93\sigma`**) |
| `NNPDF40_an3lo_as_01180` (1.51) | **`+3.71\sigma`** ($x=0.40$) | $14.43/5$ ($p=1.31\times 10^{-2}$, $2.48\sigma$) | — | $+0.638 \pm 0.174_{\mathrm{pdf}} \pm 0.007_{\mathrm{mhou}}$ (**`3.66\sigma`**) |
| `NNPDF40_an3lo_as_01180_mhou` (1.51) | **`+3.51\sigma`** ($x=0.35$) | $14.80/5$ ($p=1.13\times 10^{-2}$, $2.53\sigma$) | $17.18/7$ ($p=1.63\times 10^{-2}$, $2.40\sigma$) | $+0.625 \pm 0.169_{\mathrm{pdf}} \pm 0.008_{\mathrm{mhou}}$ (**`3.70\sigma`**) |

**Forward-matched 7-point correlated 3FNS fits on `NNPDF40_an3lo_as_01180_mhou` ($H_0$ $\chi^2/7 = 17.18/7$, $2.40\sigma$):**
- `no_ahh`: BHPS $\langle x\rangle_{\mathrm{3F}} = 0.686 \pm 0.187\%$ ($\chi^2/6 = 3.72/6$); free Beta $x_{\mathrm{pk}} = 0.309$, $\langle x\rangle_{\mathrm{3F}} = 0.706\%$, $\text{tr}(0.2) = 0.581\%$ ($\chi^2/4 = 3.62/4$).
- `eko1`: BHPS $0.644 \pm 0.206\%$ ($\chi^2/6 = 7.42/6$); free Beta $x_{\mathrm{pk}} = 0.345$, $\langle x\rangle_{\mathrm{3F}} = 0.616\%$ ($\chi^2/4 = 6.70/4$).
- `exp_nll`: BHPS $0.756 \pm 0.219\%$ ($\chi^2/6 = 5.31/6$); free Beta $x_{\mathrm{pk}} = 0.372$, $\langle x\rangle_{\mathrm{3F}} = 0.806\%$ ($\chi^2/4 = 3.65/4$).
- `exp_nnll`: BHPS $0.703 \pm 0.225\%$ ($\chi^2/6 = 7.41/6$); free Beta $x_{\mathrm{pk}} = 0.419$, $\langle x\rangle_{\mathrm{3F}} = 0.856\%$, $\text{tr}(0.2) = 0.770\%$, $\text{tr}(0.3) = 0.647\%$ ($\chi^2/4 = 4.02/4$).
- `msbar_nnll`: BHPS $0.700 \pm 0.219\%$ ($\chi^2/6 = 6.96/6$); free Beta $x_{\mathrm{pk}} = 0.408$, $\langle x\rangle_{\mathrm{3F}} = 0.831\%$, $\text{tr}(0.2) = 0.742\%$ ($\chi^2/4 = 4.01/4$).

### Module 5 — Matching-Scale ($Q_c \in [m_c, 4.00\text{ GeV}]$) Invariance & `CT18FC` Threshold Matching Audit

- Exact $N=2$ column sum rules of $\mathbf{P}^{(0,4)}$, $\mathbf{P}^{(1,4)}$, and $\Delta \mathbf{A}_{\cdot H}^{(2)}(L)$ verified to `< 1e-13`.
- Spreads $[\max - \min]$ across $Q_c \in [1.51, 4.00\text{ GeV}]$ on `NNPDF40_an3lo_as_01180_mhou`:
  - $N=2$: `EKO3` $+0.6769 \to +0.9262\%$ (`0.2493%`) | `RGE_N3LO` $+0.6208 \to +0.8461\%$ (`0.2253%`) | `RGE_NNLL` $+0.6683 \to +0.9331\%$ (`0.2647%`).
  - $N=4$: `EKO3` $+0.1796 \to +0.1544\%$ (`0.0252%`) | `RGE_N3LO` $+0.1810 \to +0.1795\%$ (`0.0017%`, **`15.3×` collapse**) | `RGE_NNLL` $+0.2113 \to +0.2164\%$ (`0.0050%`).
  - $N=6$: `EKO3` $+0.0599 \to +0.0458\%$ (`0.0141%`) | `RGE_N3LO` $+0.0677 \to +0.0677\%$ (`0.0001%`, **`105.0×` collapse**) | `RGE_NNLL` $+0.0765 \to +0.0765\%$ (`0.0003%`).
- `MSHT20nnlo_as118` ($N=2$, $Q_c \in [1.40, 4.00\text{ GeV}]$): `RGE_N3LO` drifts $-0.4305 \to -0.0601\%$ (`0.3704%`), independently proving that the $N=2$ residual drift is an irreducible $\mathcal{O}(\alpha_s^4)$ perturbative matching effect.
- `CT18FC` over its true post-matching 4FNS knots $Q_c \in [1.334, 4.00\text{ GeV}]$: `N3LO_noAHH` spreads are `0.3222%` ($N=2$), `0.0075%` ($N=4$), and `0.0008%` ($N=6$); `RGE_N3LO` spreads are `0.3601%` ($N=2$), `0.0071%` ($N=4$), and `0.0018%` ($N=6$, $4.3\times$ smaller than `EKO3`).

**Exact quantitative decomposition of the `CT18FC` $Q = 1.270000 \to 1.334159\text{ GeV}$ threshold step (confirming no grid error):**

| `CT18FC` Set | $N$ | Observed step (%) | $\mathcal{O}(a_s^2)$ match (%) | 2-loop DGLAP (%) | Small-$x$ clip (%) | Predicted sum (%) | Residual (%) | $\Delta\langle x\rangle_{\mathrm{tot}}$ (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `BHPS3(d0)` | 2 | $+0.36888$ | $+0.20134$ | $+0.10234$ | $+0.05940$ | $+0.36307$ | $+0.00581$ | $+0.0580$ |
| `BHPS3(d0)` | 4 | $+0.01840$ | $+0.01857$ | $-0.00004$ | $+0.00000$ | $+0.01853$ | $-0.00013$ | — |
| `BHPS3(d0)` | 6 | $+0.00345$ | $+0.00377$ | $-0.00028$ | $+0.00000$ | $+0.00348$ | $-0.00004$ | — |
| `MBMC(d0)` | 2 | $+0.36696$ | $+0.20083$ | $+0.10095$ | $+0.05943$ | $+0.36121$ | $+0.00575$ | $+0.0581$ |
| `MBMC(d0)` | 4 | $+0.01734$ | $+0.01819$ | $-0.00070$ | $+0.00000$ | $+0.01750$ | $-0.00016$ | — |
| `MBMC(d0)` | 6 | $+0.00299$ | $+0.00359$ | $-0.00055$ | $+0.00000$ | $+0.00304$ | $-0.00005$ | — |
| `MCME(d0)` | 2 | $+0.36620$ | $+0.20052$ | $+0.10033$ | $+0.05961$ | $+0.36046$ | $+0.00573$ | $+0.0583$ |
| `MCME(d0)` | 4 | $+0.01624$ | $+0.01773$ | $-0.00130$ | $+0.00000$ | $+0.01643$ | $-0.00019$ | — |
| `MCME(d0)` | 6 | $+0.00255$ | $+0.00336$ | $-0.00076$ | $+0.00000$ | $+0.00260$ | $-0.00006$ | — |
| `CT18X(d0)` | 2 | $+0.36710$ | $+0.20361$ | $+0.10372$ | $+0.05391$ | $+0.36123$ | $+0.00587$ | $+0.0524$ |
| `CT18X(d0)` | 4 | $+0.02172$ | $+0.02150$ | $+0.00036$ | $+0.00000$ | $+0.02186$ | $-0.00014$ | — |
| `CT18X(d0)` | 6 | $+0.00510$ | $+0.00533$ | $-0.00019$ | $+0.00000$ | $+0.00514$ | $-0.00004$ | — |

All assertions pass: $|\text{residual}| < 0.010\%$ at $N=2$ (the tiny $\mathcal{O}(\alpha_s^3)$ NNLO evolution piece) and $< 0.0003\%$ at $N=4, 6$.

### Module 6 — Exact 3-Loop Perturbative $c - \bar{c}$ Asymmetry (`arXiv:2512.13508`, $d_{abc}d^{abc} = 40/3$)
- Exact coefficients: $N=3$: $\hat{\gamma}_{qq}^{\mathrm{NS,s,(2)}} = +6.327160$, $a_{Qq}^{\mathrm{PS,s,(3)}} = +2.821614$; $N=5$: $+2.043347$, $+0.845365$; $N=7$: $+0.989049$, $+0.411839$; $N=9$: $+0.585321$, $+0.251029$.
- Perturbative 3-loop $\langle x^2\rangle_{c^-}$ on `NNPDF40_an3lo_as_01180_mhou`: $+7.272\times 10^{-6}$ ($Q=1.51\text{ GeV}$), $+1.590\times 10^{-6}$ ($2.0\text{ GeV}$), $-1.230\times 10^{-6}$ ($3.0\text{ GeV}$), $-1.979\times 10^{-6}$ ($10\text{ GeV}$).
- Nonperturbative benchmarks: `CT18FC MBMC(d0)` $\langle x^2\rangle_{c^-} = -3.5542\times 10^{-4}$ ($\langle x\rangle_{c^-} = -5.2006\times 10^{-4}$), `MCME(d0)` $\langle x^2\rangle_{c^-} = -6.6695\times 10^{-4}$ ($\langle x\rangle_{c^-} = -9.0469\times 10^{-4}$).

### Module 7 — LHCb 13 TeV $Z+c$ Reassessment (`arXiv:2109.08084` + `arXiv:2302.12844`)

| Theory Scenario ($R_j^c$ in $\%$) | Pred. $[y_1, y_2, y_3]$ | Bin-3 pull | $r_j^c(\text{hi/mid})$ pull | $\chi^2/3$ ($\rho=0$) | $\chi^2/3$ ($\rho=0.5$) | $\chi^2/3$ ($\rho=1$) |
|---|---|---|---|---|---|---|
| LHCb baseline (NLO+Py8, no MPI/shower unc) | $[5.55, 3.85, 2.595]$ | $+3.40\sigma$ | $+2.96\sigma$ | $14.41$ ($3.04\sigma$) | $12.72$ ($2.79\sigma$) | $12.96$ ($2.83\sigma$) |
| LHCb NLO+Py8 + Gauld MPI + scale/MPI unc | $[5.633, 4.023, 2.782]$ | $+2.94\sigma$ | $+2.83\sigma$ | $10.28$ ($2.40\sigma$) | $10.23$ ($2.39\sigma$) | $11.25$ ($2.56\sigma$) |
| Gauld NLO+Py8 (w/ MPI) + scale + shower/IRC unc | $[5.50, 3.74, 2.81]$ | $+2.81\sigma$ | $+2.52\sigma$ | $9.17$ ($2.21\sigma$) | $8.91$ ($2.16\sigma$) | $9.53$ ($2.27\sigma$) |
| **Gauld NLO+PS (Py8/Hw7 midpoint, w/ MPI) proxy for NNLO+MPI** + full unc | $[5.225, 3.555, 2.605]$ | **`+3.15\sigma`** | $+2.64\sigma$ | $11.93$ ($2.67\sigma$) | $11.05$ ($2.53\sigma$) | $11.25$ ($2.56\sigma$) |
| Gauld NLO+Hw7 (w/ MPI) + scale + shower/IRC unc | $[4.95, 3.37, 2.40]$ | **`+3.49\sigma`** | $+2.76\sigma$ | $15.44$ (**$3.18\sigma$**) | $13.74$ ($2.94\sigma$) | $13.40$ ($2.89\sigma$) |

*(Note: Because LHCb's experimental jet-flavour tag is IRC-unsafe per `arXiv:2302.12844` App. A, no massless fixed-order NNLO prediction exists for the measured bins; the fourth row uses the average `0.5 * (NLO+Py8 + NLO+Hw7)` with MPI from `arXiv:2302.12844` Fig. 10c purely as a **proxy** motivated by Fig. 7a, where IRC-safe NNLO lies between Pythia8 and Herwig7.)*

---

## Sources

### Opened Primary Scientific Literature
1. M. Begel, S. Hoeche, M. Schmitt, H.-W. Lin, P. M. Nadolsky, C. Royon et al., *Precision QCD, Hadronic Structure & Forward QCD, Heavy Ions: Report of Energy Frontier Topical Groups 5, 6, 7 submitted to Snowmass 2021* (2022), Sec. VI.4.2, `https://arxiv.org/abs/2209.14872`.
2. R. D. Ball et al. (NNPDF Collaboration), *Evidence for intrinsic charm quarks in the proton*, Nature **608** (2022) 483 (Table S1), `https://arxiv.org/abs/2208.08372`.
3. M. Guzzi, T. J. Hobbs, K. Xie, J. Huston, P. Nadolsky, C.-P. Yuan, *The persistent nonperturbative charm enigma*, Phys. Lett. B **843** (2023) 137975 (Eq. `(FC-moments)`), `https://arxiv.org/abs/2211.01387`.
4. R. D. Ball et al. (NNPDF Collaboration), *The Path to Proton Structure at One-Percent Accuracy*, Eur. Phys. J. C **82** (2022) 428 (Sec. 5.3), `https://arxiv.org/abs/2109.02653`.
5. R. D. Ball et al. (NNPDF Collaboration), *Intrinsic charm quark valence distribution of the proton*, Phys. Rev. Lett. **132** (2024) 171901, `https://arxiv.org/abs/2311.00743`.
6. R. D. Ball et al. (NNPDF Collaboration), *Determination of the theory uncertainties from missing higher orders on NNLO parton distributions with percent accuracy* (2024), `https://arxiv.org/abs/2401.10319`.
7. R. D. Ball et al. (NNPDF Collaboration), *The Path to N$^3$LO Parton Distributions*, Eur. Phys. J. C **84** (2024) 659 (Sec. 4.3), `https://arxiv.org/abs/2402.18635`.
8. L. A. Harland-Lang, T. Cridge, R. S. Thorne, *A stress test of global PDF fits: closure testing the MSHT PDF fitting framework* (2024), `https://arxiv.org/abs/2407.07944`.
9. J. McGowan, T. Cridge, L. A. Harland-Lang, R. S. Thorne, *Approximate N$^3$LO Parton Distribution Functions with Theoretical Uncertainties: MSHT20aN$^3$LO PDFs* (2022), `https://arxiv.org/abs/2207.04739`; and update T. Cridge, L. A. Harland-Lang, R. S. Thorne (2025), `https://arxiv.org/abs/2510.09321`.
10. A. Courtoy, J. Huston, P. Nadolsky, K. Xie, M. Yan, C.-P. Yuan, *Parton distributions need representative sampling*, Phys. Rev. D **107** (2023) 034008, `https://arxiv.org/abs/2205.10444`.
11. J. Ablinger, A. Behring, J. Blümlein, A. De Freitas, A. von Manteuffel, C. Schneider, K. Schönwald, *The non-first-order-factorizable contributions to the three-loop single-mass operator matrix elements $A_{Qg}^{(3)}$ and $\Delta A_{Qg}^{(3)}$*, Phys. Lett. B **854** (2024) 138713, `https://arxiv.org/abs/2403.00513`; *The Single-Mass Variable Flavor Number Scheme at Three-Loop Order* (2025, `libome`, Tables 2 and 4), `https://arxiv.org/abs/2510.02175`.
12. A. Behring, J. Blümlein, A. De Freitas, A. von Manteuffel, C. Schneider, K. Schönwald, *The heavy quark-antiquark asymmetry in the variable flavor number scheme* (2025, `PAPER.tex`, `anc/Nspace.m`, `anc/OME.f`), `https://arxiv.org/abs/2512.13508`.
13. R. D. Ball, V. Bertone, M. Bonvini, S. Forte, P. Groth Merrild, J. Rojo, L. Rottoli, *Intrinsic charm in a matched general-mass scheme* (2015), `https://arxiv.org/abs/1510.00009`; and R. D. Ball, M. Bonvini, L. Rottoli, *Charm in Deep-Inelastic Scattering*, JHEP **11** (2015) 122, `https://arxiv.org/abs/1510.02491`.
14. E. Gardi, *On the quark distribution in an on-shell heavy quark and its all-order relations with the perturbative fragmentation function*, JHEP **02** (2005) 053 (Eq. (3.18)), `https://arxiv.org/abs/hep-ph/0501257`.
15. K. Melnikov and A. Mitov, *Perturbative heavy quark fragmentation function through $\mathcal{O}(\alpha_s^2)$*, Phys. Rev. D **70** (2004) 034027, `https://arxiv.org/abs/hep-ph/0404143`.
16. C. Biello, T. Generet, M. Niggetiedt, *Heavy-quark perturbative fragmentation functions and time-like matching equations at NNLO QCD* (2026, `anc/order2/heavy2heavy.m`, `anc/order2/heavy2antiheavy.m`), `https://arxiv.org/abs/2612.38700`.
17. K. Kudashkin, *Heavy-quark initiated charged-current deep-inelastic scattering coefficient functions through $\mathcal{O}(\alpha_s^2)$* (2026), `https://arxiv.org/abs/2601.02916`.
18. S. Moch, J. A. M. Vermaseren, A. Vogt, *The Three-Loop Splitting Functions in QCD: The Non-Singlet Case*, Nucl. Phys. B **688** (2004) 101, `https://arxiv.org/abs/hep-ph/0403192`; A. Vogt, S. Moch, J. A. M. Vermaseren, *The Singlet Case*, Nucl. Phys. B **691** (2004) 129, `https://arxiv.org/abs/hep-ph/0404111`.
19. A. Candido, F. Hekhorn, G. Magni, *EKO: Evolution Kernel Operators*, Eur. Phys. J. C **82** (2022) 976, `https://arxiv.org/abs/2202.02338`.
20. LHCb Collaboration (R. Aaij et al.), *Study of $Z$ bosons produced in association with charm in the forward region*, Phys. Rev. Lett. **128** (2022) 082001 (Table 1, Supp. Table 2), `https://arxiv.org/abs/2109.08084`.
21. R. Gauld, A. Gehrmann-De Ridder, E. W. N. Glover, A. Huss, I. Majer, *NNLO QCD predictions for $Z$-boson production in association with a charm jet within the LHCb fiducial region* (2023, Figs. 7a and 10c, App. A–B), `https://arxiv.org/abs/2302.12844`.
22. J. Ablinger et al., *The three-loop single-mass heavy-flavor corrections to the structure functions $F_2(x,Q^2)$ and $g_1(x,Q^2)$* (2025), `https://arxiv.org/abs/2509.16124`; A. Barontini, M. Bonvini, N. Laurenti, *Implementation of DIS at N$^3$LO for PDF determination* (2026), `https://arxiv.org/abs/2606.25498`.
23. Physics Commons Issue `#11663` (prior submission and reviewer revision requests): `https://github.com/OpenRSI-Foundation/physics-commons/issues/11663`.

### Embedded Primary Data Provenance (LHAPDF6 Tarballs & Ancillary Files, SHA-256 Recorded in `verify.py`)
- `NNPDF40_nnlo_as_01180.tar.gz`: `6adff9ed17b71c0476b77342bf0295b300e7fa76332b6993ef678228a7d41eae`
- `NNPDF40_nnlo_pch_as_01180.tar.gz`: `f7ecbac2c9c39f87392995b04859f20e17de083d01afb15cca31d38b4e10749c`
- `NNPDF40_nnlo_as_01180_mhou.tar.gz`: `59fc9fa83b952f8e0b3c0dcbdd957142bf025d0616d12ac36ea0c948c637b7e8`
- `NNPDF40_an3lo_as_01180.tar.gz`: `8f4faad9387faceadf270746ce4d698b33348b32e89da6cf2522b7d20611c8aa`
- `NNPDF40_an3lo_as_01180_mhou.tar.gz`: `f73eb817c988df3506b71374911ba73e8fdf61b1f8391a3067488d990524ed06`
- `MSHT20nnlo_as118.tar.gz`: `772b745c1af7fd24561cee05724edd2f70975b697226c2ecc5f916f01829534f`
- `MSHT20an3lo_as118.tar.gz`: `f38c70f685cacdc696f464bf4468c8c31d7cd817bffa4be489a1ec40bde2984c`
- `CT18FC.tar.gz` (`https://lhapdfsets.web.cern.ch/current/CT18FC.tar.gz`): `70593ea11b7b4db0c90a08496a5342e2bd9a6b371ec213043be28fea5f5b50ab`
- `2612.38700/heavy2heavy.m`: `8ba9a384429af62bedc85f49b4c5d2750aa71320763ca9b154cdd58d53de44d6`
- `2612.38700/heavy2antiheavy.m`: `03791fd42348afba70d53c1fdeabbf85328eb097ba6237d06efec80342384d6d`
- `2512.13508/Nspace.m`: `a2a700b5fa9cf5fc0d4bd68b19d5ab1ff3578a5ada665d9e71792866909e0594`

---

## Comparison with known results

| Axis of Comparison | Published 2022–2026 Record | This Work (Verified in `verify.py`) | Quantitative Advance / Resolution |
|---|---|---|---|
| **NNPDF4.0 NNLO 3FNS $\langle x\rangle_{c^+}$ & 3L shift** | `2208.08372` Table S1: $0.62 \pm 0.28_{\mathrm{pdf}} \pm 0.54_{\mathrm{mhou}}\%$ using pre-2024 approximate $A_{Qg}^{(3)}$ | Exact `2510.02175` 3L matching: $+0.6368\%$ (NNLO) $\to +0.2722\%$ (N$^3$LO); shift **$-0.3647\%$** (ex) / **$-0.3295\%$** (exp) | Replaces pre-2024 approx. MHOU with exact 3L shift (**32–39% smaller**); provides exact 3L $\langle x\rangle_{c^+}^{\mathrm{3FNS}}$ across all 8 ensembles |
| **NNPDF4.0 aN3LO+MHOU 3FNS moments & large-$x$ pulls** | `2402.18635` Sec. 4.3: claimed $>3\sigma$ local pull with $A_{HH}^{(2)}=A_{HH}^{(3)}=0$ and no reported $\langle x\rangle_{c^+}^{\mathrm{3FNS}}$ | Native NNPDF MC: $\langle x\rangle_{c^+}^{\mathrm{3FNS}} = +0.6683\%$ (NNLL, $1.53\sigma$); `dSud` is **$17.2\times$ ($N=4$) and $4.8\times$ ($N=6$)** larger than `dEKO23`, leaving $N=3$ at **`+3.00–3.06\sigma`** while dropping $N=4$ (**$3.43\to 2.68\sigma$**) and $N=6$ (**$2.64\to 1.95\sigma$**) below $3\sigma$ | Exposes why `EKO`'s 2L-vs-3L MHOU missed large-$x$ $A_{HH}$ uncertainty and shows `BACKWARD_EXACT` hits a spurious pole at $N\approx 11.4$; preserves exact native NNPDF MC errors without ad hoc $T^2$ inflation |
| **Existence test independent of unknown $A_{HH}^{(2)}$** | Prior studies relied on 3FNS backward inversion (entangling existence with $A_{HH}$ truncation and IR renormalons) | Direct $x$-space exact 3L 4FNS null test ($H_0$, strictly $A_{HH}$-independent): native NNPDF integrated excess **$3.66\text{--}3.93\sigma$** and peak pull **$3.51\text{--}3.71\sigma$** (`nnlo_mhou`, `an3lo`, `an3lo_mhou`); 5-pt $\chi^2/5 = 2.48\text{--}2.80\sigma$ (7-pt $\chi^2/7 = 3.08\sigma$ `nnlo_mhou`, $2.40\sigma$ `an3lo_mhou`) | Cleanly decouples the existence test from unknown space-like $A_{HH}^{(2)}$; shows $>3.5\sigma$ large-$x$ 4FNS excess persists in native NNPDF4.0 even after exact 3L matching |
| **`CT18FC` vs. `NNPDF4.0` comparison & threshold convention** | `2211.01387` Eq. `(FC-moments)`: $0.41\text{--}0.61\%$ best fits consistent with zero under $\Delta\chi^2 = 10, 30$; noted hard NNPDF peak ($x\gtrsim 0.4$) vs. BHPS ($x\sim 0.3$) | Quantitatively confirms `CT18FC` stores pre-matching $n_f=3$ at $Q=1.27\text{ GeV}$ and applies $\mathcal{O}(\alpha_s^2)$ no-$A_{HH}$ matching + evolution + small-$x$ clipping by $Q=1.334\text{ GeV}$ (residual $<0.006\%$ at $N=2$, $<0.0002\%$ at $N=4,6$); explains peak tension via $A_{HH}$ scheme mismatch (`no_ahh` $x_{\mathrm{pk}}=0.309$ vs. `exp_nnll` $x_{\mathrm{pk}}=0.419$) | Resolves both the $A_{HH}$ scheme mismatch and the `CT18FC` threshold convention without attributing a false error to the published LHAPDF6 grid |
| **Matching-scale ($Q_c$) invariance** | Unaudited in `2208.08372`, `2402.18635`, `2211.01387` | Exact 2-loop RGE $\Delta\mathbf{A}_{\cdot H}^{(2)}(L)$ collapses $Q_c \in [1.51, 4\text{ GeV}]$ spread by **$15.3\times$ ($N=4$)** and **$105.0\times$ ($N=6$)**, while proving an irreducible $+0.23\text{--}0.37\%$ $\mathcal{O}(\alpha_s^4)$ $N=2$ drift | Establishes quantitative scale-invariance benchmark for VFNS $\to$ 3FNS heavy-quark matching |
| **`MSHT20an3lo` threshold charm** | `2207.04739` fitted pre-2024 nuisance $a_{Hg}^{(3)}$ to data assuming zero intrinsic charm | Exact 3L inversion leaves $+0.1332 \pm 0.0254\%$ (ex) / $+0.2020 \pm 0.0258\%$ (exp) positive 3FNS charm momentum | Quantifies the positive charm momentum absorbed by MSHT20aN3LO's fitted $a_{Hg}^{(3)}$ beyond exact 3-loop matching |
| **3-loop perturbative $c - \bar{c}$ asymmetry** | `2512.13508` published $A_{Qq}^{(3),\mathrm{PS,s}}$ (`anc/Nspace.m` carried `40/9` header typo); no moment benchmark vs. MBM/NNPDF | Corrected $d_{abc}d^{abc} = 40/3$ gives $|\langle x^2\rangle_{c^-}^{\mathrm{pert,3L}}| \le 7.3\times 10^{-6}$, **$50\text{--}340\times$ below** `CT18FC` MBMC/MCME and NNPDF `2311.00743` | Corrects `Nspace.m` comment erratum and quantitatively proves perturbative $c-\bar{c}$ is negligible relative to nonperturbative models |
| **LHCb 13 TeV $Z+c$ excess** | `2109.08084` reported bin-3 data/no-IC $= 1.85\pm 0.25$ ($3.40\sigma$); `2302.12844` quantified NNLO/MPI/IRC effects without a $\chi^2$ reassessment | Correlated 3-bin $\chi^2/3$ drops from $14.41$ ($3.04\sigma$) to **$8.91\text{--}11.93$ ($2.16\text{--}2.67\sigma$)** across Py8 and the Py8/Hw7 midpoint proxy ($13.40\text{--}15.44$, $2.89\text{--}3.18\sigma$ for Hw7); bin-3 pull drops to $2.81\text{--}2.94\sigma$ (Py8) while remaining **$3.15\sigma$** for the Py8/Hw7 midpoint proxy ($3.49\sigma$ for Hw7); $r_j^c(\text{hi/mid})$ drops from $2.96\sigma$ to **$2.52\text{--}2.83\sigma$** | Correlated statistical reassessment of LHCb $Z+c$ under NLO+PS/MPI/shower systematics without NNLO double-counting, transparently bracketing Pythia8, Herwig7, and their midpoint proxy |

- **Earlier Physics Commons submissions**: A search of `OpenRSI-Foundation/physics-commons` GitHub issues (`"[PC-1499]"` and `"PC-001499"`) returned only **Issue `#11663`** (`https://github.com/OpenRSI-Foundation/physics-commons/issues/11663`), which is the prior submission revised here to address all three reviewer points from 2026-12-28 (detailed item-by-item in `CHANGES.md`).
