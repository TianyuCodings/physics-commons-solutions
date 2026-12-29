# Changes Addressing Review Comments on Issue #11536 (`PC-000211`)

This revision addresses all three numbered reviewer requests on `OpenRSI-Foundation/physics-commons#11536` (`pc-intake:revision-1`), updates both `SOLUTION.md` and `verify.py` consistently, and fixes three minor verification inaccuracies identified during our audit.

---

## Point 1: Conditional lower bounds at $x = 9.30 \times 10^{-4}$, withdrawal of the hybrid interval $[0.559, 0.845]$, and comparison with CMS $R_g^{\mathrm{Pb}} = 0.55 \pm 0.12\;\text{(stat)} \pm 0.02\;\text{(syst)}$

### Reviewer Request
> 1. Please present the lower bounds as conditional, stating that they are evaluated at x = 9.3e-4 and depend on the KLP model and slope, the EPPS21 quark singlet, assumed large-x caps for the linear-programming values and, for the evolved values, the EPPS21 central gluon at x >= 0.05; withdraw the "combined physical bound" [0.559, 0.845], whose upper end is a 90% fit limit, and compare with the CMS value R_g^Pb = 0.55 +- 0.12 (stat) +- 0.02 (syst) (arXiv:2604.05814), which lies just below your floor.

### How Addressed
- **All lower bounds reframed as conditional**: Removed all "model-independent" and "unconditional" labels in `SOLUTION.md` (`Result §1`, `Claim`, `Which open part`, `Derivation §2`, `Comparison`) and `verify.py` (`Section [2]`). Explicitly state upfront that all tabulated lower bounds are evaluated at the evolution grid node **$x = 9.30 \times 10^{-4}$** (index 47 of the 96-point log-grid; spline interpolation to exact $x = 1.00 \times 10^{-3}$ shifts $^{208}\mathrm{Pb}$ `ev(KLPs)` from `0.5589` to `0.5602`, and to $x_{\mathrm{LO}}(W=217.92\;\mathrm{GeV}) = 1.88 \times 10^{-3}$ gives `0.5722`) and depend explicitly on:
  - linear 2-loop $\overline{\mathrm{MS}}$ DGLAP evolution from $Q_0^2 = 2.4\;\mathrm{GeV}^2$, gluon positivity ($G_A \ge 0$), and the `CT18ANLO` free-proton baseline;
  - the `EPPS21` central nuclear quark singlet $\Omega_A(z, 2.4\;\mathrm{GeV}^2)$ (with $^{131}\mathrm{Xe}$ $A^{1/3}$-interpolated between $^{56}\mathrm{Fe}$ and $^{197}\mathrm{Au}$);
  - the Woods–Saxon KLP geometric unitarity model (`arXiv:0811.2210`, Eqs. 9–10) and assumed Pomeron slope ($\alpha' = 0.25$ soft vs. $0.116\;\mathrm{GeV}^{-2}$ hard);
  - the `EPPS21` central gluon momentum fraction $M_{g,A}$ and assumed large-$x$ upper caps (`1.20/1.35/1.50` nominal, audited through `uncapped`) for `LP(pos+cap)` and `LP(KLP+cap)`;
  - matching to the `EPPS21` central nuclear gluon at $x \ge 0.05$ for `ev(KLPs)` and `ev(KLPh)`.
- **New $x \ge 0.05$ gluon matching sensitivity audit added (`verify.py` Section `[2]`, `SOLUTION.md` Result §1)**: At $^{208}\mathrm{Pb}$ ($x = 9.30 \times 10^{-4}, Q^2 = 22.4\;\mathrm{GeV}^2$), scaling `EPPS21` central $G_{\mathrm{Pb}}(x \ge 0.05)$ by $0.85$ / $1.15$ shifts `ev(KLPs)` from `0.5589` to **`0.5306` / `0.5873`** ($\pm 0.0283$); replacing $G_{\mathrm{Pb}}(x \ge 0.05)$ with the free-proton gluon $G_p$ gives **`0.5391`**; setting $G_{\mathrm{Pb}}(x \ge 0.05) = 0$ reproduces `KLP(nocap) = 0.3701`. (Along with the existing $-10\%$ quark-singlet shift: `ev(KLPs)` `0.5589 -> 0.5363`.)
- **Hybrid "combined physical bound" $[0.559, 0.845]$ completely withdrawn**: Deleted from `SOLUTION.md` (`Result §4`) and never constructed anywhere in `SOLUTION.md` or `verify.py`. Conditional theoretical lower bounds (Section 1) and 90% CL statistical fit posteriors (Section 4) are reported strictly separately.
- **Explicit quantitative comparison with CMS `arXiv:2604.05814` Table 2 ($R_g^{\mathrm{Pb}} = 0.55 \pm 0.12\;\text{(stat)} \pm 0.02\;\text{(syst)}$)** added in `SOLUTION.md` (`Result §1`, `Comparison`) and `verify.py` (`Sections [2], [4], [5]`):
  - CMS's central value **$0.55$** lies just below our conditional `ev(KLPs) = 0.5589` by $-0.0089$ (**$-0.07\sigma$** of CMS's $\pm 0.122$ experimental error; $-0.23\sigma$ below `LP(KLP+cap) = 0.5775`; $-0.27\sigma$ below `ev(KLPh) = 0.5828`), and well above `q-only = 0.2259`, `KLP(nocap) = 0.3701`, and `LP(pos+cap) = 0.4774`.
  - Under Kryshen's HERA IA baseline (`278.4 nb` vs. CMS implied `213.8 nb`), CMS's $\sigma(\gamma\mathrm{Pb}\to\Upsilon\mathrm{Pb}) = 64.68 \pm 27.66\;\mathrm{nb}$ rescales to $R_g^{\mathrm{Pb}} = 0.482 \pm 0.103$ ($-0.75\sigma$ below `0.5589`).
  - Crucially, CMS extracts $R_g^{\mathrm{Pb}} \equiv \sqrt{\sigma^{\mathrm{data}}/\sigma^{\mathrm{IA}}}$ at LO, whereas in exact NLO $\overline{\mathrm{MS}}$ at $W = 217.92\;\mathrm{GeV}, \mu = m_b$, our evolved KLP-soft floor (`Rg(9.30e-4, 22.4) = 0.5589`) predicts **$\sqrt{R'R} = 0.5275$** (already *below* CMS's $0.55$; KLP-hard gives $0.5545$), because the NLO convolution shifts $\sqrt{R'R}$ down by $\approx -0.031$ relative to $R_g^{\mathrm{Pb}}$ (plus $-2.5\%$ to $-3.3\%$ from Shuvaev skewness). Combined with CMS's $\pm 0.122$ experimental uncertainty and the conditional sensitivity (`0.5306`–`0.5391`), CMS's measurement is fully consistent with the conditional floor.

---

## Point 2: Withdrawal of the LO-IA $J/\psi \to \Upsilon$ evolution test and linear-vs-nonlinear discrimination claims

### Reviewer Request
> 2. Please withdraw or redo the J/psi to Upsilon evolution test: it uses LO impulse-approximation J/psi suppression values as the initial NLO gluon, although your write-up finds that this identification is biased upward by 0.25 to 0.45 for x from 1e-3 to 2e-2, so the stated incompatibility with linear DGLAP and resolution of the evolution tension do not follow; your linear run from the KLP floor (0.278) also agrees with CMS, so no linear versus nonlinear discrimination is shown.

### How Addressed
- **Withdrawn**: Completely removed the LO-IA $J/\psi \to \Upsilon(1S)$ DGLAP and GLR–MQ evolution runs (`ALICE+CMS J/psi + DGLAP` [$0.7670$], `ALICE+CMS -1sigma + DGLAP` [$0.7123$], `ATLAS 2025 midrap + DGLAP` [$0.8014$], and `ALICE+CMS J/psi + GLR(1.25)` [$0.5477$]) from `verify.py` (`Section [5]`) and `SOLUTION.md` (`Result §3`, `Claim`, `Which open part`, `Derivation §3`, `Comparison`). Withdrew all claims of "incompatibility with linear DGLAP ($>6.5\sigma$ / $>4.2\sigma$)", "resolution of the $J/\psi \to \Upsilon$ evolution paradox/tension", and "linear DGLAP vs. nonlinear GLR–MQ discrimination".
- **Added NLO $J/\psi$ insensitivity test (`verify.py` Section `[3]`, `SOLUTION.md` Result §3)**: Computed exact NLO $J/\psi$ $\sqrt{R'R}$ across all 9 `ALICE 2023` energies directly for the conditional KLP-soft floor initial condition (`Rg(9.30e-4, 2.4) = 0.2278`), finding $\sqrt{R'R}(W = 124.69\;\mathrm{GeV}) \in [0.6985, 0.7712]$ across $\mu \in [1.55, 3.10]\;\mathrm{GeV}$ (straddling ALICE 2023 $0.6427$ and ATLAS 2025 $0.755$, and consistent with EMD-veto-corrected $J/\psi$ in `arXiv:2604.19879`). Because quark dominance ($65\text{--}74\%$) and LO/NLO gluon cancellation ($2.79\times$ scale swing) wash out small-$x$ gluon sensitivity at NLO, coherent $J/\psi$ cannot pin down the initial $\overline{\mathrm{MS}}$ gluon at $Q_0^2 = 2.4\;\mathrm{GeV}^2$ for a $J/\psi \to \Upsilon$ evolution test.
- **Reframed Section `[5]` as a scheme-consistent NLO $\Upsilon(1S)$ evolution benchmark (explicitly establishing NO discrimination)**: Kept only scheme-consistent $\overline{\mathrm{MS}}$ NLO initial conditions (`Zero gluon (x<0.05)`, `KLP soft floor`, `KLP hard floor`, `EPPS21 central` with both linear DGLAP and nonlinear GLR–MQ $r_0 = 1.25, 1.12\;\mathrm{fm}$). Explicitly computed pulls vs. CMS $S_\Upsilon(|y|<1) = 0.25 \pm 0.07$:
  - `KLP soft floor + DGLAP`: $S_\Upsilon(|y|<1) = 0.2782$ ($[0.2299, 0.3306]$), pull **$+0.40\sigma$** ($0.32\sigma$ with $\pm 20\%$ log-normal IA) — agrees directly with CMS.
  - `KLP hard floor + DGLAP`: $S_\Upsilon(|y|<1) = 0.3074$ ($[0.2583, 0.3584]$), pull **$+0.82\sigma$** ($0.63\sigma$ with log-normal IA).
  - `EPPS21 central + GLR(1.25 / 1.12)`: $S_\Upsilon(|y|<1) = 0.3969 / 0.3736$, pulls $1.47\sigma / 1.26\sigma$ with log-normal IA.
  - Concluded explicitly in `Result §3`, `Claim`, `Which open part`, and `Comparison` that **current data do not exclude linear NLO DGLAP and do not discriminate between strong linear-DGLAP shadowing and nonlinear GLR–MQ recombination**.

---

## Point 3: Correction of the `nNNPDF3.0` uncertainty-narrowing statement (separating positivity filtering from the $\sim 10\%$ CMS data reduction)

### Reviewer Request
> 3. Please correct the statement that the CMS datum makes the nNNPDF3.0 result 26% narrower: in your embedded replicas the 90% width at x = 1e-3, Q^2 = 22.4 GeV^2 is about 0.136 before filtering, 0.112 after positivity filtering alone and 0.100 after adding the data, so the data account for only about a 10% reduction relative to the filtered prior.

### How Addressed
- **Corrected all statements** in `SOLUTION.md` (`Result §4`, `Claim`, `Derivation §4`, `Comparison`) and added explicit three-stage width calculations and assertions in `verify.py` (`Sections [6] and [7]`).
- **Exact three-stage 90% CL width decomposition at $^{208}\mathrm{Pb}$, $x = 10^{-3}$**:

| $Q^2\;[\mathrm{GeV}^2]$ | Raw prior (all 200) | Positivity-filtered prior (155, *no CMS data*) | Positivity-filtered + CMS Fit I (GK) | Filter-only change (raw $\to$ pos) | **Data-only change (pos $\to$ pos+CMS)** | Combined change (raw $\to$ pos+CMS) | Unfiltered all 200 + CMS Fit I (data-only) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| $2.4$ | $0.4695$ | $0.3920$ | $0.3450$ | $-16.5\%$ | **$-12.0\%$** | $-26.5\%$ | $0.5121$ ($+9.1\%$ wider) |
| **$22.4$** | **$0.1355$ ($\approx 0.136$)** | **$0.1119$ ($\approx 0.112$)** | **$0.1004$ ($\approx 0.100$)** | **$-17.4\%$** | **$-10.3\%$ ($\approx -10\%$)** | $-25.9\%$ | $0.1253$ ($-7.5\%$) |
| $100.0$ | $0.1010$ | $0.0858$ | $0.0781$ | $-15.0\%$ | **$-9.0\%$** | $-22.7\%$ | $0.0895$ ($-11.4\%$) |

- Also reported the KLP-filtered decomposition at $Q^2 = 22.4\;\mathrm{GeV}^2$ (`KLP-prior` $120/200$: width `0.1087`, $-19.8\%$ filter $\to$ `KLP+CMS`: width `0.0960`, $-11.7\%$ data) and added the `nNNPDF3.0 pos-prior` column alongside `pos+FitI` across all six nuclei in `verify.py` Section `[7]`.

---

## Additional Verification Fixes Made During Audit
1. **Eskola et al. (`arXiv:2303.03007`) figure reference**: Fixed `Fig. 6` $\to$ **`Fig. 7`** in `SOLUTION.md` (`Derivation §3`, `Comparison`) and `verify.py` (`Section [4]`), since Fig. 7 displays the data-driven $d\sigma/dy$ predictions while Fig. 6 displays the Re/Im decomposition of standard NLO.
2. **Fit II $\chi^2$ labeling**: Fixed `chi2/17 326.4->184.7` $\to$ **`chi2(17 pts) 326.4->184.7 (chi2/17=10.86)`** (and `nNNPDF3.0` **`chi2(17 pts) -> 42.1 (chi2/17=2.47)`**) in `SOLUTION.md` (`Result §4`) and `verify.py` (`Section [6]`), since `184.7` and `42.1` are total $\chi^2$ values over 17 data points rather than reduced $\chi^2/N_{\mathrm{dat}}$.
3. **Sources & GitHub record**: Pruned `## Sources` strictly to the 21 directly opened and verified sources in this session, updated `nCTEQ26` (`arXiv:2610.13633`) comparison wording to directly verified text from §III and §V.1, and noted our open Issue `#11536` in `Comparison §1`.
