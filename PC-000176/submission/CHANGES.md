# Revision Summary for PC-000176 (Issue #11517)

This revision addresses both points requested by the reviewer on issue #11517 (`comment #8165450112`).

**Recommended updated issue title:**
`[PC-176] Solution: Corrected ChPT kaon amplitudes, certified 8D chiral spin-1 bounds and surviving windows, unconstrained-eta refutation of the 12C 0+ scalar window, 0- audit, and 2026 lifetime analysis`

---

## Point 1: Replacing the Invalid PDG Constrained-Fit Bound $\mathcal{B}(\eta \to \pi^0 S) < 1\%$

**Reviewer request:**
> 1. Please replace the bound B(eta -> pi0 S) < 1% used to exclude the 0+ scalar: it is inferred from the PDG eta branching fractions summing to 99.98 +- 0.38%, but the PDG constrained fit forces the fitted fractions to sum to one, so that sum cannot limit an unseen mode; use an independent limit that is valid near m_ee = 17 MeV and recompute the exclusion factors (or withdraw the exclusion).

**What was wrong & removed:**
- The PDG global $\eta$ fit explicitly constrains its fitted branching fractions to sum to unity (`rpp2024-list-eta.pdf`, p. 3: *"The fit constrains the $x_i$ whose labels appear in this array to sum to one"*). Consequently, the previous sum `99.98 +- 0.38% -> B(eta -> pi0 S) < 1%` cannot constrain an unseen decay mode. Every reference to this invalid bound has been completely removed from `SOLUTION.md` and `verify.py`.

**Replacement with two genuinely independent, unconstrained experimental bounds valid near $m_{ee} = 17$ MeV (and for every $\mathcal{B}(S \to e^+e^-) \in (0, 1]$):**
1. **Independent Bound A (Primary — `Abegg et al. 1996`, Phys. Rev. D 53, 11 + PDG 2024 unconstrained individual ratio averages):**
   - SATURNE II / SPES2 (`Abegg 96`) directly measured the absolute branching fraction $\mathcal{B}(\eta \to 2\gamma) = (39.49 \pm 0.17_{\text{stat}} \pm 0.30_{\text{syst}})\% = (39.49 \pm 0.34)\%$ in $pd \to {}^3\text{He}\,\eta$ using a magnetic-spectrometer recoil $^3\text{He}$ tag that is **100% blind to the $\eta$ decay products** (efficiency ratio $\rho \equiv 1$ identically, zero $m_{ee}$ cut).
   - Multiplying by the exact algebraic identity formed exclusively from PDG 2024 **unconstrained** individual ratio averages (`rpp2024-list-eta.pdf` pp. 5, 7, 8: $\Gamma(3\pi^0)/\Gamma(2\gamma) = 0.829 \pm 0.007$, $\Gamma(2\gamma)/\Gamma(\pi^+\pi^-\pi^0) = 1.70 \pm 0.04$, $\Gamma(\pi^+\pi^-\gamma)/\Gamma(\pi^+\pi^-\pi^0) = 0.1847 \pm 0.0030$; conservatively omitting positive sub-percent SM modes) yields $\sum_4 \mathcal{B} = (99.75 \pm 1.12)\% \implies \mathbf{\mathcal{B}(\eta \to \pi^0 S) < 2.37\%}$ at 95% CL (Bayesian flat prior on $B \ge 0$; $< 2.01\%$ at 90% CL; $< 1.94\%$ including $\eta \to e^+e^-\gamma$). Cross-checking with BESIII Table V single-experiment ratios gives $(98.33 \pm 1.08)\% \implies < 3.47\%$ ($< 3.86\%$ at 100% linear correlation).
2. **Independent Bound B (Conservative standalone single-experiment cross-check — BESIII 2021, `arXiv:2109.12812`, Phys. Rev. D 104, 092004):**
   - BESIII directly measured the unconstrained absolute branching fractions of the four dominant $\eta$ modes via inclusive recoil-mass tagging in $J/\psi \to \gamma\eta$ ($\gamma \to e^+e^-$), reporting their correlated sum explicitly (Sec. VIII, p. 11) as $(99.24 \pm 0.09_{\text{stat}} \pm 2.31_{\text{syst}})\%$.
   - We explicitly verified in `verify.py`: (i) Monte Carlo simulation of BESIII Sec. IV-A inclusive cuts gives relative tagging efficiency $\rho = 0.989$ ($S \to e^+e^-$), $1.042$ ($S \to \text{inv}$), $1.041$ ($S \to \gamma\gamma$) because $\pi^0 \to \gamma\gamma$ provides the required EMC photon(s); and (ii) assigning $m_{\pi^\pm}$ to the $e^\pm$ tracks forces $M_{\text{fake}}(\pi^+\pi^-\pi^0) \ge 621.00$ MeV in the BESIII lab frame ($\ge 669.74$ MeV rest frame; MC min $621.03$ MeV, median $745.8$ MeV), $>41$ MeV outside BESIII's $[520, 580]$ MeV fit window (zero feed-through).
   - Folding $\rho = 0.989$ yields the conservative standalone 95% CL bound **$\mathcal{B}(\eta \to \pi^0 S) < 5.11\%$** (4 modes only; $< 4.34\%$ at 90% CL; $< 4.64\%$ including SM $e^+e^-\gamma$).

**Exact old vs. new $0^+$ scalar exclusion factors below ATOMKI $R_C = 3.60\times 10^{-6}$ (also adding NLO ChPT form-factor sensitivity $\Gamma_{\pi\eta}^{u-d}(0) = 0.6$, lattice $B_0 = 2.39$ GeV from Gan et al. `arXiv:2007.00664` / Albaladejo & Moussallam `arXiv:1507.04526`, and $+2\sigma$ $\Gamma_\eta = 1.41$ keV):**

| Configuration (Factor below ATOMKI $R_C$) | Previous (Invalid PDG $<1\%$, LO) | New Bound A ($<2.37\%$, LO) | New Bound A ($<2.37\%$, NLO low) | New Bound B ($<5.11\%$, LO) | New Bound B ($<5.11\%$, NLO low) | New Bound B (NLO low + $\Gamma_\eta+2\sigma$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| FLAG 2024 ($g_S^{u-d}=1.02$), 2-flavor | ~~797.5×~~ | **344.8×** | **153.2×** | **162.4×** | **71.8×** | **66.8×** |
| FLAG 2024 ($1.02$), 3-flavor (free $z_s$) | ~~184.0×~~ | **117.4×** | **70.1×** | **73.0×** | **40.6×** | **38.4×** |
| FLAG 2024 ($1.02$), 5-param ($|z_+|\le 0.01$) | ~~199.5×~~ | **125.2×** | **73.7×** | **76.8×** | **42.2×** | **39.9×** |
| FLAG 2024 ($1.02$), 5-param ($|z_+|\le 0.05$) | ~~179.9×~~ | **115.3×** | **69.2×** | **71.9×** | **40.2×** | **38.1×** |
| FLAG $+2\sigma$ ($1.24$), 2f / 5p($\le 0.05$) | ~~539.6× / 121.7×~~ | **233.3× / 78.0×** | **103.7× / 46.8×** | **109.9× / 48.7×** | **48.6× / 27.2×** | **45.2× / 25.7×** |
| Ellis (2000) central, 2-flavor | ~~55.4×~~ | **32.3×** | **17.8×** | **18.6×** | **9.7×** | **9.1×** |
| Ellis (2000) central, 5-param ($|z_+|\le 0.01$) | ~~90.0×~~ | **46.1×** | **23.0×** | **24.2×** | **11.6×** | **10.9×** |
| Ellis (2000) central, 5-param ($|z_+|\le 0.05$) | ~~77.1×~~ | **41.2×** | **21.2×** | **22.3×** | **11.0×** | **10.3×** |
| $(\theta_P, m_u/m_d)$ scan worst-case: FLAG / Ellis | ~~614.8× / 30.8×~~ | **268.3× / 19.1×** | — | **127.1× / 11.6×** | — | — |

We also narrowed the scope statement for $0^+$: our $\eta \to \pi^0 S$ bound refutes Barducci et al.'s $^{12}\text{C}(17.23)$ (and hence joint $^4\text{He} + ^{12}\text{C}$) $0^+$ window (while $^8\text{Be}(18.15)$ is parity-forbidden for $0^+$), whereas a purely isoscalar $0^+$ scalar ($z_p = z_n$) explaining $^4\text{He}(20.21)$ *alone* is not constrained by isovector $\eta \to \pi^0 S$.

---

## Point 2: Narrowing the Headline Claim (Surviving Windows) & Deriving/Qualifying $J^P = 0^-$

**Reviewer request:**
> 2. Please narrow the headline claim that the remaining BSM windows are closed for all spin-parities: your own fits give chi2_min = 0.71 for 8Be(18.15) alone with the constraints applied, and 6.75 (3.69 with enlarged uncertainties) without 12C and PADME, so state that these cases survive; the 0- exclusion also needs a derivation or should be marked as not established.

**Changes made throughout `SOLUTION.md` (title, `## Result`, Summary Matrix, `## Claim`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`) and `verify.py`:**

1. **Narrowed headline claim and explicit survival reporting:**
   - Removed every sweeping claim that all remaining BSM windows are closed across all spin-parities.
   - Explicitly distinguished **closed multi-nucleus/PADME regimes** (all-4-ATOMKI $\chi^2_{\min} = 115.37$ LO / $108.60$ NLO; No-$^{12}$C + PADME $\chi^2_{\min} = 28.92$; $^8\text{Be}(18.15)$ + PADME $\chi^2_{\min} = 22.83$, newly added as benchmark `S3p`; $g_s^A = 0$ No-$^{12}$C $R_{^4\text{He}} \le 0.0125$; $^{12}\text{C}$ $0^+$ scalar; $f_a \sim 1$ GeV QCD axion; $2^\pm$; and ATOMKI's Dec 2026 $\tau_X = 4.9\pm 1.2$ ps lifetime claim) from **explicitly surviving windows**:
     - **Chiral spin-1 for $^8\text{Be}(18.15)$ alone (without PADME, S3):** explicitly reported as **surviving cleanly** with $\chi^2_{\min} = 0.71$ ($\mathcal{B}(K^+ \to \pi^+ X_{ee}) = 2.38\times 10^{-7}$).
     - **Chiral spin-1 without $^{12}\text{C}(17.23)$ and without PADME (S2b / S2c):** explicitly reported as **surviving** with $\chi^2_{\min} = 6.75$ (LO ChPT, 50% $^4$He ME error) and $\chi^2_{\min} = 3.69$ ($\pm 50\%$ NLO ChPT, 100% $^4$He ME error), tuned onto the strange-axial flat direction $v_A^*$ and predicting $\mathcal{B}(K^+ \to \pi^+ X_{ee}) = 3.61\times 10^{-6}$ testable by NA62.
     - **Purely isoscalar $0^+$ scalar for $^4\text{He}(20.21)$ alone:** explicitly marked as not constrained by isovector $\eta \to \pi^0 S$.
   - Added a master **Summary Matrix: Closed vs. Surviving Single-Boson BSM Windows** in `## Result`.

2. **Added self-contained derivation and verification for $J^P = 0^-$ (new Section 2b & `verify.py` Part 2b):**
   - **Exact parity selection rules (verified in `verify.py`):** $0^-$ is strictly forbidden in $^{12}\text{C}(17.23, 1^- \to 0^+)$ ($L=1 \implies P_f P_X (-1)^L = +1 \neq -1$, $R_{^{12}\text{C}} \equiv 0$, $12.0\sigma$ against ATOMKI) and $^4\text{He}(20.21, 0^+ \to 0^+)$, while allowed in $^8\text{Be}(18.15)$, $^8\text{Be}(17.64)$, and $^4\text{He}(21.01, 0^- \to 0^+)$.
   - **Specific $f_a \sim 1$ GeV QCD axion (`arXiv:2009.05578`):** Explicitly verified that the chiral-potential double-axion vertex $\mathcal{L}_{aa\pi\pi} \supset \frac{m_a^2}{2F_\pi^2} a^2 \pi^+\pi^-$ gives $\mathcal{B}(K^+ \to \pi^+ a a) \simeq 1.7\times 10^{-5}$ (`arXiv:2012.02142`), excluded by $8095\times$ by NA62's prompt search $\mathcal{B}(K^+ \to \pi^+ a a)\mathcal{B}_{ee}^2 < 2.1\times 10^{-9}$ (`arXiv:2307.04579`, ruling out all prompt $\mathcal{B}_{ee} > 0.0111$).
   - **Generic (non-QCD-axion) $0^-$ pseudoscalar without $^{12}\text{C}(17.23)$ — marked as surviving / exclusion not established:** Using exact non-relativistic nuclear widths (correcting the minor `228` $\to$ `288` typo in Table 2 of `arXiv:2212.06453`) with SINDRUM-I ($|h_p - h_n|\sqrt{\mathcal{B}_{ee}} \le 2.591\times 10^{-3}$) and MEG II, our explicit 9-parameter profiled fit yields **$\chi^2_{\min} = 0.66$** for $^8\text{Be}(18.15)$ alone and **$\chi^2_{\min} = 2.04$** ($1.79$ at 100% $^4$He ME error; $2.64$/$2.03$ at $\omega_{^4\text{He}} = 20.49$ MeV) for $^8\text{Be}(18.15) + ^8\text{Be}(17.64) + ^4\text{He}(21.01)$. Because a generic ALP with an explicit bare mass term is not bound by the QCD-axion $m_a^2/(2F_\pi^2)$ vertex and single-$a$ kaon/$\eta$ decay constraints have $\mathcal{O}(p^4)$ $O_8$ vs $O_8'$ ChPT ambiguities (`arXiv:2009.05578`), we explicitly mark this non-QCD $0^-$ window without $^{12}\text{C}$ as **surviving / exclusion not established**.
