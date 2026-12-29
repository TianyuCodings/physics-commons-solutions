# Revision Summary for PC-000154 (Issue #11513, `revision-1`)

All three reviewer requests from `revision-1` on [issue #11513](https://github.com/OpenRSI-Foundation/physics-commons/issues/11513) have been addressed in full in `SOLUTION.md` and independently verified in `verify.py` (`python3 -W error verify.py`, exit code `0`, runtime `0.72 s`).

---

## 1. Qualification of Normal-Ordering Decisiveness Across All Three NuFIT 7.0 Atmospheric-Data Regimes

**Reviewer request:** *Please qualify the claim that normal ordering is decisive regardless of cosmology (and the oscillation Bayes factor of 1153 to 2101): NuFIT 7.0 also gives Δχ² = 5.0 with its own IceCube analysis and 2.1 without atmospheric data (factors of about 12 and 3) and warns that the preference is fragile, so state the conclusions that depend on this factor for those cases too.*

**Changes made (`SOLUTION.md` Result §1 & §2, Which open part, Derivation §1 & §5, Verification, Comparison; `verify.py` Check 6):**
- Removed the unqualified claim that terrestrial oscillations alone ($B_{\rm osc} = 1{,}153\text{--}2{,}101$) render Normal Ordering decisive regardless of cosmology.
- Added all three NuFIT 7.0 (`arXiv:2612.27390`, Abstract, Secs. 5.3–5.4, 7) oscillation regimes side-by-side (alongside Bari 2026 `ALL` / `ALL - Atmos` and Valencia 2026):
  - **External atmospheric $\chi^2$ tables (`ATM-tables`):** $\Delta\chi^2_{\rm IO-NO} = 14.2$, $B_{\rm osc} = 1{,}211.97$, $P_{\rm osc}(\mathrm{NO}) = 99.92\%$ (Valencia $14.1 \Rightarrow 1{,}152.9$; Bari $15.3 \Rightarrow 2{,}100.6$).
  - **NuFIT 7.0's own 8-year IceCube/DeepCore analysis (`ATM-IC23`):** $\Delta\chi^2_{\rm IO-NO} = 5.0$, $B_{\rm osc} = 12.18$, $P_{\rm osc}(\mathrm{NO}) = 92.41\%$.
  - **Without atmospheric data (`no ATM`):** $\Delta\chi^2_{\rm IO-NO} = 2.1$, $B_{\rm osc} = 2.86$, $P_{\rm osc}(\mathrm{NO}) = 74.08\%$ (NuFIT 7.0 Sec. 5.4: *"no significant preference for any ordering"*; Bari `ALL - Atmos`: $2.0\sigma$, $\Delta\chi^2 \approx 4.0$).
- Explicitly documented NuFIT 7.0's fragility warnings (KM3NeT/ORCA $2.9\sigma$ NO / $3.6\sigma$ IO tension with reactors in $|\Delta m^2_{3\ell}|$; preliminary Neutrino 2026 SK I–VI update lowering SK's intrinsic $\Delta\chi^2$ by $\sim 2$ units from $5.69$ to $3.69$, shifting `ATM-tables` toward $\Delta\chi^2 \approx 12.2 \Rightarrow B_{\rm osc} \approx 445.9$; and percent-level $|\Delta m^2_{3\ell}|$ systematics where a $1\text{--}3\%$ shift can flip the ordering, echoed by Bari 2026 for water/ice energy reconstruction).
- Recomputed and tabulated $B_{\rm tot} = B_{\rm osc} \times B_{\rm prior\text{-}vol} \times B_{\rm cosmo\text{-}data}$, equal-prior $P(\mathrm{NO})$, and the oscillation share $\ln B_{\rm osc}/\ln B_{\rm tot}$ across all 18 cosmological likelihoods and all three oscillation regimes (and verified $<3\%$ floor-shift sensitivity of $B_{\rm cosmo}$ between `ATM-IC23` and `ATM-tables` floors):

| Metric / Tier (flat-$m_0$ / flat-$\Sigma$ priors) | Old (Issue #11513) | New: `no ATM` ($\Delta\chi^2=2.1$) | New: `ATM-IC23` ($\Delta\chi^2=5.0$) | New: `ATM-tables` ($\Delta\chi^2=14.2$) |
| :--- | :---: | :---: | :---: | :---: |
| Oscillation-only $B_{\rm osc}$ ($P_{\rm osc}(\mathrm{NO})$) | $1{,}153\text{--}2{,}101$ only | $2.86$ ($74.08\%$) | $12.18$ ($92.41\%$) | $1{,}212$ ($99.92\%$; range $1{,}153\text{--}2{,}101$) |
| **T1A:** Qu 2026 DE-free $B_{\rm tot}$ ($P_{m_0}$) | *(lumped as $>1.3\times 10^3$)* | $3.2\,/\,3.5$ ($76.0\%$) — **not decisive** | $13.5\,/\,14.9$ ($93.1\%$) — **not decisive** | $1{,}340\,/\,1{,}482$ ($99.93\%$) — decisive* |
| **T3A:** $w_0 w_a$CDM prof $B_{\rm tot}$ ($P_{m_0}$) | *(lumped as $>1.3\times 10^3$)* | $4.5\,/\,5.6$ ($82.0\%$) — **not decisive** | $19.4\,/\,23.7$ ($95.1\%$) — **not decisive** | $1{,}927\,/\,2{,}361$ ($99.95\%$) — decisive* |
| **T4C:** SPT-3G D1 QE $\Lambda$CDM $B_{\rm tot}$ ($P_{m_0}$) | *(lumped as $>1.3\times 10^3$)* | $25.8\,/\,32.6$ ($96.3\%$) — **not decisive** | $109.9\,/\,138.8$ ($99.1\%$) — $\Lambda$CDM-dependent | $10{,}936\,/\,13{,}811$ ($99.99\%$) — decisive* |
| **T4A:** DESI+PR4 CamSpec prof $B_{\rm tot}$ ($P_{m_0}$) | *(lumped as $>1.3\times 10^3$)* | $37.9\,/\,47.6$ ($97.4\%$) — **not decisive** | $161.4\,/\,202.9$ ($99.4\%$) — $\Lambda$CDM-dependent | $16{,}053\,/\,20{,}185$ ($99.99\%$) — decisive* |
| **T4B:** DESI+PR4 CamSpec eff $B_{\rm tot}$ ($P_{m_0}$) | *(lumped as $>1.3\times 10^3$)* | $77.4\,/\,95.3$ ($98.7\%$) — **not decisive** | $329.9\,/\,406.4$ ($99.7\%$) — $\Lambda$CDM-dependent | $32{,}816\,/\,40{,}431$ ($>99.99\%$) — decisive* |
| Oscillation share of $\ln B_{\rm tot}$ (all 18 tiers) | $73\text{--}99\%$ | $23\text{--}91\%$ | $42\text{--}96\%$ | $67\text{--}99\%$ ($71\text{--}99\%$ excl. `T4B`) |

*\*Conditional on trusting external atmospheric $\chi^2$ tables (NuFIT 7.0 explicitly warns this preference is fragile). Under `no ATM`, NO never reaches $B_{\rm tot} > 100$ in any of the 18 cosmological likelihoods under flat-$m_0$/flat-$\Sigma$ priors; under `ATM-IC23`, all 12 non-$\Lambda$CDM / extended / DE-free tiers stay below $100$ under flat-$m_0$/flat-$\Sigma$ priors.*

---

## 2. Correction of Theorem 2 (IO $\eta/\gamma$ Bound) and Its Statistical-Tension Corollary

**Reviewer request:** *Please correct Theorem 2 and its corollary: in the inverted-ordering proof η/γ is not bounded by the square root of |Δm²32/Δm²31| (it tends to the full ratio at large m3, although the conclusion still holds with that larger bound), and a model-dependent cosmological upper limit such as Σ < 0.41 eV can only show tension at its confidence level under its assumptions, not strictly falsify standard relic-neutrino cosmology.*

**Changes made (`SOLUTION.md` Result §2, Which open part, Derivation §3, Verification, Comparison; `verify.py` Checks 3 & 9):**
- **Corrected Theorem 2 IO proof:**
  - **Old (erroneous):** Claimed $\eta/\gamma \le \sqrt{|\Delta m^2_{32}|/|\Delta m^2_{31}|} \le 1.0448$ (and checked `math.sqrt(dm32_hi / (dm32_lo - dm21_hi))` in `verify.py`).
  - **New (exact):** Rationalizing $\gamma = \frac{a}{\sqrt{m_3^2+a}+m_3}$ and $\eta = \frac{b}{\sqrt{m_3^2+b}+m_3}$ (with $a = |\Delta m^2_{31}| < b = |\Delta m^2_{32}|$) gives $\frac{\eta}{\gamma} = \frac{b}{a}\frac{\sqrt{m_3^2+a}+m_3}{\sqrt{m_3^2+b}+m_3}$ and exact derivative $\frac{d}{dm_3}\ln(\eta/\gamma) = \frac{1}{\sqrt{m_3^2+a}} - \frac{1}{\sqrt{m_3^2+b}} > 0$ for all $m_3 \ge 0$. Thus $\eta/\gamma$ increases **strictly monotonically** from $\sqrt{b/a}$ at $m_3 = 0$ toward the **full ratio** $b/a = |\Delta m^2_{32}|/|\Delta m^2_{31}| = \frac{1}{1 - \Delta m^2_{21}/|\Delta m^2_{32}|}$ as $m_3 \to \infty$ (e.g., at reference NuFIT 7.0 IO: from $1.015183$ at $m_3 = 0$ to $1.030597$ at large $m_3$).
  - Across the $3\sigma$ Dec 2026 union, the corrected exact supremum is $\max\frac{|\Delta m^2_{32}|}{|\Delta m^2_{31}|} = \mathbf{1.0326}$ (and even the conservative independent-box bound $|\Delta m^2_{32}|_{\max}/(|\Delta m^2_{32}|_{\min}-\Delta m^2_{21,\max}) = \mathbf{1.0915}$), still far below $3c_{13}^2 - 1 \ge \mathbf{1.9278}$. Explicitly stated the intermediate step $9w_2\eta > 9w_2\gamma$ in the linear bracket inequality, and verified monotonicity, derivative, and both bounds analytically and numerically in `verify.py` Check 3.
- **Corrected Corollary wording:**
  - **Old:** Renamed *"DE-Independent Falsification Corollary"*; claimed kinematic detections above $139.5\,\mathrm{meV}$ (IO) / $133.8\,\mathrm{meV}$ (NO) or at KATRIN $0.30\,\mathrm{eV}$ *"strictly falsify standard relic-neutrino cosmology independently of dark energy"*.
  - **New:** Renamed **"Dark-Energy-Independent Consistency/Tension Corollary"** everywhere in `SOLUTION.md` and `verify.py`. Separates the deterministic kinematic map $\Sigma_{\rm IO}(m_\beta) < 3 m_\beta < \Sigma_{\rm NO}(m_\beta)$ from the statistical, model-conditional cosmological limit $\Sigma < 0.41\,\mathrm{eV}$ (95% CL, `2607.24742`, which removes smooth dark-energy parametrization dependence while retaining flat geometry $\Omega_k=0$, GR, standard primordial perturbations, and standard stable thermal-relic neutrinos). States accurately that $m_\beta > 139.46\,\mathrm{meV}$ (IO, conservative) or $> 133.84\,\mathrm{meV}$ (NO) produces **statistical tension at (at least) the 95% CL under those cosmological assumptions** (and KATRIN $0.30\,\mathrm{eV} \Rightarrow \Sigma \in [896.2, 903.9]\,\mathrm{meV}$ produces $\approx 4.28\text{--}4.32\sigma$ Gaussian-approximation tension against Qu et al.'s calibrated likelihood), rather than strict deductive falsification.

---

## 3. Correction of the Inverted-Ordering Floor Inter-Group vs. Intra-NuFIT Spread

**Reviewer request:** *Please correct the statement that the 0.42 meV inter-group spread in the inverted-ordering floor exceeds the 1σ precision: 0.42 meV is the difference between the two NuFIT 7.0 variants, while the main fits of the three groups differ by only about 0.26 meV, which is below the quoted uncertainties.*

**Changes made (`SOLUTION.md` Result §1, Derivation §1, Verification, Comparison; `verify.py` Check 1):**
- **Old:** Stated that *"the $0.42\,\mathrm{meV}$ inter-group spread now exceeds intra-group $1\sigma$ precision ($0.32\text{--}0.35\,\mathrm{meV}$)"* (repeated in `Comparison with known results`).
- **New (exact, asserted in `verify.py` Check 1):**
  - **Inter-group spread across the three groups' main fits** (all incorporating external atmospheric $\chi^2$ tables: NuFIT 7.0 `ATM-tables` $99.351 \pm 0.403$, Valencia 2026 $99.538 \pm 0.332$, Bari 2026 $99.613 \pm 0.322\,\mathrm{meV}$): **$0.261\,\mathrm{meV}$** ($0.65\text{--}0.81\sigma$), strictly **below** the quoted $1\sigma$ uncertainty of every group ($0.322\text{--}0.403\,\mathrm{meV}$). Substituting NuFIT 7.0 `ATM-IC23` yields $99.773 - 99.538 = 0.235\,\mathrm{meV}$, likewise below all $1\sigma$ uncertainties.
  - **Intra-NuFIT 7.0 variant shift (`ATM-IC23` minus `ATM-tables`):** **$+0.422\,\mathrm{meV}$** ($99.773 - 99.351\,\mathrm{meV}$), which is strictly an intra-NuFIT difference between its two atmospheric-data treatments.
  - Also verified and reported the analogous breakdown for $m_{\beta,\min}^{\rm IO}$ ($0.134\,\mathrm{meV}$ inter-group main-fit spread $< 0.160\text{--}0.200\,\mathrm{meV}$ $1\sigma$ vs $+0.209\,\mathrm{meV}$ intra-NuFIT shift), $\Sigma_{\min}^{\rm NO}$ ($0.056\,\mathrm{meV}$ inter-group vs $+0.081\,\mathrm{meV}$ intra-NuFIT), and the post-JUNO upward shift over NuFIT 6.0 ($+0.429\text{ to }+0.690\,\mathrm{meV}$ across the three main fits; $+0.851\,\mathrm{meV}$ for `ATM-IC23`).

---

## 4. Additional Source-Verification Updates

- **Prior Physics Commons submissions (`SOLUTION.md` Comparison & Sources):** Updated from *"0 earlier submissions"* to accurately document both existing issues on `OpenRSI-Foundation/physics-commons`: accepted issue `#11202` (Dec 28, 2026; pre-Dec-2026 NuFIT 6.0 / 6.1+JUNO 59.1d synthesis, Kurie expansion, certified $m_{\beta\beta}$ polygon, 3+1 sterile closure, HS fixed-splitting prior, BSM relaxations) and issue `#11513` (prior version of this submission).
- **Primary-source section numbers (`SOLUTION.md` Result §1, Derivation §1, Verification, Comparison; `verify.py` Check 1):** Directly verified from arXiv LaTeX sources that NuFIT 7.0's `0.00086 eV` decimal typo is in **Sec. 6** (`paper-v9.tex` line 1772, not Sec. 4; removed unverified visual PDF remark), and Jimenez et al.'s IH splitting sign error and $e^{9.4/2} \simeq 21$ typo are in **Secs. 2.1 and 3.3** (`neutrino_paper.tex` lines 225, 490–491, not Sec. 2).
- **Valencia IO MC propagation (`verify.py` Check 1):** Directly propagated Valencia's quoted $|\Delta m^2_{31}|$ and $\Delta m^2_{21}$ independently in the split-normal Monte Carlo (preserving $\sigma(\Sigma_{\min}^{\rm IO}) = 0.332\,\mathrm{meV}$).
