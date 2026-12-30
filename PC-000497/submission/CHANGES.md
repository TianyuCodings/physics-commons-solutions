# Summary of Revisions to Issue #11573 (PC-000497 / PC-497) — Round 2

This Round 2 revision addresses **both** reviewer requests raised on Physics Commons Issue #11573 (`2026-12-29`), synchronizes every issue-facing section and the pinned `PC-000497/README.md` specification with the revised `SOLUTION.md`, eliminates all mid-sentence truncation so Theorems 1–5 all appear in full, corrects the anvil-type premise of Theorem 3 (`type IIac` vs. `type IIas`) with a quantitative transfer-sensitivity check, and explicitly credits Hilberer et al. (2026) for their transparency conclusion near $500\text{ GPa}$. All calculations are reproduced offline by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, exit code `0`, zero warnings under `python3 -B -W error`, runtime `~59 s`).

---

## Round 2 Reviewer Request 1 — Synchronize All Issue Text & `PC-000497/README.md` and Eliminate `Result` Truncation

### Reviewer Objection
Live GitHub Issue #11573 (`Which open part`, `Earlier submissions this builds on`, and `Sources used`) and the pinned `PC-000497/README.md` still contained withdrawn or narrowed Round-0 claims (curvature exceeding nine standard deviations across all datasets, mutual inconsistency between Hilberer et al.'s closure and IR outlook, and universal raw-spectrum wins across all 28 spectra), and the issue's `Result` field broke off mid-sentence inside Theorem 1 at GitHub's 3,500-character limit so revised Theorems 2–5 did not appear on the issue page.

### Changes Made (Old vs. New)
1. **Audited live Issue #11573 and pinned `PC-000497/README.md` (`commit 3128a13ae`)**:
   - Identified exact GitHub uploader truncation limits from the live issue body: `Which open part` (1,500 chars), `Comparison with known results` / `Earlier submissions` (2,500 chars), `Sources` (3,000 chars), and `Result` (3,500 chars).
   - Confirmed `SOLUTION.md` and `verify.py` contain **zero** occurrences of all withdrawn or superseded claims (curved-fit sigma overclaims, mutual-inconsistency wording for Hilberer et al.'s closure and IR forecast, universal 28-of-28 spectrum claims, incorrect `IIac/IIas` anvil labels, and unqualified model-free / zero-extrapolation passivity claims).
2. **Enforced strict character and UTF-8 byte caps on every issue-synced section of `SOLUTION.md`**:
   - **`## Result`**: shortened from `~14,000` chars (Round 1; truncated mid-sentence inside Theorem 1 at 3,500 chars on GitHub) to **`3321` chars (`3321` bytes, strictly $\le 3{,}350$)** so **all five revised Theorems 1–5** appear completely without truncation.
   - **`## Which open part`**: shortened from `~1,550` chars (truncated at 1,500 chars on GitHub, still holding Round-0 claims) to **`1360` chars (`1361` bytes, strictly $\le 1{,}400$)**.
   - **`## Comparison with known results`**: shortened from `~3,100` chars (truncated at 2,500 chars on GitHub, still holding Round-0 claims) to **`2338` chars (`2338` bytes, strictly $\le 2{,}400$)**.
   - **`## Sources`**: compacted from `~5,500` chars (truncated at 3,000 chars on GitHub, cutting off Dias & Silvera) to **`2857` chars (`2862` bytes, strictly $\le 2{,}900$)**, placing Hilberer et al. (2026) and Dias & Silvera (`arXiv:1610.01634`, `arXiv:1703.03064`) at items 1–2 and matching exact verified arXiv preprint titles (`1610.01634`, `2202.06933`, `1906.05634`) to eliminate automatic title-mismatch notices.
   - **`## Claim`**: exact allowed label `partial result`.
3. **Provided verbatim synchronization payload below** (`## Issue Text and README.md Synchronization`) so GitHub Issue #11573 and parent `PC-000497/README.md` are regenerated verbatim from `submission/SOLUTION.md` upon upload.

---

## Round 2 Reviewer Request 2 — Correct Theorem 3's Anvil-Type Premise (`IIac` vs. `IIas`) and Credit Hilberer et al. (2026)

### Reviewer Objection
Dias & Silvera (`arXiv:1610.01634` and `arXiv:1703.03064`) report **type IIac** diamond anvils (not `IIac/IIas`), while Hilberer et al. (2026) measured **only type IIas** anvils. Consequently, the optical passivity bound applied to Dias & Silvera is not an unconditional zero-extrapolation bound; it assumes that stressed absorbance measured in type-IIas anvils carries over to type-IIac anvils. Furthermore, Hilberer et al. (2026) already concluded that the optical evidence near $500\text{ GPa}$ appears incompatible with diamond transparency, so Theorem 3 should credit that conclusion and present the passivity ceiling as a quantification of it.

### Changes Made (Primary-Source Audit, Code, and Claims)
1. **Corrected diamond anvil specifications directly from primary sources**:
   - **Old**: Referred to Dias & Silvera's anvils as `synthetic Almax type-IIac/IIas diamonds` and described the passivity ceiling as unconditional / zero-extrapolation.
   - **New**: Verified verbatim in `arXiv:1610.01634` (p. 3: *"type IIac conic synthetic diamonds (supplied by Almax Easy-Lab)"*) and `arXiv:1703.03064` (Sec. III, p. 9: *"CVD (chemical vapor deposition) grown type IIac diamonds (supplied by Almax-Easylab)"*) that Dias & Silvera used **CVD-grown type-IIac** synthetic anvils and never mention type IIas. Verified verbatim in Hilberer et al. (2026, Results & Methods) that Hilberer et al. measured **only electronic-grade Boehler–Almax type-IIas** synthetic diamond anvils. Removed every inaccurate anvil-type label and every unqualified model-free / zero-extrapolation phrase across `SOLUTION.md` and `verify.py`.
2. **Explicitly stated the `IIas -> IIac` transfer assumption and added quantitative transfer-sensitivity bounds (`verify.py` Suite 3 & `SOLUTION.md` Sec. 3a)**:
   - Explicitly stated in `Result`, `Which open part`, `Derivation`, `Comparison with known results`, and `verify.py` that applying Hilberer et al.'s type-IIas optical densities to Dias & Silvera's experiment **assumes that stressed absorbance measured in electronic-grade type-IIas anvils carries over to CVD-grown type-IIac anvils** (up to culet-radius scaling and conservative cryogenic shift).
   - Added a new sensitivity check in `verify.py` parameterizing $\kappa \equiv \mathrm{OD}_{\rm IIac} / \mathrm{OD}_{\rm IIas}$: reopening Dias & Silvera's raw reflectance at $499\text{ GPa}$ with $R_{\rm stray} = 0$ and $R_{\rm intrinsic} \le 1$ requires $\kappa \le \kappa_{\max} = (-\log_{10} R_{\rm DS}) / \mathrm{OD}_{\rm IIas}$:
     - $642.6\text{ nm}$ (red, $24\,\mu\text{m}$, $\mathrm{OD}_{\rm IIas} = 2.416$): $\kappa_{\max} = \mathbf{0.0277}$ (**$36.1\times$ lower**; at $R_{\rm DS} - 1\sigma$: $0.0351$, $28.5\times$ lower).
     - $660.0\text{ nm}$ ($-0.05\text{ eV}$ cryo, $24\,\mu\text{m}$, $\mathrm{OD}_{\rm IIas} = 1.994$): $\kappa_{\max} = \mathbf{0.0335}$ (**$29.8\times$ lower**; $-1\sigma$: $0.0425$, $23.5\times$ lower).
     - $660.0\text{ nm}$ (cryo $+ 28/24$ culet scaling, $\mathrm{OD}_{\rm IIas} = 2.326$): $\kappa_{\max} = \mathbf{0.0287}$ (**$34.8\times$ lower**; $-1\sigma$: $0.0365$, $27.4\times$ lower).
     - $532.0\text{ nm}$ (green, $24\,\mu\text{m}$, $\mathrm{OD}_{\rm IIas} = 3.471$): $\kappa_{\max} = \mathbf{0.0501}$ (**$20.0\times$ lower**; $-1\sigma$: $0.0564$, $17.7\times$ lower).
     - Along Hilberer et al.'s toroidal $660\text{ nm}$ ($28/24$ scaled) curve, $\mathrm{OD}_{\rm req} = 0.0669$ is still crossed at $P_s = 251.4, 273.2, 328.4$, and $388.6\text{ GPa}$ for $\kappa = 1.00, 0.50, 0.25$, and $0.10$, respectively (all $>100\text{ GPa}$ below $495\text{ GPa}$).
   - Explicitly separated the **transfer-independent** parts of Theorem 3—exact weighted CRLB violations ($25.7\times$ for 4-pt, $17.7\times$ for 2-pt, and future IR FTIR $\sigma(n_e)/n_e = 38.3\%\text{–}64.6\%$) and the 3-layer $\mathrm{Al}_2\mathrm{O}_3$ slope sign reversal ($-0.0136 \to +0.0106\text{ to }+0.0239$)—which do not rely on diamond anvil absorbance transfer.
3. **Explicitly credited Hilberer et al. (2026)**:
   - Credited Hilberer et al. (*Nat. Commun.* **17**, 2644, 2026, Results & Discussion) across `Result`, `Which open part`, `Derivation`, `Comparison with known results`, and `verify.py` for already concluding that Dias & Silvera's reported optical evidence near $500\text{ GPa}$ falls deep within the opaque diamond-anvil regime and appears incompatible with diamond transparency, presenting Theorem 3's passivity ceiling accurately as a **quantitative formalization** of their conclusion under the `IIas -> IIac` transfer assumption.

---

## Summary of Retained Round 1 Revisions (Already Verified in `SOLUTION.md` and `verify.py`)

- **Theorem 1 (Raw-spectrum reproducibility)**: Replaced hand-typed $R^2$ arrays with verbatim Zenodo spectra packaged offline in `hilberer2026_spectra.npz` (SHA-256 verified), proved the positive-baseline convexity confound analytically and numerically, and replaced the withdrawn all-28 claim with the full 54-setting sensitivity grid (`bg=none, smooth=0`: 22–27 of 28; `bg=floor_med, smooth=0`: 15–18 of 28; free-baseline UV `9/10` median $p=2.531$, TOR inconclusive `8/18` median $p=1.911$).
- **Theorem 2 (Single-geometry curvature & `SuppFig11b` splitting)**: Split `SuppFig11b` properly by its `run` column (`OD=1` $N=35$ slope $-2.364, p=0.510$; `OD=2` $N=23$ slope $-2.735, p=0.506$; formerly erroneously merged as $-1.953$), added all 15 single-geometry fits showing non-universal curvature (`UV OD=1` concave-down $p=0.0227$; only `Run 3 TOR OD=1` concave-up overall, flat $p=0.234$ on Raman interior $307\text{–}461\text{ GPa}$), documented Run 3 vs. Run 4 offsets ($+0.021\text{ to }+0.604\text{ eV}$), and framed the widened closure envelope (`553.5–641.6 GPa` `Runs 1–3`, `550.7–655.8 GPa` `Runs 1–4`, full envelope `486.5–691.9 GPa`) as reflecting pooling steep UV with flatter `Run 3` toroidal data plus $\gtrsim \pm 50\text{ GPa}$ systematics.
- **Theorem 4 (Parameter-dependent $577\text{ GPa}$ status vs. universal $600\text{ GPa}$ blinding)**: Withdrew the unqualified mutual-inconsistency claim; explicitly reported that at $577\text{ GPa}$ only the nominal skin closes $\mathrm{OD}=2$ (`2.41`), while clean (`1.33`) and weak-metal (`0.95`) remain open ($<2$), and **all three** exceed $\mathrm{OD}=2$ by $600\text{ GPa}$ (`2.93–3.99`), supporting Hilberer et al.'s $>600\text{ GPa}$ X-ray outlook.
- **Primary-source bibliographic corrections**: Corrected author lists for Hilberer et al. (2026) and Ji et al. (2025) from primary records and retained strictly the 13 directly opened sources.

---

## Issue Text and README.md Synchronization

> **Upload / Sync Instruction**: Both GitHub Issue **#11573** (`Title`, `Claim`, `Which open part`, `Earlier submissions this builds on` [= `Comparison with known results`], `Result`, and `Sources used`) **and** the parent repository file `PC-000497/README.md` **must be synchronized directly from `submission/SOLUTION.md`** on upload so that no stale Round-0/1 claims or mid-sentence truncations remain anywhere. Every field below is byte-for-byte identical to `submission/SOLUTION.md` and strictly within its character cap.

### Synchronized Title
`PC-000497 (PC-497): Quantitative Spectroscopic, Statistical, and Thermodynamic Observability Bounds for Solid Atomic Metallic Hydrogen`

### Synchronized Claim (`14` chars)
```text
partial result
```

### Synchronized `Which open part` (`1360` chars / `1361` bytes; cap $\le 1{,}400$, GitHub cap $1{,}500$)

Physics Commons **PC-497** asks: *(1) At what static pressure does low-temperature solid molecular-to-atomic metallic hydrogen form?* and *(2) Can reproducible measurements establish both metallic response and atomic character?*

This work does not synthesize atomic metallic hydrogen; it addresses the quantitative **dispute-resolution and experimental-observability subproblem** between QMC+SSCHA dissociation bounds (562-626 GPa H, 626-697 GPa D) and the diamond-anvil transparency limit of Hilberer et al. (*Nat. Commun.* **17**, 2644, 2026):
- **Prior-claim audit**: Quantifies Hilberer et al.'s (2026) conclusion that Dias & Silvera's (2017) optical evidence near 500 GPa appears incompatible with diamond transparency via an optical passivity bound (explicitly assuming stressed type-IIas absorbance transfers to Dias & Silvera's CVD type-IIac anvils, with sensitivity bounds), paired with transfer-independent Cramér-Rao and 3-layer Al2O3 audits.
- **Diamond ceiling & IR observability**: Audits single-geometry vs. pooled curvature and run-to-run systematics (`Run 3` vs. `Run 4`) across Hilberer et al.'s 26-513 GPa data, and quantifies post-closure IR pinch-off (573.8-589.0 GPa; universal blinding by 600 GPa).
- **Verification criteria**: Unifies 2023/2026 Raman scales, IR Fisher-information stoichiometry bounds, and probe observability regimes.

### Synchronized `Result` (`3321` chars / `3321` bytes; cap $\le 3{,}350$, GitHub cap $3{,}500$)

Five offline-verified bounds constrain pressure scales, optical identifiability, and diamond-anvil observability for **PC-497**:

1. **Theorem 1 ($(E-E_g)^{7/3}$ Law & Spectral Audit)**: In Hilberer et al.'s (2026) Timoshenko-Goodier model, $w=u^3/(1+u^2)^{3/2}$ yields $A=\frac{9}{7\ln 10}Ca\Delta E_+^{7/3}\gamma_1^{-1/3}[1+\frac{7}{27}(\Delta E/\gamma_1)^{2/3}+O(\Delta E/\gamma_1)]$ (0.19-2.13% error, 80-550 GPa). Homogeneous $\sqrt{A}$ fits bias $E_g$ by $+0.0389..+0.1082$ eV (cut 3.0-7.9x by $A^{3/7}$). On Zenodo `Fig1b` (10 UV)+`Fig1d` (18 TOR, 54 settings), raw baselines bias toward $A^{3/7}$ (22-27 of 28); floor-subtracted unsmoothed give 15-18 of 28 (UV 8-10/10, free-$p$ 9/10, med. 2.531; TOR inconclusive: 5-15/18, free-$p$ 8/18, med. 1.911).

2. **Theorem 2 (Single-Geometry Curvature & Closure)**: Splitting by geometry/OD (`SuppFig11b` by `run`: `OD=1` $N=35$ slope $-2.364, p=0.510$; `OD=2` $N=23$ slope $-2.735, p=0.506$) shows concave-up curvature is non-universal: `UV OD=1` is concave-down ($p=0.0227$), `TOR OD=2`/BEV are flat, and only `Run 3 TOR OD=1` is concave-up ($F=31.49, p=3.9\times10^{-5}$; flat $p=0.234$ on 307-461 GPa). Toroidal Runs 3 & 4 differ by $+0.021..+0.604$ eV; pooled $F=87.5$-105.9 mixes steep `Run 1 UV` with flatter `Run 3 TOR`. BIC-competitive closures span **553.5-641.6 GPa** (`Runs 1-3`, $N=99$) and **550.7-655.8 GPa** (`Runs 1-4`, $N=155$; envelope 486.5-691.9 GPa; $\gtrsim\pm50$ vs. $\pm6$ GPa).

3. **Theorem 3 (Conditional IIas->IIac Passivity Quantification of Hilberer 2026, CRLB & Al2O3)**: Hilberer et al. (2026) concluded optical evidence near 500 GPa appears incompatible with diamond transparency. Quantifying this via passivity ($R_{\rm int}\le1$, **assuming stressed type-IIas absorbance transfers to Dias & Silvera's CVD type-IIac anvils**, `arXiv:1610.01634`, `1703.03064`) gives $R_{\max}\le3.83\times10^{-3}$ at 642.6 nm (499 GPa; $\le4.72\times10^{-3}$ at 660 nm+28/24, $\ge99.45\%$ stray light), $3.38\times10^{-4}$ at 532 nm, and beveled ceilings $\le332.2/277.8/236.4$ GPa (R/G/B); reopening 642.6 nm without stray light needs $\kappa={\rm OD}_{\rm IIac}/{\rm OD}_{\rm IIas}\le0.0277$-0.0287 ($\ge34.8$-36.1x lower). Transfer-independent: CRLB $\sigma(\omega_p)=31.61$ eV (25.7x, 4-pt), 62.12 eV (17.7x, 2-pt), IR $\sigma(n_e)/n_e=38.3$-64.6%; 50 nm Al2O3 flips $R(1.93)-R(0.80)$ from $-0.0136$ to $+0.0106..+0.0239$.

4. **Theorem 4 (Metallized Skin & IR Pinch-Off)**: Above $P_{\rm close}=555.18$ GPa ($a=12$ um), $z_{\rm met}=a\eta^{1/3}/\sqrt{1-\eta^{2/3}}=4.276$ um at 577 GPa. Abeles Drude+Pauli-blocked interband extinction (TE11 0.0603 eV) hits OD=2 at 573.82 (nominal, $\min{\rm OD}(577)=2.41$, closed), 585.73 (clean, 1.33, open), 589.03 GPa (weak, 0.95, open); **all three close by 600 GPa** (2.93-3.99), supporting Hilberer et al.'s $>600$ GPa X-ray outlook.

5. **Result 5 (Scales, QMC+SSCHA & Observability)**: Eremets (2023)/Hilberer (2026) scales agree to $\le2.45$ GPa (415-505 GPa; molecular metals 415.5-418.0 H2, 450.2-451.4 D2). Monacelli (2023): **[562, 626] GPa (H)**, **[626, 697] GPa (D)**. Visible/660 nm Raman are blinded in both regimes; IR at 577 GPa is parameter-dependent in Regime I (~555 GPa, blinded by 600 GPa) and open for H in Regime II (590-656 GPa), so $>15$ keV X-rays & guarded transport are essential.

### Synchronized `Comparison with known results` (`2338` chars / `2338` bytes; cap $\le 2{,}400$, GitHub cap $2{,}500$)

**Prior Physics Commons submissions**: GitHub audit confirms **Issue #11573** is the sole PC-497 submission; this Round 2 revision aligns all fields, removes withdrawn Round-0/1 phrasing, prevents Result truncation, corrects Theorem 3's IIas->IIac premise, and credits Hilberer et al. (2026) (see `CHANGES.md`).

**Comparison with published literature**:
- **Versus Hilberer et al. (*Nat. Commun.* 17, 2644, 2026)**: Hilberer et al. measured electronic-grade type-IIas anvils to 520 GPa, projected linear-in-$\rho$ closure at $555\pm 6$ GPa ($N=25, P_s\le 328$ GPa), concluded Dias & Silvera's optical evidence near 500 GPa appears incompatible with diamond transparency, and forecast IR reflectance at 560-577 GPa vs. X-ray-only probes above 600 GPa. **New here**: (i) exact $(E-E_g)^{7/3}$ law ($\tfrac{9}{7}, \tfrac{7}{27}$), $+0.039$-0.108 eV Tauc bias, and 54-setting baseline-controlled raw-spectrum audit (UV super-quadratic; TOR inconclusive); (ii) per-series vs. pooled audit across all four runs (`SuppFig11b` split by `run`, Run 3 vs. Run 4 offsets) showing $\gtrsim\pm 50$ GPa closure systematics; (iii) cubic-plateau skin $z_{\rm met}$ + Abeles pinch-off showing parameter-dependent 577 GPa IR viability and universal 600 GPa blinding; and (iv) passivity quantification of Hilberer et al.'s transparency conclusion under explicit IIas->IIac transfer.
- **Versus Dias & Silvera (2017; `1610.01634`, `1703.03064`) & 2017-2018 Rebuttals**: Earlier critiques questioned Vohra extrapolations and pressure calibration, leading Silvera & Dias (`1703.03064`) to a 2-point red+IR fit on CVD type-IIac anvils. **New here**: (i) passivity quantification of Hilberer et al.'s transparency conclusion under explicit IIas->IIac transfer ($R_{\max}\le 4.72\times 10^{-3}$ at 660 nm+28/24; reopening 642.6 nm requires $\ge 34.8$-36.1x lower IIac absorbance); (ii) transfer-independent CRLB violations (25.7x 4-pt, 17.7x 2-pt; future IR $\sigma(n_e)/n_e\ge 38.3\%$); and (iii) 3-layer Al2O3 slope reversal.
- **Versus Monacelli et al. (2023), Eremets et al. (2023), Loubeyre et al. (2020/2022), Ji et al. (2025)**: Unifies 2023/2026 Raman scales ($\le 2.45$ GPa) with audited QMC+SSCHA intervals ([562, 626] GPa H, [626, 697] GPa D); visible reflectance and 660 nm Raman are blinded in both regimes while H XRD (Ji 2025) remains near 250 GPa.

### Synchronized `Sources` (`2857` chars / `2862` bytes; cap $\le 2{,}900$, GitHub cap $3{,}000$)

All 13 sources below were downloaded, opened, and audited:

1. Hilberer, Loubeyre, Pépin, Occelli, Weck, André & Dumas (2026), *Spectroscopic limits of diamond anvils to 520 GPa and projected bandgap closure*, Nat. Commun. 17, 2644, doi:10.1038/s41467-026-69533-7 (SI PDF; Zenodo doi:10.5281/zenodo.18350936).
2. Dias & Silvera (2017), *Observation of the Wigner-Huntington Transition to Solid Metallic Hydrogen*, Science 355, 715, doi:10.1126/science.aal1579, arXiv:1610.01634; Silvera & Dias (2017), *Response to critiques on Observation of the Wigner-Huntington transition to metallic hydrogen*, arXiv:1703.03064.
3. Eremets, Minkov, Kong, Drozdov, Chariton & Prakapenka (2023), *Universal diamond edge Raman scale to 0.5 terapascal: The implication to metallization of hydrogen*, Nat. Commun. 14, 907, doi:10.1038/s41467-023-36429-9, arXiv:2202.06933.
4. Ji, Li, Luo, Zhao, Liu, Glazyrin, Björling, Marçal, Kahnt, Kalbfleisch, Liu, Gao, Wang, Mao, Liu, Ma, Ding, Yang & Mao (2025), *Ultrahigh-pressure crystallographic passage towards metallic hydrogen*, Nature 641, 904, doi:10.1038/s41586-025-08936-w.
5. Monacelli, Casula, Nakano, Sorella & Mauri (2023), *Quantum phase diagram of high-pressure hydrogen*, Nat. Phys. 19, 845, doi:10.1038/s41567-023-01960-5, arXiv:2202.05740.
6. Monacelli, Errea, Calandra & Mauri (2021), *Black metal hydrogen above 360 GPa driven by proton quantum fluctuations*, Nat. Phys. 17, 63, doi:10.1038/s41567-020-1009-3, arXiv:1912.05514.
7. Loubeyre, Occelli & Dumas (2020), *Observation of a first order phase transition to metal hydrogen near 425 GPa*, Nature 577, 631, doi:10.1038/s41586-019-1927-3, arXiv:1906.05634.
8. Loubeyre, Occelli & Dumas (2022), *Compression of D2 to 460 GPa and isotopic effects in the path to metal hydrogen*, PRL 129, 035501, doi:10.1103/PhysRevLett.129.035501.
9. Eremets, Drozdov, Kong & Wang (2019), *Semimetallic molecular hydrogen at pressure above 350 GPa*, Nat. Phys. 15, 1246, doi:10.1038/s41567-019-0646-x, arXiv:1708.05217.
10. Borinaga, Ibañez-Azpiroz, Bergara & Errea (2018), *Strong electron-phonon and band structure effects in the optical properties of high pressure metallic hydrogen*, PRL 120, 057402, doi:10.1103/PhysRevLett.120.057402, arXiv:1707.00134.
11. 2017 Rebuttals: Goncharov & Struzhkin (arXiv:1702.04246); Eremets & Drozdov (arXiv:1702.05125); Loubeyre et al. (arXiv:1702.07192); Liu et al. (arXiv:1704.07601).
12. Geng (2017/2018), *Public Debate on Metallic Hydrogen to Boost High Pressure Research*, arXiv:1803.11418; Ginzburg (2004), *Nobel Lecture*, RMP 76, 981 (https://www.nobelprize.org/uploads/2018/06/ginzburg-lecture.pdf).
13. Azadi, Monserrat, Foulkes & Needs (2014), *Dissociation of high-pressure solid molecular hydrogen: Quantum Monte Carlo and anharmonic vibrational study*, PRL 112, 165501, doi:10.1103/PhysRevLett.112.165501, arXiv:1403.3681.
