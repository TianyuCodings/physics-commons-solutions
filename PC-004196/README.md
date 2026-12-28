# PC-4196: Origin of the remaining two-pion cross-section differences around the ρ resonance

# Origin of the Remaining Two-Pion Cross-Section Differences Around the $\rho$ Resonance (PC-4196)

## Result

We perform a unified, covariance-aware dispersive and radiative-correction decomposition of all high-precision $e^+e^- \to \pi^+\pi^-(\gamma)$ measurements in the $\rho(770)$ region ($0.60\text{--}0.90\ \mathrm{GeV}$)—including the November 2026 BaBar ISR measurement (`arXiv:2611.04621`) alongside CMD-3 (`arXiv:2302.08834`), BaBar-09/12 (`arXiv:0908.3589`, `1205.2228`), KLOE08/10/12 and KLOE-combined (`arXiv:1711.03085`, full official $85\times 85$ and $195\times 195$ covariances), BESIII (`arXiv:1507.08188`, `2009.05011`), SND20 (`arXiv:2004.00263`), CMD-2 (`hep-ex/0610021`), and SND06 (`hep-ex/0605013`)—all standardized to a strictly common bare, FSR-inclusive convention (NSK v2.9 vacuum polarization $|1-\Pi(s)|^2$ + exact NLO scalar-QED FSR factor $1 + \frac{\alpha}{\pi}\eta_{2\pi}(s)$). Every result is reproduced with zero external files or network calls by [`verify.py`](file:///workspace/submission/PC-004196/verify.py).

Our six main findings identify which effects do and do not account for the residual energy-dependent differences, isolate the exact loci of irreconcilable inconsistency, and provide the maximal compatible exclusive spectra and covariances:

1. **VP/FSR conventions and 2024–2026 radiative corrections are ruled out as the origin of the tensions.**
   - Re-undressing KLOE-combined $|F_\pi|^2$ with NSK v2.9 VP + exact sQED $\eta_{2\pi}(s)$ shifts $a_\mu^{\pi\pi}[0.60, 0.8832]\ \mathrm{GeV}$ by only $+0.06 \times 10^{-10}$ ($+0.017\%$, from $361.80$ to $361.86\times 10^{-10}$; maximum bin shift $-0.206\%$ at $s=0.615\ \mathrm{GeV}^2$). For BESIII on $[0.60, 0.90]\ \mathrm{GeV}$, re-undressing shifts $a_\mu^{\pi\pi}$ by $+0.62 \times 10^{-10}$ ($+0.169\%$, dominated by 1-decimal rounding of published $|F_\pi|^2$). Convention mismatches account for $<3\%$ of the $18.8\times 10^{-10}$ CMD-3 vs KLOE gap.
   - Incorporating the exact 2026 NLO structure-dependent GVMD / dispersive FsQED radiative-return shifts (`arXiv:2603.13171`, `arXiv:2607.24642`: $+0.05\%$ KLOE-comb, $-0.18\%$ BESIII, $-0.04\%$ BaBar) changes the 7-experiment universal-form-factor fit in $[0.60, 0.90]\ \mathrm{GeV}$ from $\chi^2/\mathrm{dof} = 776.90/448$ ($p = 4.89\times 10^{-20}$) to $774.35/448$ ($p = 8.44\times 10^{-20}$, $\Delta\chi^2 = -2.55$). Even shifting both KLOE-comb and BESIII upward simultaneously by the full $+1.0\%$ NNLO MC generator-spread upper bound summarized in WP25 (`arXiv:2505.21476`, Sec. 2.2–2.3) leaves $\chi^2/\mathrm{dof} = 714.54/448$ ($p = 1.51\times 10^{-14}$) and a residual KLOE-comb deficit of $-3.98 \pm 0.35\%$ vs CMD-3.

2. **Nested nuisance-parameter decomposition proves the discrepancy splits into a dominant overall normalization offset plus localized experimental shape defects in KLOE and SND20.**
   - Across all 7 datasets in $[0.60, 0.90]\ \mathrm{GeV}$ ($N = 456$):
     - **M0 (universal $F_\pi^V$, common VP+FSR):** $\chi^2/\mathrm{dof} = 776.90/448 = 1.734$ ($p = 4.89\times 10^{-20}$).
     - **M1 (+ overall scale $\lambda_e$, $+6$ parameters):** $\chi^2/\mathrm{dof} = 565.57/442 = 1.280$ ($p = 6.06\times 10^{-5}$, $\Delta\chi^2 = -211.3$, **64.2%** of the total reducible $\chi^2$ between M0 and M4). Relative to CMD-3, fitted scales are BaBar-09 $-2.21 \pm 0.58\%$, CMD-2 $-2.29 \pm 0.85\%$, SND20 $-3.75 \pm 0.70\%$, SND06 $-3.93 \pm 1.28\%$, BESIII $-4.75 \pm 0.95\%$, and KLOE-comb $-4.93 \pm 0.35\%$. Five of the seven datasets already fit well; only **KLOE-comb** ($93.2/45$) and **SND20** ($82.0/32$) fail.
     - **M2 (+ CM energy shift $\delta\sqrt{s}_e$, $+6$ parameters):** $\chi^2/\mathrm{dof} = 526.03/436 = 1.206$ ($p = 1.97\times 10^{-3}$, $\Delta\chi^2 = -39.5$), with small physical shifts $|\delta\sqrt{s}_e| \le 0.46\ \mathrm{MeV}$.
     - **M3 (+ linear energy slope $\alpha_e$, $+6$ parameters):** $\chi^2/\mathrm{dof} = 480.89/430 = 1.118$ ($p = 4.51\%$, $\Delta\chi^2 = -45.1$), driven by a $+22.1 \pm 4.2\ \%/\mathrm{GeV}$ ($5.3\sigma$) positive tilt in SND20 (cutting SND20 $\chi^2$ from $80.2$ to $56.3/32$) and smaller positive tilts in BESIII ($+17.8 \pm 6.9\ \%/\mathrm{GeV}$), CMD-2 ($+13.5 \pm 6.9$), SND06 ($+10.8 \pm 4.9$), and BaBar-09 ($+6.9 \pm 2.9$).
     - **M4 (+ per-experiment $\rho\text{--}\omega$ interference $\epsilon_{\omega,e}$, $+12$ parameters):** $\chi^2/\mathrm{dof} = 447.74/418 = 1.071$ ($p = 15.2\%$, $\Delta\chi^2 = -33.2$), cutting KLOE-comb from $76.0$ to $56.9/45$ while exposing a negative KLOE-comb slope ($-10.9 \pm 3.5\ \%/\mathrm{GeV}$).
   - Excluding BaBar-09 completely (6 datasets with 100% verbatim published covariances, $N = 306$) yields the exact same hierarchy: M0 $620.07/298$ ($p = 8.99\times 10^{-25}$) $\to$ M1 $415.99/293$ ($\Delta\chi^2 = -204.1$) $\to$ M2 $377.37/288$ ($\Delta\chi^2 = -38.6$) $\to$ M3 $337.91/283$ ($\Delta\chi^2 = -39.5$) $\to$ M4 $310.56/273$ ($p = 5.85\%$).

3. **A $\delta E_\omega$ vs $\delta E_\rho$ consistency test falsifies beam-energy miscalibration as the origin of the energy-dependent slopes.**
   - Holding the CMD-3 reference $F_\pi^V(s)$ fixed, comparing the CM energy shift extracted from the sharp $\rho\text{--}\omega$ cliff ($\delta E_\omega$ in $[0.755, 0.810]\ \mathrm{GeV}$) against that from the $\rho$ flanks ($\delta E_\rho$ in $[0.60, 0.765] \cup [0.800, 0.90]\ \mathrm{GeV}$) yields a **$-5.00\sigma$ internal contradiction in SND20** ($\delta E_\omega = +0.14 \pm 0.06\ \mathrm{MeV}$ vs $\delta E_\rho = -1.24 \pm 0.27\ \mathrm{MeV}$; flank slope $+19.4 \pm 4.2\ \%/\mathrm{GeV}$), with the same sign in CMD-2 ($-2.33\sigma$; slope $+14.2 \pm 6.8\ \%/\mathrm{GeV}$) and BESIII ($-1.60\sigma$; slope $+18.0 \pm 6.2\ \%/\mathrm{GeV}$). Conversely, KLOE08 exhibits a **$-7.6 \pm 2.1\ \%/\mathrm{GeV}$ ($-3.6\sigma$) negative flank slope** absent in KLOE10 ($-1.0 \pm 3.5$) and KLOE12 ($-4.0 \pm 4.0$). Energy-dependent efficiency/acceptance/background tilts—not beam-energy offsets—drive the residual slopes.

4. **Exact $195\times 195$ KLOE08+10+12 audit uncovers three concrete internal KLOE artifacts alongside a uniform $-5.7\%$ overall scale deficit.**
   - Using the full official INFN $195\times 195$ statistical and systematic covariance matrices, KLOE08+10+12 are internally inconsistent in $[0.60, 0.90]\ \mathrm{GeV}$ ($\chi^2/\mathrm{dof} = 202.98/127$, $p = 2.13\times 10^{-5}$).
   - (i) **Internal $-0.54 \pm 0.13\ \mathrm{MeV}$ ($-4.2\sigma$) KLOE10 vs KLOE08 energy shift** ($\Delta\chi^2 = -18.4$). Combining these shifted, positively correlated spectra via generalized least squares (`arXiv:1711.03085`) creates a **bipolar GLS overshoot across the $\rho\text{--}\omega$ cliff**: at $s = 0.605\ \mathrm{GeV}^2$, `KLOE-comb = 1228.97 nb` lies **$-25.41\ \mathrm{nb}$ ($-2.0\%$) below the lowest** of KLOE08/10/12 (`1263.66, 1265.34, 1254.38 nb`), while at $s = 0.615\ \mathrm{GeV}^2$, `KLOE-comb = 950.47 nb` lies **$+20.77\ \mathrm{nb}$ ($+2.2\%$) above the highest** (`900.64, 929.70, 916.41 nb`), pulling KLOE-comb in $[0.75, 0.78]\ \mathrm{GeV}$ ($67.22$) below every individual input ($67.75, 67.66, 67.73$). This explains why M4's per-experiment $\rho\text{--}\omega$ parameter absorbs $\Delta\chi^2 = -19.1$ specifically in `KLOE-comb`.
   - (ii) **Two single-bin KLOE08 outliers** at $s = 0.495\ \mathrm{GeV}^2$ ($\Delta\chi^2 = +15.0$) and $s = 0.565\ \mathrm{GeV}^2$ ($\Delta\chi^2 = +13.7$).
   - (iii) Replacing `KLOE-comb` with the exact correlated 9-block split-KLOE global fit (dropping both KLOE08 outliers and allowing free per-dataset scales, $\delta E$, and slopes) confirms that **all three KLOE analyses share an identical overall deficit vs CMD-3** (KLOE08 $-5.62 \pm 0.80\%$, KLOE10 $-5.75 \pm 0.78\%$, KLOE12 $-5.68 \pm 0.56\%$), while residual KLOE shape tension persists ($\chi^2/N = 184.8/133$; global $590.92/512$, $p = 8.88\times 10^{-3}$).

5. **First quantitative dispersive and cross-feed audit of the November 2026 BaBar ISR result (`arXiv:2611.04621`) exposes a hidden peak-vs-wings shape inversion relative to CMD-3.**
   - Although BaBar-26 agrees with CMD-3 within $0.9\sigma$ on the $\rho$ core $[0.60, 0.8832]\ \mathrm{GeV}$ ($376.9 \pm 2.9$ vs $380.62 \pm 2.98$, $\Delta = -3.72$, $-0.98\%$) and within $0.06\sigma$ on the full CMD-3 range $[0.32698, 1.199168]\ \mathrm{GeV}$ ($520.7 \pm 4.81$ vs $520.36 \pm 4.13$, $\Delta = +0.34$), subtracting reveals a **$+4.06 \times 10^{-10}$ ($+2.91\%$) BaBar-26 excess in the complementary wings** ($143.80$ vs $139.74 \pm 1.26$).
   - Consequently, the Wings/Core ratio $R_{\mathrm{W/C}} = 0.38153$ in BaBar-26 exceeds CMD-3 ($0.36715 \pm 0.00118$) by **$+3.92\%$** (and BaBar-09 $0.36976$ by $+3.18\%$). Using the inter-window correlations implied by BaBar-26 Table 1 ($\rho_{\mathrm{stat}} \approx +0.291$, $\rho_{\mathrm{syst}} \approx +0.873 \implies \rho_{\mathrm{CW}} \in [0.55, 0.70]$), this peak-vs-wings inversion represents a **$+2.46\sigma$ to $+3.04\sigma$ shape tension** with CMD-3 (2D Core+Wings $\chi^2 = 7.55\text{--}11.98$ for $2\ \mathrm{dof}$, $p = 2.30\%\text{--}0.25\%$).
   - Across $N = 1000$ valid zero-free dispersive Omnès curves ($\delta_1^1(0.8\ \mathrm{GeV}) \in [108^\circ, 112^\circ]$, no zeros inside $|z|<0.92$, $\langle r_\pi^2 \rangle \in [0.41, 0.45]\ \mathrm{fm}^2$, $I_{\mathrm{core}} \in [355, 390]$), the threshold-to-core ratio is strictly bounded to $I[0.30, 0.50]/I[0.60, 0.8832] \in [0.14429, 0.16011]$ (median $0.15203 \to 57.30$, maximum $60.35$ for $I_{\mathrm{core}} = 376.9$), whereas BaBar-26 observes $60.70/376.90 = \mathbf{0.16105}$ ($60.7 \pm 2.20$), lying above the entire zero-free dispersive corridor.
   - BaBar-26's own $\mu^+\mu^-$/QED calibration (`Table MeV100_p0`) exhibits a **$+11.44 \pm 2.87$ per mil ($+3.98\sigma$ stat-only; $+11.49 \pm 3.09$ per mil, $+3.72\sigma$ adding bin systematics conservatively as uncorrelated)** step between $[0.21, 0.75]\ \mathrm{GeV}$ ($-12.01$ per mil) and $[0.75, 1.35]\ \mathrm{GeV}$ ($-0.56$ per mil). Fitting BaBar-26 $-$ BaBar-09 across the three disjoint Table 1 windows (`[0.3, 0.5]`, `[0.5, 1.0]`, `[1.0, 1.4]`) with a constant scale shift plus $\mu\to\pi$ angular-template cross-feed gives $\delta_{\mathrm{scale}} = +1.69 \pm 1.21\%$ and $\varepsilon_{\mu\to\pi} = +1.05 \pm 0.73\%$ ($\chi^2/\mathrm{dof} = 1.41/1$, $p = 0.235$)—quantitatively matching the sign and $\sim 1.2\%$ magnitude of the low-mass $\mu\mu$/QED deficit as a consistent diagnostic hypothesis (subject to future release of bin-by-bin BaBar-26 data).

6. **Maximal compatible exclusive spectra, covariances, and RBC/UKQCD intermediate Euclidean window $a_\mu^W[0.60, 0.90]$.**
   - **Regime S1 (maximal strictly compatible unscaled cluster: `BaBar-09 + BESIII + CMD-2 + SND06`, $N = 259$):** Fits a single unscaled dispersive $F_\pi^V(s)$ with $\chi^2/\mathrm{dof} = 261.33/251 = 1.041$ ($p = 31.4\%$; scale pull $\Delta\chi^2_{\mathrm{scale}} = 6.16/3$, $p = 10.4\%$) and $\chi^2/\mathrm{dof} = 235.77/248$ ($p = 70.1\%$) allowing tiny $\delta\sqrt{s}_e$, yielding $a_\mu^{\pi\pi}[0.60, 0.8832] = 369.16 \pm 1.48$ (M0; conservative inverse-variance scale error $\pm 1.68$; $+\delta E$: $368.59 \pm 1.49$), $a_\mu^{\pi\pi}[0.60, 0.90] = 374.56 \pm 1.50$ ($+\delta E$: $373.99 \pm 1.51$), and $a_\mu^W[0.60, 0.90] = 119.18 \pm 0.48$ ($+\delta E$: $118.99 \pm 0.48$).
   - **Regime S2 (maximal shape-compatible cluster: `CMD-3 + BaBar-09 + BESIII + CMD-2 + SND06`, $N = 379$):** Completely compatible in spectral shape once overall normalization ($\Delta\chi^2_{\mathrm{scale}} = 46.72/4$, $p = 1.74\times 10^{-9}$) and sub-MeV $\delta\sqrt{s}_e$ are freed: **$\chi^2/\mathrm{dof} = 364.18/363 = 1.003$ ($p = 47.3\%$)** (confirmed on the 4 verbatim-covariance experiments excluding BaBar-09: $213.94/215 = 0.995$, $p = 50.8\%$). We provide the exact 8-sub-window universal shape fractions $f_k = I_k / I_{[0.60, 0.8832]}$ (0.004–0.016% precision), their full $8\times 8$ shape correlation matrix, exact dimensionless ratios $f_{[0.60, 0.90]} = 1.014375 \pm 0.000045$ and $f_W = 0.322571 \pm 0.000039$, and conservatively anchored spectra preserving full experimental normalization uncertainties (avoiding the WP25 Sec. 2.1.1 dispersive fit-error shrinkage):
     - S2 (CMD-3 anchor $380.60 \pm 3.00$): $a_\mu^{\pi\pi}[0.60, 0.90] = 386.07 \pm 3.04$, $a_\mu^W[0.60, 0.90] = 122.77 \pm 0.97$ ($+6.24 \times 10^{-10}$, $+5.3\sigma$ above direct KLOE-comb $116.53 \pm 0.67$).
     - S2 (BaBar-26 anchor $376.90 \pm 2.90$): $a_\mu^{\pi\pi}[0.60, 0.90] = 382.32 \pm 2.94$, $a_\mu^W[0.60, 0.90] = 121.58 \pm 0.94$ ($+5.04 \times 10^{-10}$, $+4.4\sigma$ above KLOE-comb).
     - S2 (BaBar 09+26 anchor $374.00 \pm 2.60$): $a_\mu^{\pi\pi}[0.60, 0.90] = 379.38 \pm 2.64$, $a_\mu^W[0.60, 0.90] = 120.64 \pm 0.84$ ($+4.11 \times 10^{-10}$, $+3.8\sigma$ above KLOE-comb).
     - S2 (S1 inv-var anchor $368.59 \pm 1.68$): $a_\mu^{\pi\pi}[0.60, 0.90] = 373.89 \pm 1.70$, $a_\mu^W[0.60, 0.90] = 118.90 \pm 0.54$ ($+2.36 \times 10^{-10}$, $+2.8\sigma$ above KLOE-comb).

## Claim

partial result

## Which open part

Physics Commons problem **PC-4196** asks to:
1. *"Identify which experimental or radiative-correction effects account for the residual energy-dependent differences using a common convention for vacuum polarization and final-state radiation"*, and
2. *"obtain a compatible exclusive spectrum and covariance or demonstrate where the datasets remain inconsistent."*

This submission resolves and quantifies the convention, radiative-correction, energy-calibration, internal-KLOE, and shape-vs-normalization decomposition across all published $e^+e^- \to \pi^+\pi^-(\gamma)$ datasets through December 2026 (including the first dispersive and peak-vs-wings audit of `arXiv:2611.04621`), constructs the maximal unscaled (`S1`) and shape-compatible (`S2`) exclusive spectra with exact sub-window covariances and RBC/UKQCD $a_\mu^W$ projections, and demonstrates explicitly where irreconcilable incompatibilities remain (the global normalization offset between CMD-3/BaBar-26 and KLOE/BESIII/pre-CMD-3 scans, the internal KLOE08+10+12 artifacts and uniform $-5.7\%$ deficit, SND20's $+19.4\ \%/\mathrm{GeV}$ non-calibration tilt, and the BaBar-26 wings/core excess).

We classify this as a **partial result** rather than a full solution because identifying the underlying detector-level origin of the remaining $\sim 5\%$ absolute normalization offset between CMD-3/BaBar-26 and KLOE/BESIII—and performing a full bin-by-bin dispersive fit to BaBar-26—requires internal experimental re-analyses (luminosity, pion tracking/PID/acceptance efficiencies, and raw unfolding matrices) and public release of BaBar-26's binned spectrum and covariance matrix, which `arXiv:2611.04621` explicitly withholds.

## Derivation

### 1. Common Bare, FSR-Inclusive Convention and VP/FSR Audit

The leading-order hadronic vacuum polarization contribution to $a_\mu$ from $e^+e^- \to \pi^+\pi^-(\gamma)$ is
$$
a_\mu^{\pi\pi}[E_{\min}, E_{\max}] = \frac{1}{4\pi^3} \int_{E_{\min}^2}^{E_{\max}^2} ds\, K(s)\, \sigma^0_{\pi\pi(\gamma)}(s),
$$
with the exact QED kernel
$$
K(s) = \frac{x^2}{2}(2 - x^2) + \frac{(1+x^2)(1+x)^2}{x^2}\!\left(\ln(1+x) - x + \frac{x^2}{2}\right) + \frac{1+x}{1-x}\,x^2\ln x, \quad x = \frac{1-\beta_\mu}{1+\beta_\mu}, \quad \beta_\mu = \sqrt{1 - \frac{4m_\mu^2}{s}}.
$$
All energy-scan datasets published as dressed, FSR-excluded $|F_\pi(s)|^2$ (CMD-3, SND20, CMD-2, SND06) are mapped onto the strictly common bare, FSR-inclusive cross section via
$$
\sigma^0_{\pi\pi(\gamma)}(s) = \frac{\pi\alpha^2}{3s}\beta_\pi^3(s)\,\left|F_\pi^{\mathrm{dressed}}(s)\right|^2 \,|1 - \Pi_{\mathrm{NSK}}(s)|^2 \left(1 + \frac{\alpha}{\pi}\eta_{2\pi}(s)\right),
$$
using the official NSK v2.9 vacuum polarization table (`vpol_all_bare_sum_v2.9.dat`) and the exact NLO point-like scalar-QED FSR factor $\eta_{2\pi}(s)$ (with $\beta_\pi = \sqrt{1-4m_\pi^2/s}$):
$$
\eta_{2\pi}(s) = \frac{3(1+\beta_\pi^2)}{2\beta_\pi^2} - 4\ln\beta_\pi + 6\ln\frac{1+\beta_\pi}{2} + \frac{1+\beta_\pi^2}{\beta_\pi} F(\beta_\pi) - \frac{(1-\beta_\pi)(3+3\beta_\pi-7\beta_\pi^2+5\beta_\pi^3)}{4\beta_\pi^3}\ln\frac{1+\beta_\pi}{1-\beta_\pi},
$$
where $F(\sigma) = -4\,\mathrm{Li}_2(\sigma) + 4\,\mathrm{Li}_2(-\sigma) + 2\ln\sigma\ln\frac{1+\sigma}{1-\sigma} + 3\,\mathrm{Li}_2\!\left(\frac{1+\sigma}{2}\right) - 3\,\mathrm{Li}_2\!\left(\frac{1-\sigma}{2}\right) + \frac{\pi^2}{2}$.

To test whether older VP/FSR parametrizations embedded in ISR releases cause any appreciable shift, we re-undress both KLOE-combined and BESIII directly from their published dressed $|F_\pi|^2$ tables (`KLOEFF.data` and BESIII YODA `d02`) using NSK v2.9 + $\eta_{2\pi}(s)$ and compare against their published bare $\sigma^0_{\pi\pi(\gamma)}$ tables:
- **KLOE-combined:** $a_\mu^{\pi\pi}[0.60, 0.8832] = 361.80$ (published $\sigma^0$) vs $361.86$ (NSK-reundressed), a shift of **$+0.06 \times 10^{-10}$ ($+0.017\%$)**; on $[0.60, 0.90]$, $366.93$ vs $366.99$ ($+0.016\%$). The largest bin-level relative difference anywhere in $[0.60, 0.90]\ \mathrm{GeV}$ is **$-0.206\%$** at $s = 0.615\ \mathrm{GeV}^2$ on the sharp $\omega$ cliff.
- **BESIII:** $a_\mu^{\pi\pi}[0.60, 0.90] = 368.19$ (published $\sigma^0$) vs $368.81$ (NSK-reundressed), a shift of **$+0.62 \times 10^{-10}$ ($+0.169\%$)**, dominated by the coarse 1-decimal rounding of BESIII's tabulated $|F_\pi|^2$ relative to its 2-decimal $\sigma^0$ table.

Table 1 lists the resulting sub-window integrals $a_\mu^{\pi\pi}$ (in $10^{-10}$) across all 10 datasets in this common convention, computed directly from the published data vectors and covariance matrices:

| Dataset | $0.60\text{--}0.70$ | $0.70\text{--}0.75$ | $0.75\text{--}0.78$ | $0.78\text{--}0.80$ | $0.80\text{--}0.8832$ | $0.60\text{--}0.8832$ | $0.60\text{--}0.90$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| **CMD-3** | $108.86 \pm 0.85$ | $105.16 \pm 0.80$ | $71.71 \pm 0.57$ | $30.78 \pm 0.26$ | $64.12 \pm 0.55$ | $380.62 \pm 2.98$ | $386.08 \pm 3.03$ |
| **BaBar-09** | $106.40 \pm 0.69$ | $101.96 \pm 0.75$ | $69.93 \pm 0.52$ | $30.21 \pm 0.23$ | $62.74 \pm 0.42$ | $371.23 \pm 2.09^*$ | $376.71 \pm 2.12^*$ |
| **KLOE-comb** | $104.31 \pm 0.75$ | $99.86 \pm 0.71$ | $67.22 \pm 0.37$ | $29.76 \pm 0.27$ | $60.65 \pm 0.33$ | $361.80 \pm 2.13$ | $366.93 \pm 2.15$ |
| **KLOE08** | $105.32 \pm 1.05$ | $100.27 \pm 0.87$ | $67.75 \pm 0.67$ | $29.26 \pm 0.46$ | $60.57 \pm 0.51$ | $363.18 \pm 3.13$ | $368.30 \pm 3.17$ |
| **KLOE10** | $103.32 \pm 1.35$ | $99.25 \pm 0.88$ | $67.66 \pm 0.63$ | $29.51 \pm 0.33$ | $60.69 \pm 0.56$ | $360.42 \pm 3.22$ | $365.56 \pm 3.27$ |
| **KLOE12** | $103.78 \pm 0.80$ | $99.05 \pm 0.81$ | $67.73 \pm 0.98$ | $29.78 \pm 0.57$ | $61.25 \pm 0.67$ | $361.59 \pm 2.50$ | $366.78 \pm 2.53$ |
| **BESIII** | $102.13 \pm 1.27$ | $99.94 \pm 1.23$ | $69.36 \pm 0.94$ | $29.78 \pm 0.57$ | $61.70 \pm 0.81$ | $362.92 \pm 3.58$ | $368.19 \pm 3.63$ |
| **SND20** | $103.59 \pm 1.22$ | $100.94 \pm 0.92$ | $70.17 \pm 0.67$ | $30.13 \pm 0.27$ | $63.27 \pm 0.60$ | $368.11 \pm 3.24$ | — |
| **CMD-2** | $104.64 \pm 1.55$ | $99.84 \pm 1.20$ | $69.33 \pm 0.72$ | $30.34 \pm 0.30$ | $63.88 \pm 0.63$ | $368.03 \pm 3.47$ | $373.55 \pm 3.51$ |
| **SND06** | $104.60 \pm 1.59$ | $100.51 \pm 1.50$ | $68.80 \pm 0.94$ | $29.63 \pm 0.41$ | $62.78 \pm 0.86$ | $366.32 \pm 4.94$ | $371.80 \pm 5.01$ |

*Note on BaBar-09 covariance ($^*$):* Because BaBar-09's full $337\times 337$ unfolding + sliding-luminosity statistical covariance matrix is not distributed publicly, our baseline BaBar-09 covariance uses the exact 10-source Table V systematic covariance (`arXiv:1205.2228`) plus a 50-MeV block statistical correlation model (giving $371.23 \pm 2.09$ on $[0.60, 0.8832]$ and $445.94 \pm 2.69$ on $[0.50, 1.00]$, vs published $371.2 \pm 2.70$ and $445.9 \pm 3.26$ including long-range luminosity stat correlations). All joint analyses below are explicitly cross-checked both with diagonal BaBar-09 statistical errors and on the **6-dataset verbatim-covariance subset excluding BaBar-09**.

---

### 2. Dispersive Omnès Representation and Single-Dataset Benchmarks

Following Colangelo, Hoferichter & Stoffer (`arXiv:1810.00007`) and Leplumey & Stoffer (`arXiv:2501.09643`), the bare QCD pion vector form factor is factorized into elastic, $\rho\text{--}\omega$ isospin-breaking, and inelastic pieces:
$$
F_\pi^V(s) = \Omega_1^1(s)\, G_\omega(s)\, G_{\mathrm{in}}^N(s),
$$
where:
1. $\Omega_1^1(s) = \exp\!\left[\frac{s}{\pi}\int_{4m_\pi^2}^\infty \frac{ds'}{s'(s'-s)}\,\delta_1^1(s')\right]$ is computed via exact subtracted Gauss-Legendre quadrature (260 nodes split at $2M_K$ and $\Lambda = 1.3\ \mathrm{GeV}$) from the Madrid GKPY/Roy-equation $P$-wave $\pi\pi$ phase shift (`arXiv:1102.2183`, free parameters $m_\rho, B_0$) matched smoothly to the CHS asymptotic tail (`arXiv:1810.00007`, Eq. 46).
2. $G_\omega(s) = 1 + \frac{\epsilon_\omega s}{(M_\omega - i\Gamma_\omega/2)^2 - s}$ with complex $\epsilon_\omega = |\epsilon_\omega| e^{i\delta_\epsilon}$ ($\Gamma_\omega = 8.711\ \mathrm{MeV}$ fixed to the bare width).
3. $G_{\mathrm{in}}^N(s) = 1 + \sum_{k=1}^N c_k [z(s)^k - z(0)^k]$ with conformal variable $z(s) = \frac{\sqrt{s_{\mathrm{in}} - s_c} - \sqrt{s_{\mathrm{in}} - s}}{\sqrt{s_{\mathrm{in}} - s_c} + \sqrt{s_{\mathrm{in}} - s}}$ ($s_{\mathrm{in}} = (M_{\pi^0} + M_\omega)^2$, $s_c = -1\ \mathrm{GeV}^2$) and the $P$-wave threshold constraint $c_1 = -\sum_{k=2}^N k c_k$ ($N = 4 \implies 8$ base parameters: $m_\rho, B_0, \mathrm{Re}\,\epsilon_\omega, \mathrm{Im}\,\epsilon_\omega, M_\omega, c_2, c_3, c_4$).

For binned ISR data, the model is averaged over each $\sqrt{s}$ or $s'$ bin using 5-point Gauss-Legendre quadrature. To avoid D'Agostini bias from multiplicative systematic errors, all fits use the iterative Ball et al. (2009) unbiased covariance update $C_{\mathrm{syst}}^{(t)} = C_{\mathrm{syst}}^{\mathrm{raw}} \odot (f^{(t-1)}/y)(f^{(t-1)}/y)^T$ ($n_{\mathrm{iter}} = 3\text{--}4$).

Single-dataset benchmark fits over $[0.30, 1.00]\ \mathrm{GeV}$ reproduce the published Leplumey–Stoffer (`arXiv:2501.09643`, Table 1) pattern: every dataset except **SND20** ($\chi^2/\mathrm{dof} = 52.8/28$, $p = 0.3\%$) and **KLOE08** ($85.5/52$, $p = 0.2\%$) fits a dispersive Omnès form factor cleanly individually (CMD-3: $175.3/164$, $p=25.9\%$, $a_\mu^{\le 1} = 513.24$; BaBar-09: $222.3/262$, $p=96.4\%$, $505.82$; KLOE-comb: $75.4/77$, $p=53.0\%$, $493.90$; BESIII: $52.0/52$, $p=47.6\%$, $491.27$; CMD-2: $20.7/21$, $p=48.0\%$, $499.28$; SND06: $39.5/37$, $p=35.9\%$, $501.00$), with universal elastic phase $\delta_1^1(0.8\ \mathrm{GeV}) \in [108.5^\circ, 109.9^\circ]$ but wide scatter in $M_\omega$ ($781.95\text{--}783.15\ \mathrm{MeV}$) and $\delta_\epsilon$ ($+3.2^\circ$ to $+17.1^\circ$).

---

### 3. Nested Radiative-Correction and Experimental-Nuisance Decomposition in $[0.60, 0.90]\ \mathrm{GeV}$

To isolate the exact origin of inter-experiment discrepancies around the $\rho$ peak, we perform a joint fit across all 7 binned/scan datasets in $[0.60, 0.90]\ \mathrm{GeV}$ ($N = 456$ data points: CMD-3 $120$, BaBar-09 $150$, KLOE-comb $45$, BESIII $60$, SND20 $32$, CMD-2 $24$, SND06 $25$), anchoring nuisances relative to CMD-3 ($\lambda_{\mathrm{CMD\text{-}3}} \equiv 1$, $\delta\sqrt{s}_{\mathrm{CMD\text{-}3}} \equiv 0$, $\alpha_{\mathrm{CMD\text{-}3}} \equiv 0$):
$$
\sigma_e^{\mathrm{model}}(\sqrt{s}) = \lambda_e \left[1 + \alpha_e(\sqrt{s} - 0.77\ \mathrm{GeV})\right] \sigma^0\!\left((\sqrt{s} + \delta\sqrt{s}_e)^2;\, \theta_{\mathrm{base}},\, \Delta\epsilon_{\omega,e}\right).
$$

#### Radiative-correction tests on M0
- **Baseline M0 (common VP+FSR):** $\chi^2/\mathrm{dof} = 776.90/448 = 1.734$ ($p = 4.89\times 10^{-20}$).
- **M0 + 2026 NLO GVMD/FsQED shifts (`arXiv:2603.13171` Table 2, confirmed to $10^{-4}$ by dispersive FsQED + pseudoscalar poles in `arXiv:2607.24642`):** The calculated radiative-return corrections to the extracted $\pi\pi$ cross section in the $\rho$ peak are $+0.002\%$ (KLOE SA), $-0.215\%$ (KLOE LA, shifting KLOE-comb extracted $\sigma$ by $+0.05\%$), $+0.179\%$ (BESIII, shifting extracted $\sigma$ by $-0.18\%$), and $+0.042\%$ (BaBar, $-0.04\%$). Applying these gives $\chi^2/\mathrm{dof} = 774.35/448$ ($p = 8.44\times 10^{-20}$, $\Delta\chi^2 = -2.55$) — completely negligible.
- **M0 + maximum $+1.0\%$ NNLO MC generator-spread bound (`arXiv:2505.21476` Sec. 2.2–2.3):** Even pushing BOTH KLOE-comb AND BESIII upward simultaneously by the full $+1.0\%$ bound yields $\chi^2/\mathrm{dof} = 714.54/448$ ($p = 1.51\times 10^{-14}$, $\Delta\chi^2 = -62.36$), with KLOE-comb still sitting $-3.98 \pm 0.35\%$ below CMD-3 in M1.

#### Nested experimental-nuisance ladder (M0 $\to$ M4)

| Model | All 7 datasets ($N=456$) | $\Delta\chi^2$ | 6 verbatim-cov datasets ($N=306$, no BaBar-09) | 7 datasets (BaBar diag stat) |
|---|---|---:|---|---|
| **M0** (universal $F_\pi^V$) | $776.90/448$ ($1.734$, $p=4.89\times 10^{-20}$) | — | $620.07/298$ ($2.081$, $p=8.99\times 10^{-25}$) | $777.42/448$ ($p=4.38\times 10^{-20}$) |
| **M1** ($+$ scale $\lambda_e$) | $565.57/442$ ($1.280$, $p=6.06\times 10^{-5}$) | $-211.3$ | $415.99/293$ ($1.420$, $p=2.92\times 10^{-6}$) | $557.92/442$ ($p=1.45\times 10^{-4}$) |
| **M2** ($+$ $\delta\sqrt{s}_e$) | $526.03/436$ ($1.206$, $p=1.97\times 10^{-3}$) | $-39.5$ | $377.37/288$ ($1.310$, $p=3.09\times 10^{-4}$) | $516.11/436$ ($p=4.87\times 10^{-3}$) |
| **M3** ($+$ slope $\alpha_e$) | $480.89/430$ ($1.118$, $p=4.51\%$) | $-45.1$ | $337.91/283$ ($1.194$, $p=1.39\%$) | $472.73/430$ ($p=7.58\%$) |
| **M4** ($+$ $\Delta\epsilon_{\omega,e}$) | $447.74/418$ ($1.071$, $p=15.2\%$) | $-33.2$ | $310.56/273$ ($1.138$, $p=5.85\%$) | — |

Per-experiment $\chi^2/N$ breakdown and fitted M3/M4 nuisance parameters (relative to CMD-3):
- **M1 per-exp $\chi^2/N$:** CMD-3 $112.9/120$, BaBar-09 $147.4/150$, BESIII $61.4/60$, CMD-2 $30.5/24$, SND06 $38.2/25$ — ALL FIVE fit well once overall scale is freed! By contrast, **KLOE-comb ($93.2/45$)** and **SND20 ($82.0/32$)** remain severely inconsistent.
- **M3 fitted nuisances ($\lambda_e - 1$, $\delta\sqrt{s}_e$, $\alpha_e$):**
  - BaBar-09: $-2.11 \pm 0.59\%$, $+0.06 \pm 0.08\ \mathrm{MeV}$, $+6.9 \pm 2.9\ \%/\mathrm{GeV}$ ($\chi^2 = 140.9/150$).
  - KLOE-comb: $-4.68 \pm 0.35\%$, $+0.25 \pm 0.10\ \mathrm{MeV}$, $-1.6 \pm 2.7\ \%/\mathrm{GeV}$ (becomes $-10.9 \pm 3.5\ \%/\mathrm{GeV}$ in M4 when $\Delta\epsilon_\omega$ removes the cliff distortion; $\chi^2$ drops $76.0 \to 56.9/45$).
  - BESIII: $-4.42 \pm 0.97\%$, $-0.13 \pm 0.26\ \mathrm{MeV}$, $+17.8 \pm 6.9\ \%/\mathrm{GeV}$ ($\chi^2 = 51.8/60$).
  - SND20: $-3.32 \pm 0.71\%$, $+0.14 \pm 0.06\ \mathrm{MeV}$, **$+22.1 \pm 4.2\ \%/\mathrm{GeV}$ ($+5.3\sigma$)** ($\chi^2$ drops $80.2 \to 56.3/32$).
  - CMD-2: $-3.11 \pm 0.87\%$, $-0.17 \pm 0.07\ \mathrm{MeV}$, $+13.5 \pm 6.9\ \%/\mathrm{GeV}$ ($\chi^2 = 18.0/24$).
  - SND06: $-3.56 \pm 1.29\%$, $+0.30 \pm 0.08\ \mathrm{MeV}$, $+10.8 \pm 4.9\ \%/\mathrm{GeV}$ ($\chi^2 = 24.2/25$).

---

### 4. Falsification of Energy-Calibration Miscalibration ($\delta E_\omega$ vs $\delta E_\rho$)

A genuine CM beam-energy offset $\delta E$ shifts both the narrow $\rho\text{--}\omega$ interference drop ($[0.755, 0.810]\ \mathrm{GeV}$) and the broad rising/falling $\rho$ flanks ($[0.60, 0.765] \cup [0.800, 0.90]\ \mathrm{GeV}$) identically ($\delta E_\omega = \delta E_\rho$). Conversely, an energy-dependent efficiency or background slope tilts the flanks without moving the sharp $\omega$ cliff ($\delta E_\rho \neq \delta E_\omega$). Holding the CMD-3 $[0.60, 0.90]\ \mathrm{GeV}$ dispersive form factor fixed ($\chi^2/\mathrm{dof} = 105.44/112$, $p = 0.656$, $M_\omega = 782.307\ \mathrm{MeV}$):

| Dataset | $\delta E_\omega$ (MeV) | $\delta E_\rho$ (MeV) | $z(\delta E_\rho - \delta E_\omega)$ | Flank slope ($\%/\mathrm{GeV}$) |
|---|---:|---:|---:|---:|
| BaBar-09 | $+0.02 \pm 0.08$ | $-0.26 \pm 0.20$ | $-1.30\sigma$ | $+4.1 \pm 2.7$ |
| KLOE-comb | $+0.24 \pm 0.11$ | $+0.16 \pm 0.11$ | $-0.53\sigma$ | $-4.2 \pm 1.8$ |
| KLOE08 | $+0.17 \pm 0.10$ | $+0.31 \pm 0.12$ | $+0.87\sigma$ | **$-7.6 \pm 2.1$** |
| KLOE10 | $-0.29 \pm 0.18$ | $-0.07 \pm 0.21$ | $+0.81\sigma$ | $-1.0 \pm 3.5$ |
| KLOE12 | $+0.36 \pm 0.45$ | $+0.11 \pm 0.33$ | $-0.46\sigma$ | $-4.0 \pm 4.0$ |
| BESIII | $-0.17 \pm 0.29$ | $-1.00 \pm 0.43$ | $-1.60\sigma$ | $+18.0 \pm 6.2$ |
| **SND20** | **$+0.14 \pm 0.06$** | **$-1.24 \pm 0.27$** | **$-5.00\sigma$** | **$+19.4 \pm 4.2$** |
| CMD-2 | $-0.14 \pm 0.07$ | $-1.12 \pm 0.42$ | $-2.33\sigma$ | $+14.2 \pm 6.8$ |
| SND06 | $+0.28 \pm 0.08$ | $-0.12 \pm 0.27$ | $-1.40\sigma$ | $+3.6 \pm 4.7$ |

SND20's $\omega$-cliff energy calibration agrees with CMD-3 to $+0.14 \pm 0.06\ \mathrm{MeV}$ while its flanks demand $-1.24 \pm 0.27\ \mathrm{MeV}$ — a **$-5.00\sigma$ falsification** of a pure beam-energy shift. The positive flank tilt in SND20 ($+19.4 \pm 4.2\ \%/\mathrm{GeV}$, matching CMD-2 $+14.2 \pm 6.8$ and BESIII $+18.0 \pm 6.2$) and the opposite-sign negative flank tilt in KLOE08 ($-7.6 \pm 2.1\ \%/\mathrm{GeV}$) are therefore genuine energy-dependent acceptance/efficiency/background tilts.

---

### 5. Exact $195\times 195$ KLOE08+10+12 Audit and Bipolar GLS Overshoot

Fitting KLOE08, KLOE10, and KLOE12 jointly using the full official INFN $195\times 195$ statistical and systematic covariance matrices (`K081012statCov.mat`, `K081012sysCov.mat`) exposes three distinct internal KLOE phenomena:
1. **Internal KLOE10 vs KLOE08 energy shift and GLS bipolar overshoot:** In $[0.60, 0.90]\ \mathrm{GeV}$ ($N = 135$), a common KLOE fit yields $\chi^2/\mathrm{dof} = 202.98/127$ ($p = 2.13\times 10^{-5}$). Allowing free relative scales gives $\Delta\chi^2 = -0.69$ (all three KLOE normalizations agree to $<0.5\%$: $\lambda_{10}/\lambda_{08} = 1.0024 \pm 0.0060$, $\lambda_{12}/\lambda_{08} = 0.9953 \pm 0.0077$), whereas freeing $\delta E$ cuts $\chi^2$ by $-18.41$ ($\chi^2/\mathrm{dof} = 183.88/123$, $p = 3.12\times 10^{-4}$), revealing **$\delta E_{\mathrm{KLOE10}} - \delta E_{\mathrm{KLOE08}} = -0.54 \pm 0.13\ \mathrm{MeV}$ ($-4.2\sigma$)** (persisting at $-0.54 \pm 0.13\ \mathrm{MeV}$ across $[0.59, 0.975]\ \mathrm{GeV}$, where $\delta E_{\mathrm{KLOE12}} = -0.68 \pm 0.21\ \mathrm{MeV}$ and $\Delta\chi^2 = -24.6$). When KLOE's generalized least-squares combination (`arXiv:1711.03085`) averages these positively correlated, energy-shifted spectra across the sharp $\rho\text{--}\omega$ cliff without shifting their energies first, negative GLS weights generate an unphysical **bipolar overshoot**:
   - $s = 0.605\ \mathrm{GeV}^2$ ($\sqrt{s} = 0.7778\ \mathrm{GeV}$): `KLOE-comb = 1228.97 nb` vs `KLOE08 = 1263.66`, `KLOE10 = 1265.34`, `KLOE12 = 1254.38 nb` (**$-25.41\ \mathrm{nb}$, $-2.0\%$ below the minimum input**).
   - $s = 0.615\ \mathrm{GeV}^2$ ($\sqrt{s} = 0.7842\ \mathrm{GeV}$): `KLOE-comb = 950.47 nb` vs `KLOE08 = 900.64`, `KLOE10 = 929.70`, `KLOE12 = 916.41 nb` (**$+20.77\ \mathrm{nb}$, $+2.2\%$ above the maximum input**).
   This drives `KLOE-comb` in $[0.75, 0.78]\ \mathrm{GeV}$ ($67.22$) below all three individual inputs ($67.75, 67.66, 67.73$) and accounts for the $\Delta\chi^2 = -19.1$ absorption in M4.
2. **Two single-bin KLOE08 outliers:** Bin-by-bin pull decomposition $r_i (C^{-1}r)_i$ of KLOE08 in $[0.60, 0.90]\ \mathrm{GeV}$ isolates two dominant outliers: $s = 0.495\ \mathrm{GeV}^2$ ($\Delta\chi^2 = +15.0$) and $s = 0.565\ \mathrm{GeV}^2$ ($\Delta\chi^2 = +13.7$).
3. **Uniform $-5.7\%$ overall KLOE deficit:** Replacing `KLOE-comb` by the exact correlated 9-block split-KLOE global fit (dropping both KLOE08 outliers, $N = 544$) progresses from M0 $859.71/536$ ($p = 1.98\times 10^{-17}$) $\to$ M1 $690.77/528$ $\to$ M2 $646.75/520$ $\to$ M3 $590.92/512$ ($p = 8.88\times 10^{-3}$, KLOE08+10+12 $\chi^2/N = 184.8/133$). All three KLOE analyses share the exact same scale deficit relative to CMD-3: **KLOE08 $-5.62 \pm 0.80\%$**, **KLOE10 $-5.75 \pm 0.78\%$**, **KLOE12 $-5.68 \pm 0.56\%$**, despite KLOE12 normalizing to $\mu^+\mu^-\gamma$ and KLOE08/10 normalizing to Bhabha luminosity + Phokhara radiator.

---

### 6. Pairwise Compatibility, Compatible Exclusive Spectra (`S1`, `S2`), and RBC/UKQCD $a_\mu^W$

The complete $7\times 7$ pairwise compatibility scan in $[0.60, 0.90]\ \mathrm{GeV}$ reveals a crisp structural partition:
- Under **M0 (unscaled)**, `CMD-3` vs `KLOE-comb` fails at $p = 10^{-19}$ ($\chi^2/\mathrm{dof} = 2.37$) and vs `SND20` at $p = 10^{-4}$ ($1.49$); `KLOE-comb` fails against every dataset ($p \le 1.7\%$); `SND20` fails against `CMD-3`, `KLOE-comb` ($2\times 10^{-9}$), `CMD-2` ($0.7\%$), and `SND06` ($7\times 10^{-4}$).
- Under **M2 (free scale + $\delta E$)**, **five of the seven experiments (`CMD-3`, `BaBar-09`, `BESIII`, `CMD-2`, `SND06`) are mutually compatible in every pair** ($p \in [29.1\%, 87.5\%]$) and globally (**Regime S2**):
  - **S2 (`CMD-3 + BaBar-09 + BESIII + CMD-2 + SND06`, $N=379$):** M0 $434.36/371$ ($p=1.29\%$) $\to$ M1 $387.64/367$ ($p=22.0\%$, scale pull $\Delta\chi^2_{\mathrm{scale}} = 46.72/4$, $p_{\mathrm{scale}} = 1.74\times 10^{-9}$) $\to$ **M2 $364.18/363 = 1.003$ ($p = 47.3\%$)**. Excluding BaBar-09 (4 verbatim-covariance datasets): M2 **$213.94/215 = 0.995$ ($p = 50.8\%$)** with $\Delta\chi^2_{\mathrm{scale}} = 35.48/3$ ($p_{\mathrm{scale}} = 9.63\times 10^{-8}$).
- Without rescaling (**Regime S1**), the maximal strictly compatible cluster is **`BaBar-09 + BESIII + CMD-2 + SND06`** ($N=259$): M0 **$261.33/251 = 1.041$ ($p = 31.4\%$)**, scale pull $\Delta\chi^2_{\mathrm{scale}} = 6.16/3$ ($p = 10.4\%$); M0+$\delta E$ **$235.77/248$ ($p = 70.1\%$)**.

#### Universal S2 exclusive spectrum, covariance, and WP25 normalization-error preservation
As noted in WP25 Sec. 2.1.1 (`arXiv:2505.21476`) and `arXiv:2501.09643`, anchoring a rigid Omnès dispersion curve directly to CMD-3's slightly energy-dependent 100%-correlated systematic shrinks the naive fit-only overall error on $a_\mu^{\pi\pi}[0.60, 0.8832]$ artificially to $\pm 0.82$ (vs CMD-3's true $\pm 3.00$ normalization uncertainty). To maintain strict statistical integrity, we decouple the universal 5-experiment spectral shape from the overall normalization anchor via exact Jacobian propagation:
$$
I_k = I_{\mathrm{anchor}}\, f_k, \qquad C_{ij}^{(\mathrm{cons})} = I_{\mathrm{anchor}}^2 (C_f)_{ij} + \sigma_{\mathrm{norm}}^2\, f_i f_j,
$$
where $f_k = I_k / I_{[0.60, 0.8832]}$ ($\sum_{k=1}^7 f_k \equiv 1$ to $10^{-12}$, $f_{[0.60, 0.90]} = 1 + f_8 = 1.014375 \pm 0.000045$, and exact RBC/UKQCD intermediate Euclidean window ratio $f_W = a_\mu^W[0.60, 0.90]/I_{[0.60, 0.8832]} = 0.322571 \pm 0.000039$).

| Sub-window (GeV) | Universal shape $f_k$ (%) | S2 (CMD-3 anchor) | S2 (BaBar-26 anchor) | S2 (BaBar 09+26 anchor) | S1 (unscaled $+\delta E$) |
|---|---:|---:|---:|---:|---:|
| $0.60\text{--}0.65$ | $11.117 \pm 0.016$ | $42.31 \pm 0.34$ | $41.90 \pm 0.33$ | $41.58 \pm 0.30$ | $41.02 \pm 0.21$ |
| $0.65\text{--}0.70$ | $17.396 \pm 0.011$ | $66.21 \pm 0.52$ | $65.57 \pm 0.51$ | $65.06 \pm 0.45$ | $63.88 \pm 0.29$ |
| $0.70\text{--}0.75$ | $27.639 \pm 0.016$ | $105.19 \pm 0.83$ | $104.17 \pm 0.80$ | $103.37 \pm 0.72$ | $101.51 \pm 0.45$ |
| $0.75\text{--}0.78$ | $18.878 \pm 0.011$ | $71.85 \pm 0.57$ | $71.15 \pm 0.55$ | $70.60 \pm 0.49$ | $69.61 \pm 0.30$ |
| $0.78\text{--}0.80$ | $8.094 \pm 0.005$ | $30.81 \pm 0.24$ | $30.51 \pm 0.24$ | $30.27 \pm 0.21$ | $29.98 \pm 0.14$ |
| $0.80\text{--}0.85$ | $12.663 \pm 0.014$ | $48.20 \pm 0.38$ | $47.73 \pm 0.37$ | $47.36 \pm 0.33$ | $46.93 \pm 0.22$ |
| $0.85\text{--}0.8832$ | $4.214 \pm 0.007$ | $16.04 \pm 0.13$ | $15.88 \pm 0.13$ | $15.76 \pm 0.11$ | $15.66 \pm 0.08$ |
| $0.8832\text{--}0.90$ | $1.437 \pm 0.004$ | $5.47 \pm 0.05$ | $5.42 \pm 0.04$ | $5.38 \pm 0.04$ | $5.40 \pm 0.04$ |
| **$[0.60, 0.8832]$** | **$100.000$** | **$380.60 \pm 3.00$** | **$376.90 \pm 2.90$** | **$374.00 \pm 2.60$** | **$368.59 \pm 1.49$** ($\pm 1.68$ inv-var) |
| **$[0.60, 0.90]$** | **$101.438 \pm 0.005$** | **$386.07 \pm 3.04$** | **$382.32 \pm 2.94$** | **$379.38 \pm 2.64$** | **$373.99 \pm 1.51$** |
| **$a_\mu^W[0.60, 0.90]$** | **$32.257 \pm 0.004$** | **$122.77 \pm 0.97$** | **$121.58 \pm 0.94$** | **$120.64 \pm 0.84$** | **$118.99 \pm 0.48$** ($118.90 \pm 0.54$ S2-S1) |

The pure-shape $8\times 8$ correlation matrix $\mathrm{Corr}(f_i, f_j)$ (from which any full anchored covariance $C_{ij}^{(\mathrm{cons})}$ is reconstructed directly via the formula above) is:
```
+1.000 +0.686 -0.639 -0.333 -0.204 -0.343 -0.538 +0.066
+0.686 +1.000 -0.102 -0.666 -0.600 -0.518 -0.368 -0.151
-0.639 -0.102 +1.000 +0.231 -0.217 -0.432 +0.001 -0.119
-0.333 -0.666 +0.231 +1.000 +0.359 -0.161 -0.243 +0.027
-0.204 -0.600 -0.217 +0.359 +1.000 +0.326 -0.035 -0.005
-0.343 -0.518 -0.432 -0.161 +0.326 +1.000 +0.592 -0.102
-0.538 -0.368 +0.001 -0.243 -0.035 +0.592 +1.000 +0.492
+0.066 -0.151 -0.119 +0.027 -0.005 -0.102 +0.492 +1.000
```

For the RBC/UKQCD intermediate Euclidean window ($t_0 = 0.4\ \mathrm{fm}$, $t_1 = 1.0\ \mathrm{fm}$, $\Delta = 0.15\ \mathrm{fm}$, WP25 Eq. 17), our timelike kernel $\tilde{\Theta}_W(s)$ satisfies the exact Laplace-transform identity $\int_0^\infty dx_0\, e^{-x_0\sqrt{s}}\tilde{f}(x_0)\,s^{3/2}/K(s) = 1$ to $3.71\times 10^{-9}$ and reproduces the Leplumey–Stoffer CMD-3 benchmark $a_\mu^W[\le 1\ \mathrm{GeV}] = 143.91$ vs $143.8 \pm 0.4$. Comparing against direct KLOE-comb ($a_\mu^W[0.60, 0.90] = 116.53 \pm 0.67$), the $\rho$-region intermediate-window shift ranges from $+2.36 \times 10^{-10}$ ($+2.8\sigma$, S1) to $+4.11$ ($+3.8\sigma$, BaBar 09+26), $+5.04$ ($+4.4\sigma$, BaBar-26), and $+6.24 \times 10^{-10}$ ($+5.3\sigma$, CMD-3).

---

### 7. Quantitative Audit of the November 2026 BaBar ISR Result (`arXiv:2611.04621`)

Using solely the exact published sub-window integrals and calibration tables in `arXiv:2611.04621` (Table 1, Sec. XVII, Fig. 69, `Table MeV100_p0`), we identify an unreported peak-vs-wings shape tension between BaBar-26 and CMD-3:

1. **Wings/Core inversion:** On the full CMD-3 range $[0.32698, 1.199168]\ \mathrm{GeV}$, split into Core $[0.60, 0.8832]$ and Wings $[0.32698, 0.60] \cup [0.8832, 1.199168]$:
   - **CMD-3:** $\mathrm{Core} = 380.62 \pm 2.98$, $\mathrm{Wings} = 139.74 \pm 1.26$, $\mathrm{Corr}(\mathrm{C},\mathrm{W}) = 0.9367$, **$R_{\mathrm{W/C}} = 0.36715 \pm 0.00118$**.
   - **BaBar-09:** $\mathrm{Core} = 371.23$, $\mathrm{Wings} = 137.27$, **$R_{\mathrm{W/C}} = 0.36976$**.
   - **BaBar-26:** $\mathrm{Core} = 376.90 \pm 2.90$, $\mathrm{Full} = 520.70 \pm 4.81$ ($3.3_{\mathrm{stat}}, 3.5_{\mathrm{syst}}$) $\implies \mathrm{Wings} = 143.80$, **$R_{\mathrm{W/C}} = 0.38153$** (**$+3.92\%$ above CMD-3**, **$+3.18\%$ above BaBar-09**).
   From BaBar-26 Table 1 (`[0.3, 0.5]`, `[0.5, 1.0]`, `[1.0, 1.4]` vs their sum `[0.3, 1.4]`), the variance sum rule $\sigma_{\mathrm{tot}}^2 = \sum \sigma_i^2 + 2\sum_{i<j}\rho_{ij}\sigma_i\sigma_j$ implies strong positive inter-window correlations ($\rho_{\mathrm{stat}} \approx +0.291$ from the global $f_{\mu\mu}$ luminosity fit; $\rho_{\mathrm{syst}} \approx +0.873 \implies \rho_{\mathrm{CW}} \in [0.55, 0.70]$). Solving $\sigma_F^2 = \sigma_C^2 + \sigma_W^2 + 2\rho_{\mathrm{CW}}\sigma_C\sigma_W$ yields:
   - $\rho_{\mathrm{CW}} = 0.40$: $z(R_{\mathrm{W/C}}) = +2.05\sigma$, 2D $\chi^2(2) = 5.15$ ($p = 7.60\%$).
   - $\rho_{\mathrm{CW}} = 0.55$: $z(R_{\mathrm{W/C}}) = +2.46\sigma$, 2D $\chi^2(2) = 7.55$ ($p = 2.30\%$).
   - $\rho_{\mathrm{CW}} = 0.70$: $z(R_{\mathrm{W/C}}) = +3.04\sigma$, 2D $\chi^2(2) = 11.98$ ($p = 0.25\%$).
   - $\rho_{\mathrm{CW}} = 0.85$: $z(R_{\mathrm{W/C}}) = +3.96\sigma$, 2D $\chi^2(2) = 22.48$ ($p < 0.01\%$).
2. **Zero-free dispersive corridor test:** Sampling $N = 1000$ valid zero-free dispersive curves (out of $14\,513$ draws) satisfying $\delta_1^1(0.8\ \mathrm{GeV}) \in [108^\circ, 112^\circ]$, no complex zeros of $G_{\mathrm{in}}^4(z)$ inside $|z| < 0.92$, $\langle r_\pi^2 \rangle \in [0.41, 0.45]\ \mathrm{fm}^2$, and $I_{\mathrm{core}} \in [355, 390]$ strictly restricts
   $$
   \frac{I[0.30, 0.50]}{I[0.60, 0.8832]} \in [0.14429,\, 0.16011] \quad (\text{99th pct } 0.15930,\ \text{median } 0.15203 \to 57.30,\ \max \to 60.35),
   $$
   whereas BaBar-26 observes $60.70/376.90 = \mathbf{0.16105}$ ($60.7 \pm 2.20$, $+1.55\sigma$ above the dispersive median and outside the entire $N=1000$ zero-free corridor; individual experiment fits all sit tightly in $0.15106\text{--}0.15591$).
3. **Consistent angular-template $\mu\to\pi$ cross-feed diagnostic:** Unlike BaBar-09 (which relied on PID), BaBar-26 separates $\pi^+\pi^-$ from $\mu^+\mu^-$ by fitting $|\cos\theta^*_\pi|$ angular templates, where $\sigma_{\mu\mu}/\sigma_{\pi\pi}$ is largest in the low-mass ($[0.3, 0.5]\ \mathrm{GeV}$) and high-mass ($[1.0, 1.4]\ \mathrm{GeV}$) wings and smallest on the $\rho$ peak. In BaBar-26's own $\mu^+\mu^-$/QED calibration (`Table MeV100_p0`), the five bins below $0.75\ \mathrm{GeV}$ average $-12.01 \pm 1.91$ per mil (stat), jumping to $-0.56 \pm 2.15$ per mil across $[0.75, 1.35]\ \mathrm{GeV}$ — a step of **$+11.44 \pm 2.87$ per mil ($+3.98\sigma$ stat-only; $+11.49 \pm 3.09$ per mil, $+3.72\sigma$ adding bin systematics conservatively as uncorrelated)**. Fitting the three exact published disjoint differences (BaBar-26 $-$ BaBar-09) in `[0.3, 0.5]`, `[0.5, 1.0]`, and `[1.0, 1.4]` GeV to $\Delta I = \delta_{\mathrm{scale}} I_{\mathrm{BaBar09}} + \varepsilon_{\mu\to\pi} I_{\mu\mu}$ yields $\delta_{\mathrm{scale}} = +1.69 \pm 1.21\%$ and $\varepsilon_{\mu\to\pi} = +1.05 \pm 0.73\%$ ($\chi^2/\mathrm{dof} = 1.41/1$, $p = 0.235$; vs pure scale $\chi^2 = 3.48/2$, $p = 0.176$). While not statistically conclusive without the binned spectrum, the sign and $\sim 1\%$ magnitude of $\varepsilon_{\mu\to\pi}$ are quantitatively consistent with the $-1.2\%$ low-mass $\mu\mu$/QED deficit migrating into the $\pi\pi$ angular template.

## Verification

All computations, statistical tests, covariance matrices, dispersive fits, RBC/UKQCD window kernels, and BaBar-26 audits are independently verified by the standalone script [`verify.py`](file:///workspace/submission/PC-004196/verify.py), which:
- Embeds every exact published data vector and official covariance matrix losslessly in IEEE-754 float64 (`zlib` + `base64`), using **only** Python 3 stdlib, `numpy`, and `scipy` with **zero** network access and **zero** external file reads.
- Was executed in an isolated environment (`cd /tmp && env -i PATH="$PATH" python3 -W error /workspace/submission/PC-004196/verify.py`), passing all assertions with **zero warnings**, **exit code `0`**, and total runtime **104.9 s** ($< 5\ \mathrm{min}$).
- Directly reproduces every single figure reported in this document across 9 verification blocks:
  - **Block 1:** Exact VP+FSR re-undressing audit (`KLOE-comb` $+0.06$, max bin $-0.206\%$ at $s=0.615$; `BESIII` $+0.62$) and BaBar-09 covariance check.
  - **Block 2:** Full 10-dataset, 7-window $a_\mu^{\pi\pi}$ table and exact KLOE-comb bipolar GLS overshoot at $s = 0.605, 0.615\ \mathrm{GeV}^2$.
  - **Block 3:** 10-dataset single-experiment dispersive Omnès benchmark over $[0.30, 1.00]\ \mathrm{GeV}$.
  - **Block 4:** 2026 NLO GVMD/FsQED + max $+1\%$ NNLO radiative-correction tests and full M0–M4 nested nuisance ladder on all 7 datasets ($N=456$), 6 verbatim-covariance datasets ($N=306$), and BaBar-09 diagonal-stat variant.
  - **Block 5:** Exact $195\times 195$ KLOE08+10+12 internal consistency, KLOE08 single-bin pull audit (`s=0.495, 0.565`), and 9-block correlated split-KLOE global fits.
  - **Block 6:** $\delta E_\omega$ vs $\delta E_\rho$ energy-calibration falsification across all 9 datasets relative to CMD-3.
  - **Block 7:** Complete $7\times 7$ pairwise compatibility matrix (M0, M1, M2) and 8 subset compatibility tests.
  - **Block 8:** Exact RBC/UKQCD kernel normalization check (`max|norm-1| = 3.71e-9`), CMD-3 $a_\mu^W[\le 1\ \mathrm{GeV}] = 143.91$ benchmark, `S1` & `S2` exclusive spectra, 15-digit sub-bin additivity (`sum(f_k) == 1`), $8\times 8$ shape correlation matrix, and anchored $a_\mu^W[0.60, 0.90]$ comparison vs KLOE-comb.
  - **Block 9:** BaBar-26 Table 1 implied correlations, Wings/Core ratio tension vs CMD-3 across $\rho_{\mathrm{CW}} \in [0, 1]$, $N=1000$ zero-free dispersive corridor (`14,513` draws), 3-window scale + $\mu\to\pi$ fit, and `Table MeV100_p0` step significance (stat-only $+3.98\sigma$, conservative stat+syst $+3.72\sigma$).

## Sources

All sources below were opened and inspected directly from primary local copies:

1. **BaBar Collaboration (2026):** *A New Precise Measurement of the $e^+e^- \to \pi^+\pi^-(\gamma)$ Cross Section with the Initial-State Radiation Method at BaBar*, `arXiv:2611.04621`, <https://arxiv.org/abs/2611.04621> (Sec. XIV–XVII, Table 1, Fig. 69, `Table MeV100_p0`).
2. **Muon $g-2$ Theory Initiative (WP25):** R. Aliberti et al., *The anomalous magnetic moment of the muon in the Standard Model: an update*, Phys. Rept. 1143 (2025) 1–158, DOI: `10.1016/j.physrep.2025.08.002`, `arXiv:2505.21476`, <https://arxiv.org/abs/2505.21476> (Sec. 2, Eq. 17, Sec. 9).
3. **CMD-3 Collaboration:** F. V. Ignatov et al., *Measurement of the $e^+e^- \to \pi^+\pi^-$ cross section from threshold to 1.2 GeV with the CMD-3 detector*, Phys. Rev. D 109, 112002 (2024), DOI: `10.1103/PhysRevD.109.112002`, `arXiv:2302.08834`, <https://arxiv.org/abs/2302.08834> (including ancillary data file `anc/fpi_CMD3.dat`).
4. **Fermilab Muon $g-2$ Collaboration (2026):** *Final Report on the Measurement of the Positive Muon Anomalous Magnetic Moment at Fermilab to 127 ppb*, `arXiv:2606.17323`, <https://arxiv.org/abs/2606.17323> (Sec. XI).
5. **NSK Vacuum Polarization v2.9:** F. V. Ignatov, official bare VP tabulation `vpol_all_bare_sum_v2.9.dat`, <https://cmd.inp.nsk.su/~ignatov/vpl/vpol_all_bare_sum_v2.9.dat>.
6. **Leplumey & Stoffer (2025):** M. Leplumey and P. Stoffer, *Dispersive analysis of the pion vector form factor without zeros*, `arXiv:2501.09643`, <https://arxiv.org/abs/2501.09643>.
7. **Colangelo, Hoferichter & Stoffer (2018):** G. Colangelo, M. Hoferichter, and P. Stoffer, *Two-pion contribution to hadronic vacuum polarization*, `arXiv:1810.00007`, <https://arxiv.org/abs/1810.00007>.
8. **Madrid $\pi\pi$ Analysis:** R. García-Martín, R. Kamiński, J. R. Peláez, J. Ruiz de Elvira, and F. J. Ynduráin, *The pion-pion scattering amplitude. IV: Improved analysis with once subtracted Roy-like equations up to 1100 MeV*, `arXiv:1102.2183`, <https://arxiv.org/abs/1102.2183>.
9. **NLO GVMD Radiative Return (2026):** *Radiative return meets GVMD*, `arXiv:2603.13171`, <https://arxiv.org/abs/2603.13171> (Table 2).
10. **Dispersive FsQED NLO Radiative Pion Pair Production (2026):** *Next-to-leading order corrections to radiative pion pair production via dispersion relations*, `arXiv:2607.24642`, <https://arxiv.org/abs/2607.24642>.
11. **Coupled-Channel Inelasticity (2026):** *Inelastic effects in $e^+e^- \to \pi^+\pi^-$ and implications for hadronic vacuum polarization*, `arXiv:2612.23117`, <https://arxiv.org/abs/2612.23117>.
12. **Davier et al. (2023):** M. Davier et al., *Tensions in $e^+e^- \to \pi^+\pi^-(\gamma)$ measurements: the new landscape of data-driven hadronic vacuum polarization predictions for the muon $g-2$*, `arXiv:2312.02053`, <https://arxiv.org/abs/2312.02053>.
13. **BaBar-09/12:** B. Aubert et al., `arXiv:0908.3589`, <https://arxiv.org/abs/0908.3589>; J. P. Lees et al., `arXiv:1205.2228`, <https://arxiv.org/abs/1205.2228> (Table V `pi-syst-err`); binned data from Rivet `BABAR_2009_I829441.yoda` (<https://gitlab.com/hepcedar/rivet>).
14. **KLOE08/10/12 & KLOE-combined:** A. Anastasi et al., `arXiv:1711.03085`, <https://arxiv.org/abs/1711.03085>; F. Ambrosino et al., `arXiv:0809.3950`, `arXiv:1006.5313`; D. Babusci et al., `arXiv:1212.4524`; official data and $85\times 85$ / $195\times 195$ covariance matrices from INFN LNF (<https://www.lnf.infn.it/kloe/ppg/ppg_2017/KLOEppg2017/>).
15. **BESIII:** M. Ablikim et al., `arXiv:1507.08188`, <https://arxiv.org/abs/1507.08188>, and 2020 covariance erratum `arXiv:2009.05011`, <https://arxiv.org/abs/2009.05011>; erratum-corrected data and $60\times 60$ statistical covariance from Rivet `BESIII_2016_I1385603.yoda` (<https://gitlab.com/hepcedar/rivet>).
16. **SND20:** M. N. Achasov et al., `arXiv:2004.00263`, <https://arxiv.org/abs/2004.00263>; data from Rivet `SND_2020_I1789269.yoda` (<https://gitlab.com/hepcedar/rivet>).
17. **CMD-2:** R. R. Akhmetshin et al., `arXiv:hep-ex/0610021`, <https://arxiv.org/abs/hep-ex/0610021>; data from Rivet `CMD2_2007_I728302.yoda` (<https://gitlab.com/hepcedar/rivet>).
18. **SND06:** M. N. Achasov et al., `arXiv:hep-ex/0605013`, <https://arxiv.org/abs/hep-ex/0605013> (Table `pi2omeg-1_2.tex`).

## Comparison with known results

- **Earlier Physics Commons submissions:** None (verified via GitHub issue search on `OpenRSI-Foundation/physics-commons` for `[PC-4196]` / `[PC-004196]`).
- **Relative to WP25 (`arXiv:2505.21476`) and Leplumey–Stoffer (`arXiv:2501.09643`):** Those works documented single-experiment dispersive fits and global $a_\mu^{\pi\pi}$ tensions prior to BaBar-26, noting that CMD-3 disagrees with earlier data and warning against dispersive fit-error shrinkage (WP25 Sec. 2.1.1). Our analysis advances beyond them by: (i) quantifying the exact bin-by-bin VP+FSR convention difference embedded in KLOE and BESIII ($<0.2\%$); (ii) embedding the 2026 NLO GVMD/FsQED (`arXiv:2603.13171`, `2607.24642`) and WP25 $+1\%$ NNLO radiative-correction bounds directly into the joint covariance likelihood to prove quantitatively they cannot resolve the $\rho$-region discrepancy ($\Delta\chi^2 = -2.55$ for exact NLO, residual $-3.98 \pm 0.35\%$ KLOE deficit even under worst-case $+1\%$ NNLO); (iii) executing the nested M0–M4 nuisance decomposition and the $\delta E_\omega$ vs $\delta E_\rho$ diagnostic, falsifying beam-energy miscalibration for SND20 at $-5.00\sigma$; (iv) tracing KLOE-comb's anomalous $\rho\text{--}\omega$ cliff and $[0.75, 0.78]\ \mathrm{GeV}$ deficit directly to the $-0.54 \pm 0.13\ \mathrm{MeV}$ ($-4.2\sigma$) KLOE10 vs KLOE08 energy shift producing a $\pm 2\%$ GLS bipolar overshoot at $s = 0.605, 0.615\ \mathrm{GeV}^2$; and (v) constructing the universal 5-experiment shape-compatible exclusive spectrum `S2` ($\chi^2/\mathrm{dof} = 1.003$, $p = 47.3\%$) with exact $8\times 8$ shape covariance and normalization-preserving RBC/UKQCD $a_\mu^W$ anchors.
- **Relative to BaBar-26 (`arXiv:2611.04621`):** While `arXiv:2611.04621` emphasized $0.9\sigma$ agreement with CMD-3 on $[0.60, 0.8832]\ \mathrm{GeV}$ ($376.9 \pm 2.9$ vs $380.6 \pm 3.0$) and virtual identity on $[0.327, 1.199]\ \mathrm{GeV}$ ($520.7 \pm 4.8$ vs $520.3 \pm 4.1$), it did not test their joint 2D peak-vs-wings consistency or zero-free dispersive analyticity. We show that this apparent agreement masks a $+3.92\%$ Wings/Core ratio excess in BaBar-26 ($2.46\sigma\text{--}3.04\sigma$ at Table-1-implied correlations $\rho_{\mathrm{CW}} \in [0.55, 0.70]$), an observed threshold ratio $I[0.30, 0.50]/I[0.60, 0.8832] = 0.16105$ lying above the entire $N=1000$ zero-free dispersive corridor ($[0.14429, 0.16011]$), and a $+3.98\sigma$ ($+3.72\sigma$ conservative) step in BaBar-26's own $\mu^+\mu^-$/QED calibration (`Table MeV100_p0`) at $0.75\ \mathrm{GeV}$ whose sign and $\sim 1\%$ size match a $\mu\to\pi$ angular-template cross-feed ($\varepsilon_{\mu\to\pi} = +1.05 \pm 0.73\%$).
- **Relative to Chanturia et al. (`arXiv:2612.23117`):** Whereas `arXiv:2612.23117` tested pre-2026 $\pi\pi$ spectra against higher-mass inelastic channels via a coupled-channel framework (favoring CMD-3 over KLOE), our analysis operates strictly inside the elastic + $\rho\text{--}\omega$ dispersive regime with exact published covariances, integrates BaBar-26, and pins down the exact internal KLOE, SND20, and BaBar-26 experimental mechanisms that remain invisible to global integral comparisons.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-070 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
