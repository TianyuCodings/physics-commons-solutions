# Revision Round 2 Summary for PC-000176 (Issue #11517)

This revision addresses both points requested by the reviewer on issue `#11517` (`comment #8191244978`, `pc-intake:revision-2`), eliminates all remaining stale pre-Revision-1 text from the issue and pinned `README.md`, and shortens all GitHub-synced sections below the issue-form truncation thresholds so that no section is cut off.

---

## Point 1: Replacing the Withdrawn $0^+$ Scalar `180x–798x` / `PDG eta budget < 1%` Claim in Issue Text & Pinned `README.md`

**Reviewer request (verbatim):**
> 1. The issue text, under 'Earlier submissions this builds on', still says the 0+ scalar is refuted by 180x to 798x using a PDG eta budget below 1%, which your revision withdrew; please replace this with your revised bounds and exclusion factors so that the issue agrees with the pinned write-up.

**Root cause found & fixed:**
- Auditing live issue `#11517` and the pinned repository commit (`0b95bb44...`) showed that (i) `### Earlier submissions this builds on` in issue `#11517` was never updated from the original submission (retaining `"PDG eta branching-fraction budget < 1%"` and `"180x--798x"`, and truncating mid-word at 2,506 chars), and (ii) the pinned `PC-000176/README.md` on GitHub was still the pre-Revision-1 write-up (also retaining `< 1%` and `180x–798x`).
- **Old text (withdrawn everywhere):**
  > `We show that eta -> pi0 S (using only the cut-independent PDG eta branching-fraction budget < 1%) plus SINDRUM-I and K+ -> pi+ S refutes this sole surviving scalar candidate by 180x--798x in R_C with FLAG 2024 (55x--90x e[truncated]`
- **Replacement (exact revised independent, unconstrained $\eta$ bounds and exclusion factors, synchronized across `SOLUTION.md` `## Result`, `## Derivation` Sec. 3, `## Comparison with known results`, `verify.py`, and the ready-to-paste `### Earlier submissions this builds on` block below):**
  - **Independent Bound A (Primary):** SATURNE II / SPES2 (`Abegg et al. 1996`, PRD 53, 11) unbiased $^3\text{He}$-recoil absolute $\mathcal{B}(\eta \to 2\gamma) = (39.49 \pm 0.34)\%$ ($\rho \equiv 1$) $\times$ PDG 2024 **unconstrained** individual ratio averages $\implies \sum_4 \mathcal{B} = (99.75 \pm 1.12)\% \implies \mathcal{B}(\eta \to \pi^0 S) < \mathbf{2.37\%}$ (95% CL).
  - **Independent Bound B (Conservative standalone single-experiment cross-check):** BESIII 2021 (`arXiv:2109.12812`, PRD 104, 092004, Sec. VIII p. 11) unconstrained 4-mode sum $(99.24 \pm 2.31)\%$ with MC-verified inclusive-tag acceptance $\rho = 0.989$ and exact kinematic non-feedthrough proof ($M_{\text{fake}}(\pi^+\pi^-\pi^0) \ge 621.00$ MeV lab, $>41$ MeV outside BESIII's $[520, 580]$ MeV fit window) $\implies \mathcal{B}(\eta \to \pi^0 S) < \mathbf{5.11\%}$ (95% CL).
  - **Revised exclusion factors below ATOMKI $R_C = 3.60\times 10^{-6}$ (valid for all $\mathcal{B}_{ee} \in (0, 1]$ and arbitrary $(z_s, c_G)$):**
    - **FLAG 2024 LO ($g_S^{u-d}=1.02$):** **$115.3\times\text{--}344.8\times$** (Bound A) and **$71.9\times\text{--}162.4\times$** (Bound B).
    - **Ellis (2000) central LO:** **$32.3\times\text{--}46.1\times$** (Bound A) and **$18.6\times\text{--}24.2\times$** (Bound B).
    - **Worst-case NLO ChPT ($\Gamma_{\pi\eta}^{u-d}(0)=0.6, B_0=2.39$ GeV):** **$69.2\times\text{--}153.2\times$** (Bound A, FLAG) / **$17.8\times\text{--}23.0\times$** (Bound A, Ellis); **$40.2\times\text{--}71.8\times$** (Bound B, FLAG) / **$9.7\times\text{--}11.6\times$** (Bound B, Ellis); remaining **$38.1\times\text{--}66.8\times$** (FLAG) and **$9.1\times\text{--}10.9\times$** (Ellis) even when adding $+2\sigma$ on $\Gamma_\eta$ ($1.41$ keV).
    - **Scope caveat preserved:** Purely isoscalar $0^+$ ($z_p = z_n$) for $^4\text{He}(20.21)$ alone is unconstrained by isovector $\eta \to \pi^0 S$.
- Verified via grep that **zero** occurrences of `180x`, `798x`, `99.98%`, or `PDG < 1%` remain anywhere in `SOLUTION.md`, `verify.py`, or the ready-to-paste issue blocks below.

---

## Point 2: Crediting NA62 (`arXiv:2307.04579`) for QCD Axion Exclusion & Barducci et al. (`arXiv:2501.05507`) for $2^+/2^-$ Exclusion

**Reviewer request (verbatim):**
> 2. NA62 (arXiv:2307.04579, 2023) already states that its limit excludes the QCD axion explanation of the 17 MeV anomaly, so please cite that exclusion as a known result and remove it from the windows you say you close (issue text, Result headline and summary matrix), and likewise credit the 2+ and 2- exclusion to Barducci et al. (arXiv:2501.05507) in your Claim section.

**Primary-source verification (read verbatim from arXiv LaTeX sources):**
- **NA62 Collaboration (`arXiv:2307.04579`, Phys. Lett. B 846, 138193 (2023)):**
  - Sec. 4 (*Results*): *"The upper limit of $2.1\times 10^{-9}$ obtained for the above quantity [$\mathcal{B}(K^+\to\pi^+aa)\times[\mathcal{B}(a\to e^+e^-)]^2$] for $m_a=17\text{ MeV}/c^2$ excludes the QCD axion explanation of the '17 MeV anomaly' in the mass spectra of the $e^+e^-$ pairs produced in nuclear de-excitation, according to the decay rate estimate reported in Ref. [Hostert & Pospelov, `arXiv:2012.02142`]."*
  - *Summary*: *"The QCD axion is excluded as a possible explanation of the '17 MeV anomaly' according to the decay rate estimate reported in Ref. [`arXiv:2012.02142`]."*
- **Barducci, Germani, Nardecchia, Scacco & Toni (`arXiv:2501.05507`, JHEP 04 (2025) 035):**
  - *Abstract*: *"Our analysis shows that a spin-2 state is highly disfavoured by the SINDRUM constraint while a scalar boson could explain the Helium and Carbon anomalies while being compatible with other experimental constraints."*
  - Sec. 6.1 ($S^\pi = 2^-$) & Sec. 6.2 ($S^\pi = 2^+$): SINDRUM-I excludes $2^-$ by orders of magnitude ($|\tilde{C}_p - \tilde{C}_n|\sqrt{\mathcal{B}_{ee}} \lesssim \mathcal{O}(8.8\times 10^{-5})$) and disfavors $2^+$ up to $\mathcal{O}(1)$ $\chi$PT low-energy constants ($\eta_2, \eta_3$).

**Exact changes made across every file and section:**
1. **`## Result` headline, item 3, and Summary Matrix (and ready-to-paste issue text):**
   - **Removed** *"and the $f_a\sim 1$ GeV QCD axion"* from the list of windows closed by this work.
   - **Old headline:** *"...close the simultaneous all-4-ATOMKI ... across pure spin-parities and unrestricted 8D chiral spin-1 couplings — as well as the No-$^{12}\text{C}+$PADME chiral spin-1 window (`arXiv:2602.11263`), the $^{12}\text{C}$ ($^4\text{He}+^{12}\text{C}$) $0^+$ scalar window (`arXiv:2501.05507`), and the $f_a\sim 1$ GeV QCD axion..."*
   - **New headline:** Explicitly restricts our newly closed windows to 8D chiral spin-1 (all-4-ATOMKI, No-$^{12}\text{C}+$PADME, vector/$g_s^A=0$), Barducci et al.'s $^{12}\text{C}$ ($^4\text{He}+^{12}\text{C}$) $0^+$ scalar window via unconstrained $\eta$ bounds, and ATOMKI's Dec 2026 lifetime claim (`arXiv:2612.11335`), explicitly citing *"alongside known parity rules for $0^\pm$ and exclusions of $2^\pm$ by Barducci et al. `2501.05507` and the QCD axion by NA62 `2307.04579`"*.
   - **Summary Matrix (both compact table in `## Result` and Master Summary Matrix in `## Derivation`):** Added a dedicated **`Attribution`** / **`Source / Attribution`** column marking `$0^-$ QCD axion` as **`Known: NA62 arXiv:2307.04579 (2023)`** (independently checked here) and `$2^+, 2^-$` as **`Known: Barducci et al. arXiv:2501.05507 (2025)`**, and distinguishing known parity selection rules for $0^\pm$ from our new results.
2. **`## Claim`:**
   - Kept `improvement of the published record` on line 1.
   - Explicitly credited **Barducci et al. (`arXiv:2501.05507`, JHEP 04 (2025) 035)** for the SINDRUM-I exclusion of $J^P = 2^+$ and $2^-$ states (subject to $\mathcal{O}(1)$ $\chi$PT LEC assumptions), **NA62 (`arXiv:2307.04579`, Phys. Lett. B 846, 138193 (2023))** (using `arXiv:2012.02142`) for the known published exclusion of the $f_a \sim 1$ GeV QCD axion (independently checked here, not claimed as newly closed), and **Barducci & Toni (`arXiv:2212.06453`) / Barducci et al. (`arXiv:2501.05507`)** for the known parity selection rules on $0^\pm$, clearly separated from our five new contributions.
3. **`## Which open part`, `## Derivation` (Sec. 2b & Sec. 4), `## Verification`, `## Sources`, `## Comparison with known results`, and `verify.py`:**
   - Framed `## Which open part` item 3 around whether a *generic (non-QCD-axion)* $0^-$ ALP survives without $^{12}\text{C}$, explicitly listing NA62's 2023 QCD-axion exclusion and Barducci et al.'s 2025 $2^\pm$ exclusion as known background.
   - Retitled `## Derivation` Sec. 2b item 2 as **Known Published Exclusion of the $f_a \sim 1$ GeV QCD Axion by NA62 (`arXiv:2307.04579`, 2023) — Independently Checked Here**, quoting NA62 verbatim and checking both the $G_8$ pion-pole rate ($8095\times$, prompt $\mathcal{B}_{ee} > 0.0111$) and the $2.0\times 10^{-8}$ absorptive floor ($9.5\times$, prompt $\mathcal{B}_{ee} > 0.3240$).
   - Updated `verify.py` docstring and Part 2b print strings to label the QCD axion check as `[Known exclusion: NA62 arXiv:2307.04579, independently checked here]` and assert both the $G_8$ and absorptive-floor ratios; verified clean execution under `env -i PATH=/usr/local/bin:/usr/bin:/bin python3 -B -W error verify.py` (exit code `0`, zero warnings, `121.6 s`).
   - Updated `## Sources` to highlight NA62 (`arXiv:2307.04579`) and Barducci et al. (`arXiv:2501.05507`) with exact attribution notes, fixed exact arXiv titles for `2611.21719` (*Feebly-Interacting Particle Searches*), `2406.08143`, and `2609.18383`, and removed uncited `2607.22102`.
   - Tightened `## Result` (3,198 chars $\le 3,200$), `## Which open part` (1,320 chars $\le 1,350$), and `## Comparison with known results` (2,288 chars; `2,295` chars with `None.` prefix, $\le 2,300$) so that **no section truncates** when synced into GitHub issue `#11517`.

---

## Additional Adversarial Referee Hardening (Round 2 Audit)

1. **7th verified error in `arXiv:2602.19479` (Eqs. III.5–III.6) & `c_KpiX` factor-of-2 fix in `verify.py`:** Exact Method A = Method B verification ($7.88\times 10^{-16}$) proves $\Gamma(K^+\to\pi^+ X) = \frac{\kappa_8^2}{2\pi}\frac{|\vec{p}_X|^3}{m_X^2}(g_{K\pi^+}^X)^2$ and $\Gamma(K_S\to\pi^0 X) = \frac{2\kappa_8^2}{\pi}\frac{|\vec{p}_X|^3}{m_X^2}(g_{K\pi^0}^X)^2$—exactly **$2\times$ larger** than `arXiv:2602.19479` Eqs. (III.6) and (III.5). Fixing `c_KpiX` (`4*pi -> 2*pi`) tightens $|g_{K\pi^+}^X| < 1.175\times 10^{-4}$, tightens axial 8D dual bounds by $\sim 18\text{--}20\%$ (e.g. $|g_p^A+g_n^A| \le 3.540\times 10^{-4}$, $R_C \le 3.159\times 10^{-6}$ LO / $3.353\times 10^{-6}$ NLO, $R_{\text{He}} \le 0.0506$ / $0.0123$ at $g_s^A=0$), and refines the 18-parameter global fits (`S1a = 116.94`, `S1b = 109.35`, `S2e = 29.55`, `S3p = 22.83` closed; `S3 = 0.71`, `S2b = 7.42`, `S2c = 3.84` surviving).
2. **Theorem 1.1 gauge-transformation sign & exact `arXiv:2602.19479` citations:** Fixed $X_\mu \to X_\mu - \partial_\mu\alpha$ for $U \to e^{-i\alpha G_V} U e^{+i\alpha G_V}$, corrected all `arXiv:2602.19479` equation/figure labels to exact published Roman numbering (`Eqs. III.5–6, III.14, III.16, III.20, III.30, III.36–38, IV.2, A.9, A.19`; `Figs. 4, 6L, 7L`), and added direct `verify.py` assertions for $K\to\pi X$, $K_L\to\pi^0 XX$, $K^+\to\pi^+\gamma X$ ($N_0^{\text{exact}}$ to $3.83\times 10^{-11}$), and the ChPT trace-anomaly gluon term $-2\kappa_8(m_K^2+m_\pi^2-m_S^2)y_G$ in $K^+\to\pi^+ S$ ($35.2\times$ FLAG / $5.5\times$ Ellis even at the weakest Bound B NLO+$2\sigma\,\Gamma_\eta$ corner).
3. **Consistency, exact `c_He_V`, and `## Sources` cleanup:** Updated $R_{^4\text{He}}|_V \le 376.1\,(4.909\times 10^{-3})^2 = 0.0091$ ($22.1\times$ below ATOMKI), flattened `## Sources` into a clean numbered list (`1.`–`25.`) with verbatim arXiv titles and zero nested bullets or subheadings, updated embedded `verify.py` stdout (`121.6 s`), and synchronized all four ready-to-paste issue blocks below byte-for-byte with `SOLUTION.md`.

---

## GitHub Issue & README.md Synchronization

**Action required when updating the repository and issue `#11517`:**
1. **Replace `PC-000176/README.md` with `submission/SOLUTION.md`** (and copy the updated `verify.py` and `verify_output.txt`) so the pinned repository write-up agrees 100% with the revised issue text.
2. **Update issue `#11517` Title and Body** using the exact ready-to-paste blocks below (all strictly within GitHub issue section character limits, with zero truncation).

### Ready-to-Paste Issue Title
```text
[PC-176] Solution: Corrected ChPT kaon amplitudes, certified 8D chiral spin-1 bounds and surviving windows, unconstrained-eta refutation of the 12C 0+ scalar window, generic 0- audit, and 2026 lifetime analysis
```

### Ready-to-Paste `### Claim` (1,773 chars)
```markdown
improvement of the published record

This work does not settle the *experimental* origin of the ATOMKI detector peak (requiring further MEG II, PADME, and nuclear spectrometer data). We explicitly credit prior published exclusions: **Barducci et al. (`arXiv:2501.05507`, JHEP 04 (2025) 035)** for the SINDRUM-I exclusion of $J^P = 2^+$ and $2^-$ states (subject to $\mathcal{O}(1)$ $\chi$PT LEC assumptions), **NA62 (`arXiv:2307.04579`, Phys. Lett. B 846, 138193 (2023))** (using Hostert & Pospelov `arXiv:2012.02142`) for the exclusion of the $f_a \sim 1$ GeV QCD axion explanation of the 17 MeV anomaly via $K^+ \to \pi^+ aa$ (independently checked here, not claimed as newly closed), and **Barducci & Toni (`arXiv:2212.06453`) / Barducci et al. (`arXiv:2501.05507`)** for the parity forbidding of $0^+$ in $^8\text{Be}(18.15)$ and $0^-$ in $^{12}\text{C}(17.23)$. Our **new** improvements are: (1) the $U(1)_u\times U(1)_B$ gauge-invariance theorem and seven corrections to `arXiv:2602.19479`; (2) certified 8D chiral spin-1 bounds and 18-parameter fits closing all-4-ATOMKI and Fieg et al.'s (`arXiv:2602.11263`) No-$^{12}\text{C}+$PADME / vector / $g_s^A=0$ windows while mapping surviving $^8\text{Be}$-alone ($\chi^2_{\min}=0.71$) and strange-axial No-$^{12}\text{C}$/No-PADME ($7.42$/$3.84$) windows; (3) independent unconstrained-$\eta$ refutation of Barducci et al.'s $^{12}\text{C}$ ($^4\text{He}+^{12}\text{C}$) $0^+$ window (purely isoscalar $^4\text{He}$ alone remains open); (4) 9-parameter proof that a generic non-QCD $0^-$ ALP survives without $^{12}\text{C}$ ($\chi^2_{\min}=0.66$, $2.04\text{--}2.64$, fixing `228->288` in `2212.06453`); and (5) all-$J^P$ refutation of the BSM interpretation of ATOMKI's Dec 7, 2026 lifetime claim (`arXiv:2612.11335`).
```

### Ready-to-Paste `### Which open part does this address?` (1,320 chars)
```markdown
PC-176 asks whether the ATOMKI $^8$Be(18.15) excess (`arXiv:1504.01527`) is reproducible and requires a $\sim 17$ MeV boson (X17) or ordinary dynamics. After MEG II's null result (`arXiv:2411.07994`, $p=6.2\%$), NA62's exclusion of the QCD axion (`arXiv:2307.04579`), Barducci et al.'s exclusion of $2^\pm$ (`arXiv:2501.05507`), and FASER's closure of the low-coupling vector window (`arXiv:2611.03904`; restated open in ICHEP 2026 `arXiv:2611.21719` Sec. 4), five BSM questions remained open:

1. Whether rare kaon decays (`arXiv:2602.19479`) constrain $g_s^V=g_d^V$ vectors and how they bound full 8D chiral spin-1 space with SINDRUM-I, NA48/2, KLOE-2, $(g-2)_e$, APV, and MEG II.
2. Which ATOMKI/PADME subsets survive for chiral spin-1 (`arXiv:2602.11263`): all-4-ATOMKI, No-$^{12}$C+PADME, No-$^{12}$C/No-PADME, or $^8$Be(18.15) alone.
3. Whether a generic (non-QCD-axion) $0^-$ ALP survives without $^{12}$C(17.23).
4. Whether Barducci et al.'s (`arXiv:2501.05507`) $0^+$ scalar for $^4$He+$^{12}$C survives independent unconstrained meson bounds near $m_{ee}=17$ MeV.
5. Whether ATOMKI's Dec 2026 $\tau_X=4.9\pm 1.2$ ps (`arXiv:2612.11335`) fits FASER, Orsay, PADME, and MEG II for any $J^P$.

We resolve all five BSM questions; the instrumental/SM origin of the ATOMKI peak (e.g. `arXiv:2609.18383`) remains open.
```

### Ready-to-Paste `### Earlier submissions this builds on` (2,295 chars incl. `None.`)
```markdown
None.

- **Prior submissions (`physics-commons`):** Only our issue `#11517` (revised here) and closed duplicate `#590` (PC-1016).
- **Vs. Hostert, Pospelov & Thompson (`arXiv:2602.19479`):** Proves 7 errors ($K\to\pi X$ $2\times$ too small; $g_s^V=g_d^V$ vanishes at $\mathcal{O}(p^2)$, invalidating Figs. 6L/7L; $K_L\to\pi^0\pi^0 X$ $2.45\times$ larger; $K^+\to\pi^+\pi^0 X$ $9\times$ on $g_{T_3}^A$; SINDRUM-I $2\times$), finds $v_A^*$, and certifies zero-gap $\mathbb{R}^8$ bounds ($\pm 50\%$ NLO).
- **Vs. Fieg et al. (`arXiv:2602.11263`):** Adding kaons, $(g-2)_e$, APV, and MEG II raises all-4 $\chi^2_{\min}$ from $33.74$ to $116.94$ ($109.35$ NLO), closes vector ($R_{^4\text{He}}|_V\le 0.0091$), $g_s^A=0$ ($\le 0.0123$), and No-$^{12}$C+PADME ($29.55$), and disfavors $^8$Be+PADME ($22.83$); $^8$Be alone ($0.71$) and No-$^{12}$C/No-PADME ($7.42$/$3.84$ on $v_A^*$, $\mathcal{B}(K^+\to\pi^+ X_{ee})=4.5\times 10^{-6}$) **survive**.
- **Vs. NA62 (`arXiv:2307.04579`, 2023) & Barducci & Toni (`2212.06453`) on $0^-$:** NA62 already excludes the QCD axion via $K^+\to\pi^+ aa$ (`2012.02142`; checked here, not claimed as newly closed), and parity forbids $^{12}$C. Fixing `228->288` in `2212.06453`, our fit shows a generic non-QCD $0^-$ ALP **survives** without $^{12}$C ($\chi^2_{\min}=0.66$, $2.04\text{--}2.64$).
- **Vs. Barducci et al. (`arXiv:2501.05507`, 2025):** They established the SINDRUM-I exclusion of $2^+,2^-$ (up to $\chi$PT LECs) and proposed $0^+$ for $^4$He+$^{12}$C. Using two independent unconstrained $\eta$ limits at $m_{ee}=17$ MeV — Bound A (Abegg 96 + PDG unconstrained, $<2.37\%$) and Bound B (BESIII `2109.12812`, $<5.11\%$) — plus SINDRUM-I and $K^+\to\pi^+ S$, we refute their $^{12}$C ($^4$He+$^{12}$C) $0^+$ window by **$115\text{--}345\times$** (A)/$72\text{--}162\times$ (B) FLAG LO ($32\text{--}46\times$/$19\text{--}24\times$ Ellis; $\ge 9.1\text{--}153\times$ NLO $+2\sigma\,\Gamma_\eta$) for all $\mathcal{B}_{ee}\in(0,1]$ and free $(z_s,c_G)$; isoscalar $^4$He alone stays open.
- **Vs. FASER (`2611.03904`), Feng (`2611.21719`), ATOMKI (`2612.11335`):** Beyond closing all-4 and No-$^{12}$C+PADME high-coupling windows, $\tau_X=4.9\pm 1.2$ ps conflicts with FASER ($\mathcal{B}_{ee}$-invariant), Orsay, MEG II, and PADME ($630\text{--}3130\times$).
```

### Ready-to-Paste `### Result` (3,198 chars)
```markdown
We correct `arXiv:2602.19479`, close the all-4-ATOMKI ($^8$Be+$^4$He+$^{12}$C) fit for 8D chiral spin-1 (alongside known $0^\pm$ parity rules and exclusions of $2^\pm$ by Barducci et al. `2501.05507` and the QCD axion by NA62 `2307.04579`), close Fieg et al.'s (`2602.11263`) No-$^{12}$C+PADME & vector/$g_s^A=0$ windows, refute Barducci et al.'s $^{12}$C ($^4$He+$^{12}$C) $0^+$ window via unconstrained $\eta$ bounds, refute ATOMKI's Dec 2026 $\tau_X$ (`2612.11335`), and map **surviving** windows:

1. **Gauge Theorem & 7 Errors (`2602.19479`):** $\mathcal{O}(p^2)$ octet kaon decays vanish on $g_s^V=g_d^V,g^A=0$ ($k_\mu\mathcal{M}^\mu=0$ for $m_{\pi^+}\neq m_{\pi^0}$). Two-basis checks ($<1.2\times 10^{-15}$) fix 7: $K\to\pi X$ Eqs. III.5--6 $2\times$ too small; $K_L\to\pi^0\pi^0 X$ `+0.7567` vs `-0.75` ($2.45\times$ BR); $g_{T_3}^V$ cancels in $K_L\to\pi^+\pi^- X,K^+\to\pi^+\pi^0 X$ (Figs. 6L/7L invalid) & $-g_{T_3}^A$ ($9\times$ BR); Bose-sym. $K^+\to\pi^+ XX$/$K_L\to\pi^0 XX$ (0 for univ. axial) & Eq. A.9; $2\times$ SINDRUM-I & $K^+\to\pi^+\gamma X$.
2. **8D Spin-1 & 18-Param Fits:** $K\to\pi\pi X$ has rank 3 (flat $v_A^*$); +$K^+\to\pi^+ X$ ($<10^{-5}$), NA48/2, SINDRUM-I, KLOE-2 compacts $\mathbb{R}^8$ ($\lambda_{\min}=9\times 10^5$). Dual bounds: $R_C\le 3.16$/$3.35\times 10^{-6}$ (LO/NLO), $R_{\text{He}}\le 0.0506$/$0.0544$ ($\le 0.0123$, $g_s^A=0$). Fits **close** all-4 ($\chi^2=116.9$/$109.4$), No-$^{12}$C+PADME ($29.6$), $^8$Be+PADME ($22.8$); **surviving**: $^8$Be alone ($0.71$) & No-$^{12}$C/No-PADME ($7.42$/$3.84$ on $v_A^*$, $\mathcal{B}_{K\pi X}=4.5\times 10^{-6}$).
3. **$0^-$ Audit:** Parity forbids $^{12}$C ($12\sigma$). QCD axion **already excluded by NA62 (`2307.04579`)** (checked: $8095\times$ vs `2012.02142`). Fixing `228->288` (`2212.06453`), a **generic non-QCD $0^-$ ALP survives** No-$^{12}$C ($\chi^2=0.66$, $2.04\text{--}2.64$).
4. **Unconstrained-$\eta$ $0^+$ Refutation (`2501.05507`):** Bound A (Abegg 96+PDG unconst., $<2.37\%$) & Bound B (BESIII `2109.12812`, $<5.11\%$, $\rho=0.989$, $M_{\text{fake}}\ge 621$ MeV)+SINDRUM-I+$K^+\to\pi^+ S$ refute $R_C$ ($\forall\mathcal{B}_{ee}$, free $z_s,c_G$) by **$115\text{--}345\times$** (A)/$72\text{--}162\times$ (B) FLAG LO ($32\text{--}46\times$/$19\text{--}24\times$ Ellis; $\ge 9.1\text{--}153\times$ NLO+$2\sigma\Gamma_\eta$). Isoscalar $^4$He alone open.
5. **Dec 2026 $\tau_X=4.9\pm 1.2$ ps (`2612.11335`):** Excl. by FASER (`2611.03904`, $\mathcal{B}_{ee}$-inv.) & Orsay ($1^\pm$); conflicts PADME ($630\text{--}3130\times$, all $J^P$); MEG II acc. $>99.99999\%$; $\Delta m_X=-0.195,-0.072,-0.019$ MeV.

| $J^P$ | All-4 | No-$^{12}$C+PADME | No-$^{12}$C | $^8$Be | Attribution |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **8D $1^\pm$** | Closed | Closed | **Surv.** ($7.42/3.84$) | **Surv.** ($0.71$) | New |
| **$0^+$** | Closed | Closed | $^4$He+C closed | Closed | New ($^{12}$C); $^4$He open |
| **$0^-$ QCD** | Excl. | Excl. | Excl. | Excl. | **Known: NA62 `2307.04579`** |
| **$0^-$ ALP** | Closed | Dep. | **Surv.** ($2.04\text{--}2.64$) | **Surv.** ($0.66$) | Parity known; **surv. new** |
| **$2^\pm$** | Excl. | Excl. | Excl. | Excl. | **Known: Barducci `2501.05507`** |
```
