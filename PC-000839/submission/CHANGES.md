# Changes Addressing Review on Issue #11619 (PC-000839 / PC-839)

This revision addresses all three reviewer requests on GitHub issue #11619, updates `verify.py` to assert and reproduce every new diagnostic offline and standalone, and corrects several minor citation/equation-number inaccuracies found during re-verification against the primary papers.

---

## 1. Catalog Disagreement Explanation (Kraken vs. CARMA LKH)

**Reviewer request:** *Correct the explanation of why Callingham et al. (2022) and Belokurov & Kravtsov (2024) disagree, noting that 43 clusters flip from accreted to in-situ (35 in Callingham's Kraken group and only 6 in CARMA LKH) and that removing all CARMA LKH clusters shifts the in-situ shares only from `35.2%` and `63.6%` to `~34.7%` and `~61.4%`.*

**What was wrong previously:**
- The previous `SOLUTION.md` attributed the `35.2%`–`63.6%` surviving in-situ discrepancy primarily to *"11/12 CARMA LKH clusters being labeled in-situ in Belokurov & Kravtsov (2024) and Chen & Gnedin (2024)."* While 11/12 CARMA26 LKH clusters are indeed labeled in-situ in BK24 and CG24, 5 of those 12 (`NGC 6093`, `NGC 6144`, `NGC 6256`, `NGC 6453`, `NGC 6535`) were *already* classified `Bulge` (in-situ) by Callingham et al. (2022), and 1 (`NGC 5286`) is accreted in both Callingham (2022) and BK24. Thus CARMA26 LKH cannot explain the Callingham–BK24 gap.

**Changes made (`SOLUTION.md` Result, Which open part, Derivation §1, Verification, Comparison; `verify.py` Part 1):**
- Added the complete per-group confusion matrix between Callingham et al. (2022) ($N=159$) and Belokurov & Kravtsov (2024) ($N=165$) across the $N=157$ common clusters plus coverage differences ($8$ BK24-only clusters—6 in-situ, 2 accreted—and $2$ Callingham-only accreted clusters):
  - **Callingham (Accreted-regular) $\to$ BK24 (In-situ-regular):** exactly **43** flips ($0$ reverse; $M_{\rm now} = 8.546 \times 10^6\,M_\odot$, $M_{\rm ini} = 3.768 \times 10^7\,M_\odot$):
    - **35 / 43 (`81.4%`):** ALL 35 regular clusters in Callingham's **Kraken** group ($M_{\rm now} = 6.63 \times 10^6\,M_\odot$, $M_{\rm ini} = 3.24 \times 10^7\,M_\odot$; the 36th Kraken cluster, `NGC 6273`, is already separated as a firm NSC and also has `BK24=1`).
    - **7 / 43 (`16.3%`):** Callingham's **GEn** group (`BH 140`, `NGC 5897`, `NGC 6205`, `NGC 6235`, `NGC 6656`, `NGC 7078`, `NGC 7099`).
    - **1 / 43 (`2.3%`):** Callingham's **Ungr** group (`Pal 1`).
  - **CARMA26 LKH share of the 43 flips:** only **6 / 43 (`14.0%`)** (`NGC 4833`, `NGC 5986`, `NGC 6121`, `NGC 6254`, `NGC 6541`, `NGC 6681`), all a subset of the 35 Callingham Kraken flips.
  - Added cross-checks on the other catalog pairs: Callingham22 vs CG24 (`37` Acc$\to$In-situ flips: `33` Kraken, `3` GEn, `1` Ungr; `6` CARMA LKH; `0` reverse), BK24 vs CG24 (`147/150 = 98.0%` agreement), and Massari25+CARMA26 vs BK24 (`30` Acc$\to$In-situ flips: `21` LKH/low-E [`11` CARMA LKH + `10` M25 `low-E`], `6` GSE/Seq, `3` Outer; `1` reverse `NGC 288`).
- Added explicit ablation / removal tests in both `SOLUTION.md` and `verify.py` (with `assert` checks):

| Test | Callingham (2022) In-situ $N\%$ | Belokurov & Kravtsov (2024) In-situ $N\%$ | Gap (Full / Common-157) |
|---|---:|---:|---:|
| Full catalogs | `56/159 = 35.22%` | `105/165 = 63.64%` | `28.42 pp` / `27.39 pp` |
| Removing all 12 CARMA26 LKH | **`51/147 = 34.69%`** (`34.7%`) | **`94/153 = 61.44%`** (`61.4%`) | `26.74 pp` / `25.52 pp` |
| Removing all 36 Callingham Kraken | **`56/123 = 45.53%`** (`45.5%`) | **`70/129 = 54.26%`** (`54.3%`) | **`8.74 pp` / `6.61 pp`** |

- Rewrote the physical explanation citing Callingham et al. (2022, Sec. 5.3.2 & 7) directly: Callingham's Kraken expansion absorbed ~10 Massari et al. (2019) disk clusters and several bulge clusters at low binding energy, whereas BK24's $[\mathrm{Al/Fe}]$-calibrated $E\text{--}L_z$ boundary and CG24's ensemble classifier assign the entire low-energy inner-Galaxy/Kraken population as in-situ.

---

## 2. Reframing the 166/168 MOCCA Survival Rule as an Empirical Fit & Fixing the `0.090` Coefficient

**Reviewer request:** *Present the `166/168` survival rule as an empirical fit to the MOCCA grid rather than a zero-fitted-parameter derivation, list the hand-set mass floors (`5e5` and `1e6` $M_\odot$) and mode-specific filling thresholds (noting swapping thresholds between `fbON` and `fbOFF` yields only `75/84` and `77/84`), and either justify or correct the separate coefficient `0.090` used for the SP maximum radius in the channel table.*

**What was wrong previously:**
- `SOLUTION.md` claimed `"zero fitted free parameters beyond the published model envelopes"` and called the `166/168` (`98.8%`) MOCCA rule an `"analytical reduction"`, hiding the 6 hand-set/fitted parameters and mode-specific thresholds.
- Line 675 of `previous/verify.py` used an undocumented separate constant `0.090` for $r_{h,\max}$ SP in the 4-channel table instead of the fitted whole-cluster threshold `R_wh = 0.110` from line 610.

**Changes made (`SOLUTION.md` Result, Which open part, Derivation §3, Verification, Comparison; `verify.py` Part 3):**
- **Completely withdrew** all "zero fitted free parameters" and "analytical derivation" claims for the `166/168` rule. Clearly separated:
  - *Exact analytical ingredients (0 fitted parameters):* King ($W_0=5$) two-component solution ($r_{h,1}/r_h = 1.3722$ for $q \le 0.10$) and Gieles & Gnedin (2023) Eqs. (4)/(6)/(21) integrated over the smooth mean tidal envelope ($I_{\rm tid} = 5.536\,\mathrm{Gyr}$, $M_{0,\min} = 7.78 \times 10^5\,M_\odot$ MP BH-retained vs $1.50 \times 10^5\,M_\odot$ MR/BH-weak; explicitly noting `2607.00206`'s $1/f$ stochastic fluctuation term $\overline{\lambda}(t)$ is omitted).
  - *6-parameter empirical piecewise classification fit (`166/168 = 98.8%` in-sample):* explicitly listed all 6 parameters and their discrete-grid `83/84`-preserving feasible intervals:
    1. Shared hand-set whole-cluster mass floor: $M_{\rm wh} = 5.0 \times 10^5\,M_\odot$.
    2. Shared hand-set 2P-core mass floor: $M_{\rm mp} = 1.0 \times 10^6\,M_\odot$.
    3. `fbON` fitted whole-cluster filling threshold: $R_{\rm wh}^{\rm ON} = 0.110$ (discrete-grid feasible interval $[0.1023, 0.1352]$).
    4. `fbON` fitted 2P-core filling threshold: $R_{\rm mp}^{\rm ON} = 0.050$ (feasible interval $[0.0443, 0.0589]$).
    5. `fbOFF` fitted whole-cluster filling threshold: $R_{\rm wh}^{\rm OFF} = 0.175$ (feasible interval $[0.1704, 0.2705]$).
    6. `fbOFF` fitted 2P-core filling threshold: $R_{\rm mp}^{\rm OFF} = 0.080$ (feasible interval $[0.0737, 0.0884]$).
- Added explicit **cross-mode threshold swap check** and baselines in `verify.py` (with `assert` checks) and `SOLUTION.md`:
  - `fbON` evaluated with `fbOFF` thresholds `(0.175, 0.080)`: **`75 / 84` (`89.3%`, 9 FPs, 0 FNs)**.
  - `fbOFF` evaluated with `fbON` thresholds `(0.110, 0.050)`: **`77 / 84` (`91.7%`, 0 FPs, 7 FNs)**.
  - Best mode-independent pooled threshold pair: `160 / 168` (`95.2%`); whole-cluster branch alone: max `75 / 84` (`89.3%`) per mode; majority-class ("all dissolve") baseline: `126 / 168` (`75.0%`).
- **Corrected the `0.090` SP coefficient** in the 4-channel extrapolated tidal-scaling table to use the **consistent fitted whole-cluster threshold $R_{\rm wh}^{\rm ON} = 0.110$**, while also reporting the exact discrete `fbON` SP grid bracket $R_{\rm SP}^{\rm ON} \in [0.0812, 0.1353]$ (between the surviving $3\,\mathrm{pc}$ and dissolving $5\,\mathrm{pc}$ models at $M_0 = 1.17 \times 10^6\,M_\odot$) and `fbOFF` $R_{\rm wh}^{\rm OFF} = 0.175$:

| Channel Tidal History ($M_0 = 1.17 \times 10^6\,M_\odot$) | Old $r_{h,\max}$ SP (ad-hoc `0.090`) | New $r_{h,\max}$ SP (consistent `R_wh_ON = 0.110`) | Discrete `fbON` SP Grid Bracket `[0.0812, 0.1353]` | `fbOFF` (`R_wh_OFF = 0.175`) |
|---|---:|---:|---:|---:|
| In-situ MW (`A=1.83e5, R_G=2.0`) | `2.59 pc` | **`3.16 pc`** | `2.33–3.89 pc` | `5.03 pc` |
| In-situ MW (`A=1.00e5, R_G=2.0`) | `3.03 pc` | **`3.70 pc`** | `2.73–4.55 pc` | `5.89 pc` |
| Accreted LKH (`t_m=1.5, R_G=1.43`) | `2.80 pc` | **`3.42 pc`** | `2.52–4.21 pc` | `5.44 pc` |
| Accreted GSE (`2607.00206` fiducial, `R_G=6.0`) | `3.33 pc` | **`4.07 pc`** | `3.00–5.00 pc` | `6.47 pc` |
| Accreted GSE (empirical `R_G=2.73`) | `3.17 pc` | **`3.87 pc`** | `2.86–4.76 pc` | `6.16 pc` |
| Outer Dwarf (`A=4.7e4, R_G=22.0`) | `4.33 pc` | **`5.29 pc`** | `3.90–6.51 pc` | `8.42 pc` |
| Outer Dwarf (`A=1.0e4, t_m=0.5, R_G=22.0`) | `7.19 pc` | **`8.79 pc`** | `6.49–10.81 pc` | `13.98 pc` |

---

## 3. Withdrawal of Claimed $f_{\rm 2P}$ Tension with Della Croce et al. (`arXiv:2607.00206`, Sec. 2)

**Reviewer request:** *Either compute the final second-population fraction ($f_{\rm 2P,final}$) of the surviving simulated clusters, or withdraw the claimed tension with observed Milone et al. (2017) fractions and the conclusions resting on it, since `verify.py` computes only final total masses and Della Croce et al. (`arXiv:2607.00206`, Section 2) state that the resulting ratios are broadly consistent with Galactic clusters.*

**Direct audit of `arXiv:2607.00206` (LaTeX source `aa60579-26.tex`, Sec. 2 & Fig. 1) and Vesperini et al. (2021, `arXiv:2102.01717`):**
- Della Croce et al. (`arXiv:2607.00206`) do **not** publish individual final $f_{\rm 2P}$ values, tables, or initial-condition-to-hexagon labels for the 42 surviving endpoints in Fig. 1 (Sec. 3 explicitly defers internal dynamical properties and stellar content to subsequent papers in the series).
- In **Section 2**, Della Croce et al. explicitly state that early preferential 1P loss *"increases the 2P-to-1P ratio in clusters (Vesperini et al. 2021) to values broadly consistent with the range of present-day fractions observed in Galactic GCs (e.g., Milone et al. 2017)."*
- Moreover, inspecting the digitized total final masses in `della_croce_2026_final_hexagons.csv` **proves quantitatively that total mass loss cannot force $f_{\rm 2P,final} \gtrsim 0.80\text{--}0.95$**:
  - For an $M_0 = 1.17 \times 10^6\,M_\odot$ model ($f_{\rm 2P,0}=0.25, f_{\rm SE}=0.55$), the initial post-stellar-evolution 2P mass is $M_{\rm 2P,SE} = 1.609 \times 10^5\,M_\odot$.
  - By the pigeonhole principle (only 3 of the 16 `fbON` MP survivors start at $M_0 = 5.86 \times 10^5\,M_\odot$), at least 6 of the 9 hexagons $<0.90 \times 10^5\,M_\odot$ must start at $M_0 = 1.17 \times 10^6\,M_\odot$, finishing at total mass $M_{\rm final} \le 0.892 \times 10^5\,M_\odot$ (down to $0.475 \times 10^5\,M_\odot$)—i.e., $M_{\rm final}/M_{\rm 2P,SE} \le 0.55$ (down to $0.30$).
  - Thus **at least $45\%\text{--}70\%$ of the post-SE 2P mass also escaped over 12 Gyr**, fully consistent with Vesperini et al. (2021, Table 2 & Figs. 1–5), where spatial mixing after the first ~1–2 Gyr causes both 1P and 2P stars to escape together so models losing $>95\%$ of total stars still end at $M_{\rm 2P}/M_{\rm tot} = 0.53\text{--}0.80$.

**Changes made (`SOLUTION.md` Result, Which open part, Derivation §2 & §3, Verification, Comparison; `verify.py` Parts 2 & 3):**
- **Completely withdrew** the uncomputed claim that `2607.00206`'s extended `fbON` MP survivors reach $f_{\rm 2P,final} \gtrsim 0.80\text{--}0.95$.
- **Completely withdrew** the claimed tension between `2607.00206` and observed Milone et al. (2017) $f_{\rm 2P}$ values (removed the `[0.4, 1.0]e5` $M_\odot$ window / `"0/44 Type I GCs exceed 0.85"` tension argument from `SOLUTION.md` and `verify.py`) and every conclusion resting on that claimed tension.
- Replaced the unlabelled hexagon claim with a strict **total-mass-only pigeonhole audit** of the 42 Fig. 1 hexagons: exact population-averaged $\sum M_0/\sum M_{\rm final} = 6.78\times$ (`MP fbON`), $6.84\times$ (`MP fbOFF`), $2.26\times$ (`SP fbON`), $2.64\times$ (`SP fbOFF`), exact pigeonhole lower bounds for $\ge 6$ (`M_fin <= 0.892e5`, `M0/M_fin >= 13.1x`) and $\ge 7$ (`M_fin <= 1.177e5`, `M0/M_fin >= 9.9x`) survivors from $M_0 = 1.17 \times 10^6\,M_\odot$, the explicit 2P-mass-loss consistency proof ($M_{\rm final}/M_{\rm 2P,SE} \le 0.55$), and a clearly separated total-mass-only discussion of CARMA GSE / Fornax host stellar-mass budgets.
- **Reframed Part 2** (Milone et al. 2017 + Baumgardt DR3 multivariate audit) strictly as an empirical test of **late-time secular (Phase-2)** tidal evolution (quantifying Baumgardt & Hilker 2018's escape-velocity dominance $R^2=0.566$ and $b_2/b_1 = 0.583 < 1$), explicitly citing Vesperini et al. (2021, Sec. 3.1 & Fig. 5) to state that late-time secular tracers decouple from early Phase-1 preferential 1P loss and therefore do **not** contradict Della Croce et al. (2026) Sec. 2.

---

## 4. Additional Accuracy & Packaging Improvements

- **Standalone data loading:** Verified `verify.py` loads all four CSV files via `Path(__file__).resolve().parent / "data"` with bundled copies inside `data/` (byte-identical to the source tables), zero hardcoded absolute paths, zero network calls, and runs cleanly from `/tmp` in `~1.8 s` with exit code `0`.
- **Bibliographic & equation-number corrections:**
  - Corrected Gieles & Gnedin (2023) equation citation from "Eq. 1" (which is the no-BH Baumgardt & Makino 2003 rate) to **Eqs. (4), (6), and (21)** (implemented as Eq. 1 of Rostami-Shirazi et al. 2025), and added Gieles & Gnedin (2023, `arXiv:2303.03791`) explicitly to `## Sources`.
  - Corrected Chen & Gnedin (2024, `arXiv:2401.17420`) journal citation from `MNRAS 527, 3692` to *The Open Journal of Astrophysics* 7, 23 (DOI `10.33232/001c.116169`).
  - Corrected Kruijssen (2015) $\log(M_c/M_\odot) \simeq 6.5 + 0.7[\mathrm{Fe/H}]$ citation from Eq. (5) to **Eq. (4)**.
  - Added Baumgardt & Hilker (2018, `arXiv:1804.08359`), Massari et al. (2019, `arXiv:1906.08271`), Vesperini et al. (2021, `arXiv:2102.01717`), and Hypki et al. (2022, `arXiv:2205.05397`) to `## Sources` (all opened and verified), and removed two uncited entries (`Souza et al. 2026`, `Webb et al. 2024`) from `## Sources`.
