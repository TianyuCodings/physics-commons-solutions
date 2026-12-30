# Revision Round-2 Log for PC-000192 (Issue #11523)

This revision completely addresses all three Round-2 reviewer requests on GitHub issue `#11523` (`<!-- pc-intake:revision-2 -->`). All updated calculations, fits, cross-checks, tables, and assertions are reproduced by `verify.py` (SHA-256 `ee1807e07a1f24034b057affd8e3aa8f99336e87d5db2a55ccb00bebe57c1402`, exiting `0` in `95.30 s` under `OMP_NUM_THREADS=1 python3 -W error` from `/tmp`).

---

## Response to Reviewer Point 1 (ALICE 2026 FV0-Only Exclusivity Veto)
> *"1. Please correct the ALICE 2026 veto definition: arXiv:2605.13569 applies its exclusivity veto with FV0 only (A side, 2.2<eta<5.1) and uses FT0 for luminosity, so the C-side FT0 veto should be removed and the dependent numbers recomputed (survival factors, the psi(2S)/J/psi correction and the ALICE 2026 J/psi chi-square values; in a simple rerun without the C-side term, R(J/psi) moves from 0.953 to about 0.973 and the IP-Sat eta=1 chi-square from 16.8 to 12.7)."*

### Primary-Source Audit & Code Changes
- Directly verified in `arXiv:2605.13569` Sections 2 & 3 that **FV0** (A-side scintillator array, $2.2 < \eta < 5.1$) is the sole exclusivity veto against hadronic activity, while **FT0** ($3.5 < \eta < 4.9$ and $-3.3 < \eta < -2.1$) is used solely for luminosity (50% centrality reference trigger) and the C-side muon spectrometer ($-4 < \eta < -2.5$) sits behind $17.2\,\lambda_I$ of hadron absorber shielding.
- Generalized `bin_averaged_flux` in `verify.py` to support explicit one-sided vetos (`P1_vb_C = 0`), implementing the exact one-sided Poisson survival $P_{\mathrm{AnAn}}^{\mathrm{FV0}}(b) = \exp[-P_{Xn,A}^{1,\mathrm{vb}}(b)]$ (verified numerically to $1.11\times 10^{-16}$) and removing the C-side FT0 term completely.
- Added an opposite-hemisphere C$\to$A ultra-high-energy spillover check ($E_{50} \approx 48.4\,\mathrm{TeV}$): $\mathcal{R}(J/\psi) = 0.9687$ ($\Delta \mathcal{R} = -0.0038$, subleading to the $\pm 0.013$ $S_g^{\mathrm{high}}$ band).

### Exact Before vs. After Numbers (ALICE 2026, $-4 < y < -2.5$, $\sqrt{s_{\mathrm{NN}}}=5.36\,\mathrm{TeV}$)

| Quantity | Round 1 (spurious A+C FIT) | Round 2 (A-side FV0 only, $2.2<\eta<5.1$) |
|---|---|---|
| $\mathcal{R}_{\mathrm{EMD}}^{\mathrm{AnAn}}(J/\psi)$ | `0.9528` | **`0.9725 (+0.0134/-0.0127)`** |
| $\mathcal{R}_{\mathrm{EMD}}^{\mathrm{AnAn}}(\psi(2S))$ | `0.9564` | **`0.9746 (+0.0123/-0.0117)`** |
| $\mathcal{R}(\psi(2S)) / \mathcal{R}(J/\psi)$ | `1.00384 (+0.384%)` | **`1.00220 (+0.220%)`** (EMD-immune) |
| ALICE 2026 6-bin $J/\psi$ $\chi^2$: Unshadowed `IP-NonSat` | `430.4 / 6` | **`484.8 / 6`** (pre-EMD: `566.8 / 6`) |
| ALICE 2026 6-bin $J/\psi$ $\chi^2$: Blind $H_1$ ($S_0 = 0.802$) | `6.18 / 6` | **`5.98 / 6`** |
| ALICE 2026 6-bin $J/\psi$ $\chi^2$: Blind $H_1'$ ($S_0' = 0.842$) | `6.20 / 6` | **`5.79 / 6`** |
| ALICE 2026 6-bin $J/\psi$ $\chi^2$: `IP-Sat` ($\eta = 1$) | `16.82 / 6` | **`12.69 / 6`** (pre-EMD: `8.6 / 6`) |
| ALICE 2026 6-bin $J/\psi$ $\chi^2$: Blind `IP-Sat` ($\eta_{\mathrm{post}}$) | `7.59 / 6` | **`8.39 / 6`** ($\eta_{\mathrm{post}}=0.748$) |
| AR14 $\psi(2S)/J/\psi$ (2 bins) | `IP-Sat: 0.206, 0.206`; `rcBK: 0.165, 0.158` | **`IP-Sat: 0.206, 0.206`; `rcBK: 0.165, 0.159`** |

*(Matches the reviewer's independent check: $R(J/\psi): 0.953 \to 0.973$ and `IP-Sat` $\eta=1$ $\chi^2: 16.8 \to 12.7$.)*

---

## Response to Reviewer Point 2 (ATLAS 2025 HLT FCal $E_T < 5\,\mathrm{GeV}$/side Veto)
> *"2. Please correct the statement that the ATLAS 2025 selection has no forward calorimeter veto: arXiv:2509.04135 (Section 3) requires the FCal transverse energy on each side to be below 5 GeV at the high-level trigger, so please include this in the ATLAS survival factor (or show that it is negligible) and update the six-point fits that use this point."*

### Primary-Source Audit & Quantitative FCal $E_T$ Model
- Removed the incorrect statement that ATLAS 2025 has "no forward calorimeter veto". Directly verified from `arXiv:2509.04135` Sections 2, 3, 4, 7, and 8.4:
  - **L1 trigger (Sec. 3)**: L1 TRT FastOR + total calorimeter $E_T < 20\,\mathrm{GeV}$ (EM scale).
  - **HLT trigger (Sec. 3)**: total transverse energy **$E_T^{\mathrm{FCal}} < 5\,\mathrm{GeV}$ on each side** in FCal (**$3.1 < |\eta| < 4.9$**, Sec. 8.4).
  - **Offline selection (Sec. 4)**: exactly 2 opposite-charge ID tracks in $|\eta| < 2.5$, $p_T > 100\,\mathrm{MeV}$ (no additional *offline* calorimeter cut beyond the HLT requirement).
- Implemented the combined ID ($|\eta| < 2.5$) + HLT FCal ($3.1 < |\eta| < 4.9$, $E_T < 5\,\mathrm{GeV}$/side) veto directly in `verify.py`, anchored to the vector-extracted Pythia 8.316 + Angantyr $\gamma\mathrm{Pb}$ $dN_{\mathrm{ch}}/d\eta$ curves of `arXiv:2604.19879` Fig. 1(a) ($\langle N_{\mathrm{ch}}^{\mathrm{FCal}}\rangle = 1.076, 2.832, 4.040$ at $E_\gamma^{\mathrm{rest}} = 80, 200, 500\,\mathrm{GeV}$) with Gamma $E_T$ fluctuations ($\langle E_T\rangle/\langle N_{\mathrm{ch}}\rangle = 0.75\,\mathrm{GeV}$, $k = 1.5$, varied from comonotonic EM-scale $0.60\,\mathrm{GeV}$ to extreme independent $1.20\,\mathrm{GeV}, k=1.0$).
- **Cross-checks against ATLAS data & physical bounds**:
  - Incremental HLT FCal loss beyond the offline ID track veto is **$-0.14\%$** (range $-0.00\%$ to $-0.33\%$), giving conditional survival $\mathcal{R}_{\mathrm{FCal}|\mathrm{ID}} = 0.9985 > 0.99$ — **directly matching ATLAS `2509.04135` Sec. 7** (measured HLT efficiency $> 99\%$ on offline 2-track signal events).
  - Surviving EMD events with $0.2 < E_T^{\mathrm{FCal}} < 5\,\mathrm{GeV}$ account for **$1.39\%$** of SR events — fully consistent with **ATLAS Sec. 8.4** ($\approx 4\%$ total FCal topoclusters with $E_T > 0.2\,\mathrm{GeV}$, which also includes incoherent and extra-pair backgrounds).
  - L1 total calorimeter $E_T < 20\,\mathrm{GeV}$ ($|\eta|<4.9$) contributes **$-0.0024\%$**; multi-photon double-hadron-EMD on the same nucleus is **$< 0.04\%$**; high-$E$ exponent variation $[0.08, 0.25]$ shifts $\mathcal{R}$ by $<0.03\%$ (asserted in `verify.py`); and even the unphysical $E_T \to 0$ single-particle $|\eta| < 4.9$ hard lower bound gives $\mathcal{R}_{|\eta|<4.9} = 0.9435 \pm 0.0258$ (leaving all 6-point fit conclusions unchanged: $H_1 = 4.56/5$, $H_{2a} = 5.65/6$, $H_{2b} = 0.88/5$).

### Exact Before vs. After Numbers (ATLAS 2025 & Dependent Six-Point Post-EMD Fits)

| Quantity | Round 1 (ID-only ATLAS) | Round 2 (ID + HLT FCal $E_T<5\,\mathrm{GeV}$/side) |
|---|---|---|
| ATLAS 2025 $\mathcal{R}_{\mathrm{EMD}}^{\mathrm{AnAn}}$ ($\lvert y\rvert<0.5$) | `0.9584 ± 0.0194` | **`0.9570 ± 0.0200 (S_g) ± 0.0017 (FCal) = 0.9570 ± 0.0201`** |
| ATLAS 2025 post-EMD $S_{\mathrm{Pb}}^2$ / $\sigma$ ($\mu$b) | `0.595 ± 0.043` / `35.39 ± 2.58` | **`0.596 ± 0.044` / `35.44 ± 2.60`** |
| Framework A Post-EMD $H_0$ (`IP-NonSat`, 0p) | `148.85 / 6` ($12.0\sigma$) | **`147.79 / 6`** ($\Delta\chi^2 = +142.48$, $11.9\sigma$) |
| Framework A Post-EMD $H_0'$ (`IP-Sat` IA, 0p) | `84.28 / 6` ($8.9\sigma$) | **`83.58 / 6`** ($\Delta\chi^2 = +78.28$, $8.8\sigma$) |
| Framework A Post-EMD $H_1$ (const $S_0$, 1p) | `4.95 / 5` ($S_0=0.802$, $p=0.422$, BIC `6.74`) | **`4.91 / 5`** ($S_0=0.802$, $p=0.427$, BIC `6.70`) |
| Framework A Post-EMD $H_1'$ (IA const $S_0'$, 1p) | `4.50 / 5` ($S_0'=0.841$, $p=0.479$) | **`4.46 / 5`** ($S_0'=0.842$, $p=0.485$) |
| Framework A Post-EMD $H_{2a}$ (GM $\eta=1$, 0p) | `5.27 / 6` ($p=0.509$, BIC `5.27`) | **`5.31 / 6`** ($p=0.505$, BIC `5.31`) |
| Framework A Post-EMD $H_{2b}$ (free $\eta$, 1p) | $\eta=0.750\pm0.113$, `1.00 / 5` ($\Delta\chi^2=+3.95$) | **$\eta=0.748\pm0.114$, `0.98 / 5`** ($\Delta\chi^2=+3.93$, $2.0\sigma$) |
| Framework A Post-EMD $H_{2c}$ (unitary $c$, 1p) | $c=1.068\pm0.031$, `0.51 / 5` | **$c=1.069\pm0.031$, `0.50 / 5`** |
| Framework B (`rcBK`) Post-EMD $H_0$ / $H_1$ / $H_{2a}$ | `227.27` / `17.16` / `12.68` ($\Delta=+4.48$) | **`225.29` / `17.03` / `12.72`** ($\Delta=+4.31$) |
| Post-EMD $^{208}\mathrm{Pb}$ $Q_{s,F}^2(10^{-4})$ ($N_A^{(\eta)}$) | $b=0$: `1.9096` (`+14.2%`); avg: `1.0467` (`+17.3%`) | **$b=0$: `1.9113` (`+14.3%`); avg: `1.0478` (`+17.4%`)** |
| Post-EMD $^{208}\mathrm{Pb}$ $Q_{s,F}^2(10^{-4})$ ($N_A^{(c)}$) | $b=0$: `1.8997` (`+8.5%`); avg: `1.0216` (`+8.7%`) | **$b=0$: `1.9008` (`+8.6%`); avg: `1.0222` (`+8.8%`)** |

---

## Response to Reviewer Point 3 (GitHub Issue Title, `Which open part`, `Result`, and `Comparison` Sync)
> *"3. Please update the issue title and text to match the revised write-up: the 'Which open part' section still reports the retracted [downward] shift, and the comparison table still describes a nonlinear-versus-linear test across DIS, J/psi, psi(2S), Upsilon and STAR data, whereas the nuclear fit uses only six Pb-Pb J/psi points."*

### Root Cause & Fixes Made
- Auditing the live GitHub issue (`github_issue.json` for `#11523`) confirmed that in Round 1, the GitHub issue title, `### Which open part does this address?`, and `### Comparison with Best Published Results` had not been updated, and that the sync parser truncates at `### ` subheadings and enforces section length caps (`3,500` / `1,500` / `3,000` / `2,500` chars).
- **Updated `SOLUTION.md`** with an explicit accurate title line, removed every trace of the retracted Round-1 downward $Q_{s,\mathrm{Pb}}^2$ shift across all files (`SOLUTION.md`, `verify.py`, `CHANGES.md`), updated the comparison table to state explicitly that the nuclear parameter fit uses **6 Pb–Pb coherent $J/\psi$ points** (with out-of-sample checks on ALICE 2026, CMS 2026 $\Upsilon(1S)$, and STAR 2022), removed all `### ` subheadings from every GitHub-synced section, and sized every synced section strictly below the truncation caps:
  - `## Result`: **3,120 chars**, zero `### ` subheadings (strictly `< 3,350` chars).
  - `## Claim`: **`partial result`** (canonical label).
  - `## Which open part`: **1,432 chars**, zero `### ` subheadings (strictly `< 1,450` chars).
  - `## Sources`: **2,102 chars**, zero `### ` subheadings (strictly `< 2,900` chars, preserving all 31 verified arXiv IDs / DOIs / URLs with zero mismatched titles).
  - `## Comparison with known results`: **2,336 chars**, zero `### ` subheadings (strictly `< 2,400` chars).

---

## GitHub Issue & Repo Sync Guide (Required Before Commenting `/recheck` on Issue `#11523`)

When pushing this Round-2 revision to the materials repository and updating `OpenRSI-Foundation/physics-commons#11523`, apply **all five** synchronization steps below so the GitHub issue, materials repo, and `README.md` match `SOLUTION.md` verbatim:

1. **Update Issue `#11523` Title**:
   - Replace the old title (`[PC-192] Solution: Multi-observable fit of HERA, LHC UPC and RHIC data for the gluon saturation scale, with EMD hadron-veto corrections to UPC data`) with:
     ```text
     [PC-192] Solution: EMD hadron-veto audit of LHC UPC quarkonia, six-point Pb–Pb J/psi dipole tests, and proton-fit Glauber Q_s^2(x, A) benchmarks
     ```
2. **Sync `### Which open part does this address?` in Issue `#11523`**:
   - Replace the entire section body (which still carried the retracted Round-1 downward shift and was truncated at 1,500 chars) verbatim with `## Which open part` from `submission/SOLUTION.md` (**1,432 chars**, zero truncation).
3. **Sync `### Earlier submissions this builds on` + `### Comparison with Best Published Results` in Issue `#11523`**:
   - Replace the old comparison table (which claimed a nonlinear-vs-linear test across DIS + $J/\psi$ + $\psi(2S)$ + $\Upsilon(1S)$ + STAR) verbatim with `## Comparison with known results` from `submission/SOLUTION.md` (**2,336 chars**, zero `### ` subheadings, zero truncation), explicitly stating that the nuclear fit uses 6 Pb–Pb coherent $J/\psi$ points with out-of-sample checks on ALICE 2026, CMS 2026 $\Upsilon(1S)$, and STAR 2022.
4. **Sync `### Result` and `### Sources used` in Issue `#11523`**:
   - Replace `### Result` verbatim with `## Result` (**3,120 chars**, zero `### ` subheadings) and `### Sources used` verbatim with `## Sources` (**2,102 chars**, zero `### ` subheadings, zero truncation) from `submission/SOLUTION.md`.
5. **Sync Materials Repo & `README.md`, then pin the commit**:
   - Copy the Round-2 `SOLUTION.md`, `verify.py`, `CHANGES.md`, and fresh `verify_output.txt` into `PC-000192/submission/` (and update `PC-000192/README.md` to reflect the updated title, FV0-only ALICE 2026 veto, ATLAS HLT FCal $E_T < 5\,\mathrm{GeV}$/side veto, 6-point Pb–Pb $J/\psi$ fit scope, and upward $+14.3\%/+17.4\%$ post-EMD Pb $Q_{s,F}^2$ shift).
   - Commit and push, update `### Materials` in issue `#11523` to the new pinned commit SHA, post the Round-2 revision comment quoting `CHANGES.md`, and include `/recheck`.
