# Revision Summary for PC-000201 (Issue #11529)

This revision addresses all three reviewer requests from [Issue #11529](https://github.com/OpenRSI-Foundation/physics-commons/issues/11529#issuecomment-8165670229), together with a complete re-audit of all experimental existence/non-existence entries, published mass-table endpoints, and bibliographic metadata. Every updated quantity below is deterministically reproduced by `verify.py`.

---

## Reviewer Request 1: Add $^{45}\mathrm{Si}$, Recheck All Existence Entries, and Rerun All Results

### Root Cause & Data Audit
- In `nubase.mas26`, $^{46}\mathrm{Si}$ carries an explicit lower half-life limit (`400# us >360ns`) while **$^{45}\mathrm{Si}$** ($Z=14, N=31$), first discovered (6 events, alongside 1 event of $^{46}\mathrm{Si}$) by **M. Yoshimoto et al.** (*Prog. Theor. Exp. Phys.* **2024**, 101D01, `doi:10.1093/ptep/ptae155`), has a blank `dT` column (`4# ms`). As a result, the previous parser included $^{46}\mathrm{Si}$ and omitted $^{45}\mathrm{Si}$ from the 2026 observed-bound set `b26`.
- A complete line-by-line re-audit of all $Z=8\text{--}30$ entries in `nubase2016.txt`, `nubase_1.mas20`, `nubase.mas26`, and 2024–2026 discovery papers uncovered **two additional confirmed bound isotopes** omitted for the same blank-`dT` reason: **$^{86}\mathrm{Zn}$ ($Z=30, N=56$)** and **$^{87}\mathrm{Zn}$ ($Z=30, N=57$)**, first reported alongside $^{84}\mathrm{Cu}$ by **Y. Shimizu et al.** (*Phys. Rev. C* **109**, 044313, 2024, `doi:10.1103/PhysRevC.109.044313`).
- All remaining blank-`dT` entries in `nubase.mas26` for $Z=8\text{--}30$ were verified: $^{63}\mathrm{Sc}$, $^{65}\mathrm{Ti}$, and $^{71}\mathrm{Cr}$ were already included in `b26`; $^{32,33}\mathrm{F}$ are confirmed unbound (`non-exist`) in `u26`; $^{41}\mathrm{Mg}$ (blank $T_{1/2}$) is unobserved; and $^{61}\mathrm{Ca}$ remains a single unconfirmed candidate event in Tarasov et al. (*Phys. Rev. C* **112**, 034604, 2025; explicitly noted as a "potential single count" in Watters, Tarasov et al., `arXiv:2611.17718`) and is kept unobserved.
- The audited 2026 dataset now has `476` observed bound nuclides in $Z=8\text{--}30$ (up from `473`), `14` confirmed unbound resonances (`13` above $N_0(Z)$), `123` unmeasured frontier constraints (`110` bound + `13` unbound, up from `120`), and `0` unclassified holes below $N_{\max}^{\mathrm{obs}}(Z)$ in all three epochs (`2016`, `2020`, `2026`).

### Before vs. After Impact (Full Rerun with Uncapped Published Chains)
- **Two-Sided BMA model weights ($P=4000$):**
  - `UNEDF2`: `0.4820` $\to$ **`0.6935`** (adding $^{45}\mathrm{Si}$ alone moves `UNEDF2` from `0.5112` to `0.6935`, $\Delta\log Z_{45\mathrm{Si}} = -0.19$)
  - `KTUY05`: `0.3010` $\to$ **`0.2052`** ($\Delta\log Z_{45\mathrm{Si}} = -0.80$)
  - `HFB26`: `0.0543` $\to$ **`0.0469`** ($\Delta\log Z_{45\mathrm{Si}} = -0.49$)
  - `HFB24`: `0.0543` $\to$ **`0.0420`** ($\Delta\log Z_{45\mathrm{Si}} = -0.83$)
  - `DZ28`: `0.1068` $\to$ **`0.0111`** (adding $^{45}\mathrm{Si}$ alone cuts `DZ28` from `0.1016` to `0.0111`, $\Delta\log Z_{45\mathrm{Si}} = -2.70$)
  - `D1M`: `0.0016` $\to$ **`0.0012`**; `BCPM`, `DRHBc`, `FRDM12`, `WS4`: `<0.00005`
- **Selected $N_{\max}(Z)$ and frontier probability shifts (previous $\to$ revised):**
  - **$^{45}\mathrm{Si}$**: previously treated as unobserved (`p_bound = 0.611`) $\to$ now conditioned as observed bound in `b26` (conditioned posterior margin positivity `0.978` under soft probit width $\tau = 0.05\text{ MeV}$).
  - **Mg ($Z=12$)**: `30.35 ± 1.89` (mode/med `30/30`) $\to$ **`31.06 ± 1.91`** (mode/med **`32/32`**, 68% CI `[28, 34]`, $p_{\mathrm{bound}}(^{42}\mathrm{Mg}) = 0.693 \to 0.780$, $p_{\mathrm{bound}}(^{44}\mathrm{Mg}) = 0.322 \to 0.499$).
  - **Si ($Z=14$)**: `33.01 ± 1.03` (mode/med `32/33`, $p_{\mathrm{bound}}(^{48}\mathrm{Si})=0.493$) $\to$ **`33.36 ± 0.96`** (mode/med **`34/34`**, $p_{\mathrm{bound}}(^{48}\mathrm{Si})=0.666$).
  - **K ($Z=19$)**: `45.50 ± 3.42` (mode/med `46/46`, 90% CI `[40, 50]`) $\to$ **`44.79 ± 3.70`** (mode/med **`40/44`**, 90% CI **`[40, 52]`**).
  - **Ca ($Z=20$)**: `51.10 ± 3.57` (90% CI `[46, 58]`) $\to$ **`51.83 ± 4.05`** (mode/med `50/50`, 90% CI **`[44, 58]*`**, truncation-limited).
  - **Sc ($Z=21$)**: `53.27 ± 2.98` (mode/med `50/52`, 90% CI `[50, 58]`) $\to$ **`54.34 ± 2.93`** (mode/med **`56/56`**, 68% CI **`[51, 58]*`**, 90% CI **`[50, 58]*`**, truncation-limited).
  - **Ti ($Z=22$)**: `54.17 ± 3.09` (mode/med `52/54`) $\to$ **`55.46 ± 2.74`** (mode/med **`58/56`**).
  - **Ni ($Z=28$)**: `60.11 ± 2.04` (mode/med `60/60`, 90% CI `[58, 64]`) $\to$ **`60.25 ± 1.96`** (mode/med `60/60`, 90% CI `[58, 64]`, $P(N=64)=0.071$, $P(N\ge 64)=0.084$).
  - **Zn ($Z=30$)**: $N_{\max}^{\mathrm{obs}}$ `55` ($^{85}\mathrm{Zn}$) $\to$ **`57`** ($^{87}\mathrm{Zn}$); `69.87 ± 2.47` (90% CI `[66, 74]`) $\to$ **`70.42 ± 2.30`** (90% CI **`[68, 74]`**).
- Added a dedicated **$^{45}\mathrm{Si}$ ablation** in `verify.py` (Section 6) and `SOLUTION.md` (`## Result`, `## Verification`), and added assertions verifying `(14, 31)`, `(30, 56)`, `(30, 57)` are present with zero holes in all epochs.
- **Modified sections:** `verify.py` (embedded data payload, Sections 1–7); `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation` §2 & §4, `## Verification`, `## Sources`, `## Comparison with known results`).

---

## Reviewer Request 2: Correct Table-Truncation Statements, Report Ca/Sc as Truncation-Limited, and Remove Script Cap

### Changes Made
1. **Removed the script's artificial `raw_nmax + 10` cap:** In `verify.py`, `build_frontier_grid` previously truncated every model chain at `min(n_contig, max(raw_nmax + 10, n0 + 10))`. This artificial cap has been removed completely so every model uses its full contiguous published isotopic chain `n_contig` (verified by an explicit assertion `(z, n_end + 1) not in md` for all 10 models and $Z=8\text{--}30$).
   - **Effect:** Eliminated artificial boundary hits in **`DZ28` Ar** ($N_{\mathrm{end}}: 50 \to 56$, `DZ28` Ar edge fraction `24%` $\to$ `0.0%`; ensemble $P_{\mathrm{edge}}(\mathrm{Ar}) = 0.000$) and **`UNEDF2` K** ($N_{\mathrm{end}}: 52 \to 58$, `UNEDF2` K edge fraction `7%` $\to$ `<1%`; ensemble $P_{\mathrm{edge}}(\mathrm{K}) = 0.009$, and K's 90% CI upper bound expands from `50` to `52`).
2. **Corrected all "untruncated / without truncation bias" claims:** Replaced every claim that the 10 models are "untruncated" or "free of truncation bias" across `SOLUTION.md` and `verify.py` with accurate language ("contiguous all-parity published mass tables"), explaining that while these 10 tables include odd-$N$ nuclei contiguously up to their published endpoints (unlike BMEX `UNEDF0`/`UNEDF1`), several published EDF/HFB tables terminate only 0–2 neutrons beyond their raw drip lines. Direct inspection of BMEX `UNEDF2.csv` (11,305 rows) confirms the official published `UNEDF2` table terminates at $N_{\mathrm{end}} = 58$ for both Ca ($^{78}\mathrm{Ca}$, raw $S_{2n}=-0.66\text{ MeV}$) and Sc ($^{79}\mathrm{Sc}$, raw $S_{2n}=-0.23\text{ MeV}$), and `HFB24`/`HFB26` terminate at $N_{\mathrm{end}} = 50$ for Ca.
3. **Explicit ensemble-averaged boundary probability $P_{\mathrm{edge}}(Z)$ and truncation-limited bounds for Ca and Sc:**
   - Added ensemble-averaged $P_{\mathrm{edge}}(Z) = \sum_m w_m P(N_{\max}^{(m)}(Z) = N_{\mathrm{end}}^{(m)}(Z))$ to `verify.py` Section 2 and the main $N_{\max}(Z)$ table in `SOLUTION.md`:
     - **Ca ($Z=20$):** $P_{\mathrm{edge}} = \mathbf{0.134}$ (`13.4%`: `0.085` at `UNEDF2` $N_{\mathrm{end}}=58$ [`12.2%` of `UNEDF2` draws] + `0.020` at `HFB24` $N_{\mathrm{end}}=50$ [`47.8%`] + `0.029` at `HFB26` $N_{\mathrm{end}}=50$ [`61.8%`]). The 90% CI upper limit is explicitly marked **`[44, 58]*` (truncation-limited, $\ge 58$)**.
     - **Sc ($Z=21$):** $P_{\mathrm{edge}} = \mathbf{0.211}$ (`21.1%`: all at `UNEDF2` $N_{\mathrm{end}}=58$ [`30.5%` of `UNEDF2` draws]). Both the 68% CI (`[51, 58]*`) and 90% CI (`[50, 58]*`) upper limits are explicitly marked **truncation-limited ($\ge 58$)**.
     - All other 18 elements ($Z=11\text{--}19, 22\text{--}30$) have $P_{\mathrm{edge}}(Z) \le 0.014$ (with `0.000` for Na, P, Cl, Ar, Ti, V, Cr, Fe, Cu, Zn).
- **Modified sections:** `verify.py` (`build_frontier_grid`, Sections 1 & 2); `SOLUTION.md` (`## Result`, `## Derivation` §2 & §6, `## Verification`).

---

## Reviewer Request 3: Narrow Improvement Claims Strictly to What the Tests Show

### Changes Made
1. **$Z=8\text{--}10$ holdout is not blind:** Renamed the $Z=8,9,10$ test everywhere in `SOLUTION.md` and `verify.py` from *"Blind Light Drip-Line Holdout"* to **"Light Drip-Line Leave-Chains-Out Check ($Z=8,9,10$; non-blind development diagnostic)"**, and explicitly disclosed in `## Result`, `## Derivation` §4, and `## Verification` that because $Z=8\text{--}10$ recovery informed the rejection of continuous-mass weighting and Bayesian stacking during development, it is an in-development diagnostic rather than an independent blind validation.
2. **Candid reporting of `2020->2026` $S_{2n}$ (and $S_{1n}$) temporal test and 120-chain LOMO stress test:**
   - **Temporal CV (`2020->2026`, $n_{S1n}=13$, $n_{S2n}=5$, $n_{\mathrm{Bin}}=18$):** Explicitly stated in `## Result` and `## Verification` that Two-Sided BMA (`M3`) is **worse** than simpler baselines on the small $S_{2n}$ test (`M3` RMSE `0.265 MeV`, NLPD `+0.362` vs. raw unweighted `M0` RMSE `0.144 MeV`, one-sided `M2` RMSE `0.205 MeV`/NLPD `+0.197`, and uniform GP `M1` NLPD `+0.253`) and slightly worse than `M1` on $S_{1n}$ (`M3` RMSE `0.177`, NLPD `-0.005` vs. `M1` RMSE `0.156`, NLPD `-0.027`), noting that these 5 $S_{2n}$ measurements ($^{50}\mathrm{Ar}$, $^{68}\mathrm{Mn}$, $^{69,70}\mathrm{Fe}$, $^{75}\mathrm{Ni}$) are interior masses where drip-line-focused weights (`UNEDF2`/`KTUY05`) trade away interior mass accuracy relative to global mass models. At the same time, we report where `M3` does improve: `2020->2026` binary existence (`18/18 = 100.0%`, Brier `0.0121`, NLL `0.046` vs. `17/18` for `M1`/`M2`), `2016->2020` continuous separation energies, and 10-year `2016->2026` continuous RMSE/NLPD (`S1n` `0.217 MeV`/`+0.056`; `S2n` `0.409 MeV`/`+0.465`) and Binary NLL (`0.083`).
   - **120-chain LOMO deep-extrapolation test:** Explicitly stated in `## Result` and `## Verification` that `M3` does **not** beat `M1` (Uniform GP) or `M2` in aggregate LOMO RMSE (`2.21` neutrons vs. `2.04` for `M1` and `2.11` for `M2`) or Brier score (`0.0978` vs. `0.0957` for `M1` and `0.0900` for `M2`), achieving `94%` 90%-CI coverage (`113/120`, closer to nominal `90%` than `M1`'s conservative `100%`, with `80%` when `UNEDF2` itself is the missing surrogate).
3. **Accurate framing of Nickel ($Z=28$):** Replaced overclaiming language ("Ni shifts 4 neutrons inward to $^{88}\mathrm{Ni}$") throughout `## Result` and `## Comparison with known results` with the precise statistical statement: the posterior mode and median lie at $N=60$ ($^{88}\mathrm{Ni}$, $P=43.2\%$, mean $60.25 \pm 1.96$, 68% CI $[58, 62]$), four neutrons below the Neufcourt et al. (2020) point estimate of $^{92}\mathrm{Ni}$ ($N=64$), **but the 90% credible interval $[58, 64]$ still includes $^{92}\mathrm{Ni}$** ($P(N=64)=7.1\%$, $P(N\ge 64)=8.4\%$), so $^{92}\mathrm{Ni}$ is disfavored rather than excluded.
- **Modified sections:** `verify.py` (Sections 2 & 5); `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation` §4, `## Verification`, `## Comparison with known results`).

---

## Additional Bibliographic & Citation Fixes
- Added primary citations for **M. Yoshimoto et al.** (*PTEP* **2024**, 101D01, `doi:10.1093/ptep/ptae155`), **Y. Shimizu et al.** (*PRC* **109**, 044313, 2024, `doi:10.1103/PhysRevC.109.044313`), **Y. Shimizu et al.** (*PTEP* **2026**, 033D06, `doi:10.1093/ptep/ptag036`), **T. Sumikama et al.** (*PRC* **95**, 051601(R), 2017), and **O. B. Tarasov et al.** (*PRL* **121**, 022501, 2018).
- Fixed erroneous title and updated APS DOI on **O. B. Tarasov et al.** (*PRC* **112**, 034604, 2025, `doi:10.1103/573p-7fjp`): *"Discovery of new isotopes in the fragmentation of $^{82}\mathrm{Se}$ and insights into their production"* (previously misstated as $^{48}\mathrm{Ca}$ and $^{70}\mathrm{Zn}$ with an invalid legacy-format DOI).
- Fixed first author on `arXiv:2611.17718` (**S. Watters, O. B. Tarasov et al.**), author initials on `arXiv:2607.14039` (**B. Knight, S. Lalit, P. Giuliani et al.**), author initial on `arXiv:2505.18354` (**H. Erington et al.**), and added missing first authors on `arXiv:2609.10754` (**M. Flayol et al.**) and `arXiv:2609.11714` (**J. Rozalén Sarmiento et al.**).
