# Revision Summary for PC-000151 (Issue #12571)

This revision addresses both numbered reviewer requests on issue `#12571`, withdraws all superseded or unsupported claims, fixes citation and physics-modeling inaccuracies found during the audit, and preserves all verified genuinely novel results.

---

## Response to Reviewer Request 1

> **Request 1:** *"Please cite Cheung, Hall, Pinner and Ruderman (arXiv:1211.4873), whose Eq. 20 already gives the two vanishing factors of your Higgs coupling and whose Table 1 and spin-dependent condition already imply that a Higgsino-like LSP has no tree-level blind spot for tan(beta) > 1, and withdraw the novelty claim for Theorem 2 and those vanishing conditions, stating what your results add beyond that paper."*

### Actions Taken
1. **Added full citations to prior art:**
   - Cited **C. Cheung, L. J. Hall, D. Pinner, and J. T. Ruderman**, *Prospects and Blind Spots for Neutralino Dark Matter*, JHEP **05** (2013) 100 (`arXiv:1211.4873`, DOI: `10.1007/JHEP05(2013)100`). Directly verified from `arXiv:1211.4873` (sole arXiv version `v1`): Sec. 4.2 Eq. (16) gives the exact two vanishing factors $(m_{\chi_i}(v)+\mu\sin 2\beta)(m_{\chi_i}(v) - M_\gamma) = 0$; Eq. (17) and Table 1 list all four tree-level SI blind spots; Eq. (18) gives the SD blind spot $\tan\beta = 1$; and Sec. 5.1 Eq. (20) gives the Higgsino SI blind-spot condition $c_{h\chi\chi} \propto -1 + \sin 2\beta = 0$.
   - Also cited **G. J. Gounaris, C. Le Mouël, and P. I. Porfyriadis**, Phys. Rev. D **65**, 035002 (2002) (`hep-ph/0107249`, Eqs. 20–22, cited in Footnote 1 of `1211.4873`), whose neutralino projector bilinears already express $y_h^{(i)}$ and $g_Z^{(i)}$ in terms of $\lambda_i$ and $\Delta_i = -\lambda_i P_N'(\lambda_i)$.
2. **Withdrawn novelty claims (plain disclosure):**
   - **Withdrawn:** Novelty claim for the former **Theorem 2** (no tree-level SI/SD blind spot for a Higgsino-like LSP at $\tan\beta > 1$).
   - **Withdrawn:** Novelty claim for the vanishing factors of $y_h^{(i)}$ and for the individual $P_N'(\lambda_i)$ forms of $|y_h^{(i)}|$ and $|g_Z^{(i)}|$ (former Theorem 1).
   - Both are now explicitly presented as **Lemma 1 (Known Baseline Verified to All Orders)**, noting transparently that the only compact supplements retained there are the immediate parameter-free coupling ratio $|g_Z^{(i)}/y_h^{(i)}| = m_Z|\cos 2\beta|/(2|\lambda_i + \mu\sin 2\beta|)$ and the explicit all-orders IVT verification that $\lambda = M_\gamma = \pm\mu$ is strictly $\tilde\chi_2^0$ (the elimination stated without printed proof on p. 12 of `1211.4873` and argued perturbatively at $\mathcal{O}(m_Z^2)$ in Sec. 2 of `2412.08958`).
3. **Explicit statement of what our results genuinely add beyond `arXiv:1211.4873`:**
   - **Theorem 1 (formerly Theorem 3):** Exact all-orders Dirac manifold $P_{\rm even}(m^2) = P_{\rm odd}(m^2) = 0$ ($\Delta M_0 = 0$, including the codimension-2 $M_1 + M_2 = 0$ limit), exact closed-form Dirac mass and $|y_h(\pm m)|$, asymptotic shift $M_\gamma \to +\mu\sin 2\beta$ producing $\mathrm{sign}(\mu)$-independent $|y_h(\pm m)| \to m_Z s_W^2|\mu|\cos^2 2\beta/(2 c_W^2 M_1^2) \propto M_1^{-2}$, exact SD cross-section discontinuity jump $|y_h(-\mathrm{sign}(\mu)m)/y_h(+\mathrm{sign}(\mu)m)|^2((m+|\mu|\sin 2\beta)/(m-|\mu|\sin 2\beta))^2 \to ((\tan\beta+1)/(\tan\beta-1))^4$ across $\Delta M_0 = 0$, and uncompensated linear chargino splitting $\Delta M_+^{\rm tree} \to \mathrm{sign}(\mu M_1) m_Z^2 s_W^2\sin 2\beta/|M_1|$ (yielding $|\Delta M_+^{\rm tree}| \propto (\sigma_{\rm SI}^{\rm lim})^{1/4}$ vs $(\sigma_{\rm SI}^{\rm lim})^{1/2}$ on same-sign rays).
   - **Post-LZ-2024 / neutrino-fog global opposite-sign $\Delta M_+$ upper bounds** (Table 1), quantitatively correcting/extending Martin (`arXiv:2412.08958`, Secs. 2 and 6) and Bhattiprolu–Martin–Wells (`arXiv:2512.12457`).
   - **Exact two-branch Charged-LSP / Pion-Threshold HSCP phase diagram** and $>8$-order-of-magnitude $c\tau$ spread for the opposite-sign LZ-2026 inelastic Higgsino window ($\Delta M_0 = 350\,$keV, Table 3), extending Roy–Schwaller–Wagner (`arXiv:2609.40234`, Sec. 8.2) and Cheung–Kang–Kumar (`arXiv:2609.08712`).

---

## Response to Reviewer Request 2

> **Request 2:** *"Please either support the statement that the inverted chargino-split corridor is unconstrained by LHC Run 2/3 with a recast that includes chargino pair production and single soft-lepton final states from chargino decays (ATLAS arXiv:1911.12606 includes chargino pairs in its Higgsino model), or present it as an untested expectation and remove the claims of evasion."*

### Actions Taken
1. **Removed all LHC evasion claims (plain disclosure):**
   - Completely removed all statements that the inverted chargino-split corridor is *"LHC-evasive"*, *"evades all LHC compressed searches"*, or *"unconstrained by LHC Run 2/3"* from the title, `## Result`, `## Which open part`, Tables, Benchmarks (BM1–BM4), and `## Comparison with known results`.
   - Explicitly presented the LHC Run 2/3 collider status of the inverted chargino-split regime ($\Delta M_+ \in [1.2, 11]\,\text{GeV} \gg \Delta M_0 \sim 2\text{--}50\,\text{MeV}$) as an **untested expectation** requiring a dedicated detector-level Monte Carlo recast (since full event-level detector simulation of single-soft-lepton + ISR, `SR-S`, CMS `2l-Stop`, and monojet searches is outside the scope of an analytic/no-MC Python verification script).
2. **Added quantitative partial collider analysis using ATLAS `arXiv:1911.12606` HEPData (`ins1767649`) and LHC SUSY XSWG cross sections (new Table 2 & Test 6 in `verify.py`):**
   - Directly cited ATLAS `arXiv:1911.12606` (and HEPData record `ins1767649` v5) and explicitly noted that `1911.12606` **includes** $\tilde\chi_1^+\tilde\chi_1^-$ pair production alongside $\tilde\chi_2^0\tilde\chi_1^\pm$ and $\tilde\chi_2^0\tilde\chi_1^0$ in its simplified Higgsino model.
   - Embedded the published `C1C1` Acceptance $\times$ Efficiency grid (`Figures 28a–f`, `SR-E-high/med/low`) and official LHC SUSY XSWG 13 TeV NLO+NLL pure-Higgsino cross sections into `verify.py` (no network calls), validating the combined yield at $(m_{\tilde\chi_2^0}, m_{\tilde\chi_1^0}) = (155, 150)\,$GeV against published `Table 19` to $0.37\%$ ($12.03$ vs $11.99$ events, using verbatim HEPData Figures `28a–31b` and XSWG $\tilde\chi_2^0\tilde\chi_1^+/\tilde\chi_2^0\tilde\chi_1^-$ fractions).
   - Computed `C1C1`-only $2\ell$ `SR-E` yields ($0.51\text{--}13.65$ events across $m_{\tilde\chi_1^\pm} \in [105, 210]\,$GeV, $\Delta M_+ \in [5, 10]\,$GeV; $2.02, 0.78, 0.16$ events at BM1–BM3) compared against `Table 10` inclusive 95% CL upper limits ($S_{\rm obs}^{95} = 52\text{--}144$, $S_{\rm exp}^{95} = 43\text{--}84$), while quantitatively demonstrating that inclusive direct prompt **single soft-lepton + ISR + $E_T^{\rm miss}$** production from $\tilde\chi_1^\pm\tilde\chi_{1,2}^0$ and semileptonic $\tilde\chi_1^+\tilde\chi_1^-$ carries $\sigma\times\mathrm{BR}(1\ell) = 227\text{--}3056\,\text{fb}$ ($333\text{--}419\,\text{fb}$ at BM1–BM3)—**$41\text{--}47\times$ larger** than the $\tilde\chi_1^+\tilde\chi_1^-$ direct prompt SFOS dilepton rate ($5.0\text{--}72.1\,\text{fb}$; $36.9\text{--}40.2\times$, with $+8.6\text{--}13.6\%$ higher inclusive $1\ell$ rate, if softer leptonic $\tau$ daughters are included)—reinforcing why a full Monte Carlo recast is mandatory before any collider exclusion or evasion can be claimed.

---

## Additional Physics, Numerical, and Citation Fixes (Old vs. New Numbers)

| Item | Old (prior submission) | New (Revised) | Reason for Change |
|---|---|---|---|
| Earlier PC-151 submissions | Stated `None (0)` | Documented `#12286` (`not-accepted`) and `#12571` (`needs-changes`) | Verified directly via GitHub API |
| Authors & section of `arXiv:2609.40234` | `S. Roy` | `S. Roy, P. Schwaller, and C. E. M. Wagner` (Sec. 8.2) | Corrected against arXiv metadata & source |
| Two-loop Higgsino radiative shift | Not included (1-loop only) | Yamada (`arXiv:0906.5207`, $-3.0\,$MeV heavy-doublet 2-loop EW shift) | Explicit Higgsino doublet ($I=1/2, Y=1/2$) 2-loop benchmark |
| Exact $\lvert M_2\rvert$ at $1.1\,$TeV, $\tan\beta=1.6$ CLSP/HSCP edges | Naive $\cot^2\theta_W\lvert M_1\rvert$ ($13.15 / 24.62\,$TeV) | Exact $17.20 / 28.83\,$TeV | Accounts for Theorem 1 $M_\gamma \to +\mu\sin 2\beta$ shift (exact $+4.04 / +4.21\,$TeV shift in $M_2$, approaching asymptotic $+\mu\sin 2\beta/s_W^2 = +4.28\,$TeV) |
| Chargino decay width for $\Delta M_+ \ge 1.5\,$GeV | Meson-only ($e\nu, \mu\nu, \pi, 2\pi$ — omitted $\tau\nu, q\bar q'$) | Exclusive mesons ($<1.5\,$GeV, incl. $K^\pm$ & exact heavy-chargino $2\pi$ VMD `2312.08087`) matched at $1.5\,$GeV ($21.9\% / 22.0\%$ jump) to parton-level 3-body ($e,\mu,\tau,ud,us,cs,cd$ with $1+\alpha_s/\pi$) + exact mixing $O_{k1}^{L,R}$ in Table 3 & BM1–BM6 | Fixes unphysical $\mathrm{BR}(e)\approx 48\%$ at $\Delta M_+=8.25\,$GeV to physical $\mathrm{BR}(e+\mu)=22.5\%$ (`2312.08087` calibrated) and aligns Table 3 $c\tau_{\min}^{(+,-)}$ with exact mixing & $2\pi$ VMD |
| BM1 $c\tau(\tilde\chi_1^\pm)$ ($\Delta M_+ = 8.25\,$GeV) | $<10^{-5}\,$cm ($8\times 10^{-7}\,$cm) | $2.03\times 10^{-7}\,$cm ($2.03\,$nm), $\mathrm{BR}(e+\mu)=22.5\%$ | Parton-level $q\bar q' + \tau\nu$ continuum |
| BM5 $c\tau(\tilde\chi_1^\pm)$ ($\Delta M_+ = 2.19\,$GeV) | $4\times 10^{-4}\,$cm ($4.0\,\mu$m) | $2.22\times 10^{-4}\,$cm ($2.22\,\mu$m, $3187\times$ shorter than pure-rad 2-ch), $\mathrm{BR}(e+\mu)=33.3\%$ | Parton-level $q\bar q' + \tau\nu$ continuum |
| Table 3 $c\tau_{\min}^{(+,-)}$ at $\lvert\mu\rvert=1.1\,$TeV, $\tan\beta=1.6$ | $1.6\times 10^{-4}\,$cm ($1.6\,\mu$m; $>7$ orders spread) | $7.11\times 10^{-5}\,$cm ($0.71\,\mu$m; $>8$ orders spread) | Parton-level continuum & exact $O_{k1}^{L,R}$ mixing at $\Delta M_+ = 2.71\,$GeV |
| Table 3 CLSP upper edge at $\lvert\mu\rvert=200\,$GeV, $\tan\beta=1.6$ | `5620 GeV` | `5626 GeV` | Consistent side selection (`get_M2_optimal_side`) in `dMp_neg_fn` |
| Pure-Higgsino HSCP comparison (`arXiv:2612.11394`) | Qualitative $\tilde\tau_{L+R}$ comparison | Explicit $\sigma_{\rm obs}^{95}(pp\to\tilde\chi_1^+\tilde\chi_1^-) \approx 0.11\,$fb (Fig. 9a) intersecting pure-Higgsino XSWG pair $\sigma$ at $1080.4\,$GeV (plus $0.351\,$fb 1-chargino mode at $1.1\,$TeV) | Directly read from `2612.11394` Fig. 9a and LHC SUSY XSWG table |
| Table 1 global $\Delta M_+$ bounds (`LZ-2024`, `90% nu-fog`) | Peak bounds unchanged (`6.46`, `3.21`, `11.28`, `7.14` GeV; `14.11x`, `1.54x`, `1.92x`); `Global SS(-)` at `1100, 1.6` was `2.92` (`0.93x`) | Peak bounds identical; `Global SS(-)` at `1100, 1.6` refined to `2.94` (`0.92x`) | Refined `SS_all` $r$-grid from 35 to 150 points in `verify.py` |
| Runtime of `verify.py` | `12.66 s` | `21.49 s` | Added 150-point `SS_all` $r$-grid, exact $2\pi$ VMD & $O_{k1}^{L,R}$ Table 3 mixing, 4-quadrant & $M_1+M_2=0$ Dirac checks, `1911.12606` HEPData/XSWG + $\tau\to\ell$ diagnostics, `2612.11394` HSCP, `2609.08712` benchmark, and Yamada 2L checks |
