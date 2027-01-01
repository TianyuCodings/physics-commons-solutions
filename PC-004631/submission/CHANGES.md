# Revision Summary for PC-004631 (Issue #12896)

This revision directly addresses all three reviewer requests from `#12896` (`pc-intake:revision-1`) alongside a deep mathematical and bibliographic audit, updates `SOLUTION.md` and `verify.py` accordingly, and verifies all updated numbers with zero network access in $\approx 2\;\mathrm{s}$ (exit code 0).

---

## Request 1: Correct Pion Mass Assignment / Partially Quenched Treatment of $\chi$QCD 2022 (`arXiv:2111.09329`)

**Reviewer request:**
> "Please correct the pion mass assigned to the chiQCD 2022 inputs: arXiv:2111.09329 reports its final momentum and angular momentum fractions at the physical valence pion mass (171 MeV is the lattice pion mass, so these are partially quenched values), but verify.py fits the isovector, isoscalar and gluon values as 171 MeV data; treat or exclude them consistently and update the affected results (moving them to 139 MeV changes, within the present errors, the u-d B m_pi^2 slope from about 3.3 to 4.6 and the 9-parameter isoscalar A m_pi^2 slope from about -1.05 to -0.57)."

**What we changed:**
- Verified directly from `arXiv:2111.09329` (`Proton_AM.tex` abstract line 73, Sec. III, and Fig. 8 `F8_final_T1_re.pdf`) that Table 2 reports values linearly extrapolated in overlap valence quark mass to the physical valence pion mass ($m_\pi^{\mathrm{val}} \approx 139\;\mathrm{MeV}$) on a single $m_\pi^{\mathrm{sea}} = 171\;\mathrm{MeV}$ domain-wall lattice, making them **partially quenched** ($m_\pi^{\mathrm{val}} \neq m_\pi^{\mathrm{sea}}$). Also confirmed that $\chi$QCD 2018 (`arXiv:1808.08677`) explicitly subtracts partial-quenching dependence across 4 sea ensembles ($139\text{--}330\;\mathrm{MeV}$) and reports genuinely unitary physical-point continuum values.
- **Excluded** partially quenched `2111.09329` Table 2 from all three primary unitary datasets (isovector $u-d$, isoscalar $u+d$, and multi-$m_\pi$ gluon $A_g(0)$), so every datum entering our unitary ChPT fits is strictly unitary ($m_\pi^{\mathrm{val}} = m_\pi^{\mathrm{sea}}$). This also improved $\chi^2/\mathrm{dof}$ across all three channels.
- Added explicit **partially quenched sensitivity checks** in `verify.py` and `SOLUTION.md` placing `2111.09329` at its actual extrapolated valence mass $m_\pi^{\mathrm{val}} = 139\;\mathrm{MeV}$ (and fixing the quadrature-combined error on $A_{u-d}$ from `0.029` to $\sqrt{0.010^2 + 0.029^2} = 0.0307$ from $0.148(10)(29)$).

**Old vs New numbers (showing combined effect of Request 1 + Request 2 cleanups, plus isolated PQ sensitivity check):**
| Quantity | Old (`chiQCD22` at 171 MeV) | New Primary Unitary (`chiQCD22` excluded) | New PQ Check (`chiQCD22` at $m_\pi^{\mathrm{val}} = 139\;\mathrm{MeV}$) |
|---|---|---|---|
| $u-d$ Tier-1 7p $\chi^2/\mathrm{dof}$ | $44.26 / 34$ ($p=0.11$) | $39.36 / 32$ ($p=0.17$) | $40.28 / 34$ ($p=0.21$) |
| $u-d$ Tier-1 $B_{2,0}^{v,(0)}$ | $+0.116 \pm 0.039$ | $+0.106 \pm 0.040$ | $+0.102 \pm 0.040$ |
| $u-d$ Tier-1 $B_{2,0}^{v,(m2)}$ [GeV$^{-2}$] | $+3.318 \pm 2.225$ | $+4.103 \pm 2.283$ | $+4.282 \pm 2.275$ |
| $u-d$ Tier-1+2 $B_{2,0}^{v,(m2)}$ [GeV$^{-2}$] | $+0.476 \pm 0.170$ | $+0.416 \pm 0.193$ | $+0.433 \pm 0.192$ |
| $u+d$ 6p $\chi^2/\mathrm{dof}$ | $14.86 / 11$ ($p=0.19$) | $12.64 / 12$ ($p=0.40$) | $17.19 / 14$ ($p=0.25$) |
| $u+d$ 9p $A_{2,0}^{s,(0)}$ | $+0.523 \pm 0.026$ | $+0.525 \pm 0.026$ | $+0.510 \pm 0.025$ |
| $u+d$ 9p $A_{2,0}^{s,(m2)}$ [GeV$^{-2}$] | $-1.045 \pm 0.934$ | $-0.822 \pm 0.941$ | $-0.565 \pm 0.930$ |
| $u+d$ 9p $B_{2,0}^{s,(m2)}$ [GeV$^{-2}$] | $+0.044 \pm 0.970$ | $-0.099 \pm 0.977$ | $-0.074 \pm 0.976$ |
| Gluon $A_g(0; m_\pi)$ $\chi^2/\mathrm{dof}$ | $11.67 / 7$ ($N=9$) | $9.32 / 6$ ($N=8$) | $11.47 / 7$ ($N=9$) |
| Gluon $A_g^{(0)}$, $A_g^{(m2)}$ [GeV$^{-2}$] | $0.4757(193)$, $-0.224(225)$ | $0.4594(221)$, $-0.116(236)$ | $0.4763(188)$, $-0.240(220)$ |
| Momentum sum rule at $138.04\;\mathrm{MeV}$ | $1.028 \pm 0.029$ | $1.021 \pm 0.031$ | $1.035 \pm 0.029$ |

---

## Request 2: Eliminate Arbitrary Curve-Sampling Point Dependence on `arXiv:2310.08484` for $y_1, x_2$ (and All Channels)

**Reviewer request:**
> "Please make y1, x2 and their errors independent of which points are read off the published fit curves of arXiv:2310.08484 (for example by fitting the lattice data points or comparing in the curves' own parameters), or include that dependence in the uncertainty: within -t = 0.05 to 0.30 GeV^2, moving the two D(t) points changes the y1 error from 1.79 to 0.54, moving the two A(t) points changes x2 from -0.79(76) to -1.12(23), and sampling D(t) at three points instead of two changes y1 from 5.67(98) to 6.07(34)."

**What we changed:**
- **Eliminated arbitrary discrete curve-sampling points everywhere** in `verify.py`:
  1. **Direct fit to the actual lattice QCD data points of `arXiv:2310.08484` (Primary):** Extracted all low-$|t|$ lattice QCD bins ($Q^2 \le 0.50\;\mathrm{GeV}^2$) directly from the vector coordinates in `allnucGFFs.pdf` (Fig. 1: $A_{\mathrm{tot}}, J_{\mathrm{tot}}, D_{\mathrm{tot}}$) and `allnuccomparisons.pdf` (Fig. 2: $D_{u+d}$) from the official arXiv source of `2310.08484` (verified to $<10^{-11}$ on error-bar symmetry, $G_{\mathrm{tot}} = G_q + G_g$ closure, and $Q^2$-bin identity across all panels, and cross-checked by reproducing Supp. Table II dipole fits). Primary total-channel fits directly fit the actual lattice points ($Q^2 \le 0.35\;\mathrm{GeV}^2$ for $A, D$ [5 bins each]; $Q^2 \le 0.25\;\mathrm{GeV}^2$ for $J$ [4 bins]), with explicit window sensitivity ($Q^2_{\max} \in \{0.25, 0.35, 0.42\}\;\mathrm{GeV}^2$) and bin-to-bin correlation sensitivity ($\rho_{\mathrm{bin}} \in \{0, 0.3, 0.5\}$).
  2. **Weight-free two-stage GLS continuous-$L^2$ functional curve matching with exact Implicit-Function-Theorem covariance propagation (Cross-Check #1):** Stage 1 matches ChPT to the published `2310.08484` dipole and $z$-expansion curves continuously over $[0, Q_{\max}^2]$ using Gauss–Legendre quadrature and propagates the published curve covariance using the true bootstrap parameter correlations recovered directly from the plotted Fig. 1 error bands ($\rho(D_g) = +0.969$, $\rho(D_q) = +0.963$, etc.), verified invariant both to quadrature order ($n=16$ vs $64$) and to arbitrary channel weights ($(1,1,1)$ vs $(1,50,0.02)$) to $3.2\times 10^{-11}$ (immune to 2-point vs 3-point covariance collapse); Stage 2 combines $(\hat{\boldsymbol{\theta}}_{\mathrm{lat}}, \Sigma_{\mathrm{lat}})$ with the independent `2507.05375` DR inputs by exact Gauss–Markov inverse-covariance GLS (zero arbitrary relative weights, $\chi^2_{\mathrm{GLS}}/3 = 2.07\text{--}2.52$).
  3. **Analytic $t=0$ curve-parameter Taylor invariants (Cross-Check #2):** Evaluates $(G(0), G'(0), \frac{1}{2}G''(0))$ directly in Supp. Table II parameters, explaining why dipole $D'(0) = -21.7(10.4)\;\mathrm{GeV}^{-2}$ has large uncertainty from $\rho(\alpha_D,\Lambda_D) \approx +0.97$ and why the unconstrained $z$-expansion exhibits a spurious $S$-wave $\sqrt{4 m_\pi^2 - t}$ cusp at $t=0$ ($A'_z(0) = +2.01(24)\;\mathrm{GeV}^{-2}$).
  4. **Same point-independent rigor extended to $u-d$ and $u+d$:** In $u-d$, `2310.08484` $v_1$ enters via analytic dipole curve-parameter invariants $(G_{v_1}(0) = \alpha, G'_{v_1}(0) = 2\alpha/\Lambda^2)$ (cross-checked by continuous $L^2$ dipole/$z$-exp projections). In $u+d$, $D_{u+d}$ is fitted directly to the actual lattice points from Fig. 2 and $A_{u+d}, J_{u+d}$ enter via analytic dipole curve-parameter invariants $(G(0), G'(0))$ using the analytic WBS forward-limit slopes (`1402.4979` Eq. (53)), cross-checked by continuous $L^2$ projections (which transparently expose the $\mathcal{O}(t^2)$ truncation systematic on $B_{2,0}^{s,(t)}$).

**Old vs New Total-Channel LECs (at $\mu_\chi = m_N$, Siemens $c_{1,2,3}$):**
| Parameter | Old (2-point curve sampling) | New Primary: Direct Lattice Points ($Q^2 \le 0.35$, 5p / 7p+priors) | New Cross-Check: Weight-Free $L^2$ GLS ($Q_{\max}^2=0.30$, Dip / $z$-exp) | Full Method/Window Systematic Envelope (Joint) |
|---|---|---|---|---|
| $c_8$ [GeV$^{-1}$] | $-4.560 \pm 0.346$ | $-4.446 \pm 0.353$ / $-4.457 \pm 0.486$ | $-4.594(328)$ / $-4.532(304)$ | $[-4.612, -4.374]$ |
| $c_9$ [GeV$^{-1}$] | $-0.716 \pm 0.049$ | $-0.707 \pm 0.046$ / $-0.712 \pm 0.065$ | $-0.715(48)$ / $-0.710(48)$ | $[-0.716, -0.699]$ |
| $\tilde{d}_{g4}^{(4)}$ [GeV$^{-3}$] | $+0.287 \pm 0.019$ | $+0.287 \pm 0.019$ / $+0.287 \pm 0.019$ | $+0.284(19)$ / $+0.285(19)$ | $[+0.284, +0.288]$ |
| $y_1$ [GeV$^{-2}$] | $+5.666 \pm 0.982$ | $+6.158 \pm 1.119$ / $+6.185 \pm 1.278$ | $+5.784(711)$ / $+6.132(571)$ | $[+4.825, +6.244]$ |
| $x_2$ [GeV$^{-4}$] | $-1.038 \pm 0.311$ | $-1.290 \pm 0.426$ / $-1.308 \pm 0.457$ | $-1.337(289)$ / $-1.673(310)$ | $[-1.813, -1.065]$ |

*Additional $u-d$ / $u+d$ updates from replacing 2-point sampling with curve-parameter invariants + direct $D_{u+d}$ lattice points:*
- $u-d$ Tier-1 slopes: $A_{2,0}^{v,(t)}: +0.078(6) \to +0.086(7)\;\mathrm{GeV}^{-2}$; $B_{2,0}^{v,(t)}: +0.170(24) \to +0.210(30)\;\mathrm{GeV}^{-2}$.
- $u+d$ 6p slopes & $D_{u+d}$: $A_{2,0}^{s,(t)}: +0.785(19) \to +0.756(25)\;\mathrm{GeV}^{-2}$; $B_{2,0}^{s,(t)}: -0.147(37) \to -0.308(41)\;\mathrm{GeV}^{-2}$ (with explicit $L^2$ $[0, 0.25]\;\mathrm{GeV}^2$ cross-check $-0.126(32)$ dipole / $-0.145(88)$ $z$-exp quantifying the $\mathcal{O}(t^2)$ truncation systematic); $C_2^{s,(0)}: -0.351(83) \to -0.264(112)$ ($Q^2\le 0.35$) / $-0.322(83)$ ($Q^2\le 0.42$); $y_1^s: +0.49(96) \to +1.85(1.54)\;\mathrm{GeV}^{-2}$ ($Q^2\le 0.35$) / $+0.82(92)\;\mathrm{GeV}^{-2}$ ($Q^2\le 0.42$).

---

## Request 3: Distinguish Dispersive Inputs at $138\;\mathrm{MeV}$ from Independent Pure-Lattice Chiral Extrapolations

**Reviewer request:**
> "Please label the total-channel D(0), A'(0) and J'(0) at 138 MeV as essentially the dispersive inputs of arXiv:2507.05375 that enter the fit at that same mass, not as independent extrapolations of the lattice data, or replace them with values obtained without those inputs (with their uncertainties)."

**What we changed:**
- Split the physical-point ($138.04\;\mathrm{MeV}$) results into **Table 2A (Total channel)** and **Table 2B (Quark channels)**, presenting **both**:
  1. **Genuine pure-lattice chiral extrapolations to $m_\pi = 138.04\;\mathrm{MeV}$ obtained WITHOUT any `2507.05375` dispersive inputs** (fitting `2310.08484` direct lattice points alone with 7p + naturalness priors $\sigma_{y_2}=15, \sigma_{x_1}=5$ and full EKM truncation errors, plus $Q^2 \le 0.42$ cross-check).
  2. **Dispersive-constrained joint-fit values**, explicitly labeled as *"dominated by `2507.05375` dispersive input at $138\;\mathrm{MeV}$"* (with raw `2507.05375` inputs printed alongside for transparency), while clearly identifying $s_D(138\;\mathrm{MeV})$ and the $169 \to 138.04\;\mathrm{MeV}$ chiral shifts as genuine ChPT predictions.

**Old vs New Total-Channel Physical-Point Values ($m_\pi = 138.04\;\mathrm{MeV}$):**
| Total Observable | Old Table 2 (unlabeled joint fit) | Raw `2507.05375` DR Input at $138\;\mathrm{MeV}$ | **New Pure-Lattice Extrapolation** (NO DR inputs; $Q^2\le 0.35$ / [$Q^2\le 0.42$]) | **New Joint Fit** (explicitly labeled DR-constrained) |
|---|---|---|---|---|
| $D(0)$ | $-3.389 \pm 0.295 \pm 0.065$ | $-3.380 \pm 0.345$ | $-3.202 \pm 0.873_{\mathrm{fit}+y_2} \pm 0.064_{\mathrm{EKM}}$ [$-3.227(657)$] | $-3.359 \pm 0.322 \pm 0.067$ *(DR input)* |
| $s_A = A'(0)$ [GeV$^{-2}$] | $+1.144 \pm 0.109 \pm 0.021$ | $+1.157 \pm 0.110$ | $+0.940 \pm 0.280_{\mathrm{fit}+x_1} \pm 0.021_{\mathrm{EKM}}$ [$+0.963(204)$] | $+1.126 \pm 0.102 \pm 0.020$ *(DR input)* |
| $s_J = J'(0)$ [GeV$^{-2}$] | $+0.626 \pm 0.035 \pm 0.064$ | $+0.629 \pm 0.036$ | $+0.392 \pm 0.366_{\mathrm{fit}} \pm 0.044_{\mathrm{EKM}}$ [$+0.388(373)$] | $+0.627 \pm 0.036 \pm 0.063$ *(DR input)* |
| $s_D = D'(0)$ [GeV$^{-2}$] | $-18.13 \pm 0.66 \pm 1.54$ | *(not an input)* | $-17.61 \pm 2.94_{\mathrm{fit}+y_2} \pm 1.44_{\mathrm{EKM}}$ [$-17.77(1.72)$] | $-18.12 \pm 1.35 \pm 1.54$ *(ChPT prediction)* |

---

## Additional Audit Corrections

During final verification of `SOLUTION.md` and `verify.py` against all primary arXiv `.tex` sources, we identified and resolved six additional mathematical, statistical, and bibliographic issues:
1. **Exact finite-$m_\pi$ $\mathcal{O}(p^4)$ curvature $\Delta A_{\mathrm{curv}}^{(4)}(t, m_\pi)$:** Replaced the approximate Feynman-parameter kernel previously used in `dA4_bub_curv` (which dropped finite-$m_\pi$ $D$-wave $\sigma^5$ threshold terms and lumped $c_2$ and $g_A^2$ together) with the exact closed-form $\mathcal{O}(p^4)$ curvature derived from $2\pi$ unitarity (`2411.13398` Supplementary Information) plus ADGP (`2006.05890`) Eqs. (18), (22). Verified to $4.86\times 10^{-17}$ against dispersive quadrature and to $3.9\times 10^{-8}$ against ADGP Eq. (22) at $m_\pi = 10^{-4}\;\mathrm{GeV}$. This improved the Joint fit ($\chi^2/\mathrm{dof}: 4.91/12 \to 4.82/12$), shifted Joint $x_2$ to $-1.290(426)\;\mathrm{GeV}^{-4}$ (Pure Lattice $-1.881(930)\;\mathrm{GeV}^{-4}$), and established exact RG running $\beta_{x_2} = -(c_2 m_N - 10 g_A^2)/(160\pi^2 F_\pi^2 m_N^2) = +1.087\;\mathrm{GeV}^{-4}$.
2. **Weight-free two-stage GLS in continuous-$L^2$ cross-check:** Removed the arbitrary relative weight (`w_int = 2.0`) previously used between DR and continuous-$L^2$ residuals, replacing it with exact Gauss–Markov two-stage GLS (invariant to both quadrature order and channel weights to $3.2\times 10^{-11}$).
3. **Exact linear least squares & augmented $\chi^2_{\mathrm{aug}}$:** Exploited exact affineness of all ChPT models in the fitted LECs to eliminate finite-difference Jacobian noise (making lattice-only and isoscalar null-space singular values machine zero, $\le 7.5\times 10^{-15}$), and reported augmented $\chi^2_{\mathrm{aug}} = \chi^2_{\mathrm{data}} + \chi^2_{\mathrm{prior}}$ consistently with $\mathrm{dof}_{\mathrm{aug}}$ for prior-regularized fits (`u+d` 9p: $\chi^2_{\mathrm{aug}}/\mathrm{dof} = 11.86/12$).
4. **$\Delta$-full SSE (`2312.09675`) $\pi N$-loop sign precision:** Clarified that $1 + \delta Z_N^\Delta = -0.6077 < 0$ already flips both $\partial D(0)/\partial c_8^\Delta$ and $\partial s_A/\partial c_9^\Delta$ before the small $\pi N$-loop terms (which enter with opposite relative signs: $-0.0362$ for $c_8^\Delta$, total factor $-0.6439$; $+0.0362$ for $c_9^\Delta$, total factor $-0.5716$).
5. **Tier-2 dataset hygiene:** Removed the linearly extrapolated `ETMC 2013` (`1303.5979` Tab. 5) $B_{20}(Q^2=0)$ points to avoid double-counting Tab. 9's finite-$Q^2$ $B_{20}$ data, and explicitly noted the unitary-matched mixed-action status of `0705.4295` / `2208.00980`, the bare status of the `2003.08486` Tab. 4 $23.7\%$ disconnected fraction, and the proxy correlations used for unplotted `2310.08484` $v_1, v_2$ $A, J$ channels.
6. **Equation-number & bibliographic corrections:** Corrected every equation number and citation against the official arXiv `.tex` sources (`2006.05890` Eq. (22); `2104.13954` Eq. (13); `2312.09675` Eqs. (6), (11), (12), (14), (16), (20); `1402.4979` Eqs. (47), (52)–(53) and exact title; `2507.05375` Sec. 4.2–4.3; separate 4-author citation for `2411.13398`; corrected authors/title/journal for `2208.00980` to Z. Fan, H.-W. Lin, M. Zeilbeck, Phys. Rev. D 107, 034505 (2023); exact titles/tables for `2607.20337`, `2003.08486`, `1808.08677`, `0705.4295`, `1001.3620`, `1812.08256`, `2107.10368`).
