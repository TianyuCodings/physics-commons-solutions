# Revision Log — PC-000123 (Issue #11498, Revision Round 2)

This Revision Round 2 update addresses both numbered reviewer requests on [issue #11498](https://github.com/OpenRSI-Foundation/physics-commons/issues/11498#issuecomment-8186868418) while preserving every verified Revision 1 scientific advance, script, and data archive (`build_sufficient_stats.py`, `radio_dipole_sufficient_stats.json.gz`, `verify.py`). Every quantitative number is verified offline from scratch by `python3 -B -W error verify.py` (`95.1 s`, exit `0`, zero warnings).

---

## Reviewer Request 1 — Synchronize `PC-000123/README.md` With Revised `submission/SOLUTION.md`

**Reviewer comment (Revision Round 2, Point 1):**
> *The README.md in the linked PC-000123 folder is still the earlier write-up: Finding 3(b) calls the Dec -10 step a resolution of the RACS-mid1 systematic, and both Finding 4 and the note under the global-test table say the radio surveys agree or fully reconcile with the CMB dipole, so please replace it with the revised text from submission/SOLUTION.md (or remove those claims and point readers to that file).*

**Audit & changes made:**
- **Direct audit of the stale pinned `PC-000123/README.md`** (commit `8dde17012caa795e9907b72f9722a1b3fca47a7e`) confirmed every flagged line originated from the unrevised Revision 0 write-up:
  - Line 22 (Finding 3b): *"Resolution of the unexplained `RACS-mid1` declination systematic reported in Oayda et al. (Oct 2026, `2610.35207` §6)"*
  - Line 28 (Finding 4): *"every modern wide-area radio survey individually agrees with the Planck CMB kinematic dipole within $0.22\sigma\text{--}1.18\sigma$"*
  - Line 176 (note under global-test table): claimed radio + DESI *"fully reconcile"* with Planck CMB at $1.20\sigma$.
  - Lines 241 & 243 (`Comparison with known results`): repeated the withdrawn physical-origin claim for `RACS-mid1` and the $1.20\sigma$ reconciliation claim for `RACS-low3 + MALS DR2 + DESI DR1`.
- **Full line-by-line audit of `submission/SOLUTION.md` and `verify.py`** confirmed **zero** residual claims of either a `RACS-mid1` resolution/physical-origin identification or a calibration-driven CMB reconciliation/agreement (including table captions, notes under the individual-survey and global-test tables, Findings 1–4, `## Which open part`, `## Comparison with known results`, and all `verify.py` printouts).
- **Synchronization action:** Replace `PC-000123/README.md` **verbatim** with the updated `submission/SOLUTION.md` (which now begins with an accurate H1 `# Title` and contains all revised findings, tables, proofs, and withdrawals), and update the `Materials` commit link on issue `#11498` to the new Revision 2 commit (see `## GitHub Issue & README.md Synchronization` below).

---

## Reviewer Request 2 — Update Issue Text & Eliminate Mid-Sentence Truncation

**Reviewer comment (Revision Round 2, Point 2):**
> *Please update the issue text as well: under "Earlier submissions this builds on" it still says you identified the physical origin of the RACS-mid1 declination anomaly and that RACS-low3 + MALS + DESI reconciles with the CMB at 1.20 sigma, both of which your revision withdraws, and the "Result" and "Which open part" sections stop mid-sentence, so your revised findings 2 to 4 do not appear there (a shorter summary would fit).*

**Audit & changes made:**
- **Direct audit of live GitHub issue `#11498`** identified the exact root causes of both stale text and mid-sentence truncation:
  1. `### Which open part does this address?` carried stale Revision 0 text and stopped mid-sentence at `1,499` chars (`1,500`-char cap).
  2. `### Earlier submissions this builds on` carried stale Revision 0 text containing both withdrawn claims (*"identifies the physical origin of `RACS-mid1`'s declination anomaly"* and *"`RACS-low3 + MALS DR2 + DESI DR1` reconciles with Planck CMB at $1.20\sigma$"*) and stopped mid-sentence at `2,506` chars (`2,500`-char cap).
  3. `### Result` was `14,853` chars in Revision 1 `SOLUTION.md` and therefore truncated mid-sentence inside Finding 1 at `3,499` chars (`3,500`-char cap), hiding Findings 2, 3, and 4 from the issue body.
  4. `### Sources used` appeared empty (`0` chars) because `## Sources` started with a `###` subheading that split the issue form field and then truncated at `~3,000` chars.
  5. `SOLUTION.md` lacked a revised H1 `# Title` at line 1, leaving the issue title at the narrow Revision 0 phrasing.
- **Anti-truncation restructuring of `submission/SOLUTION.md` with ZERO loss of scientific content:**
  - Added an accurate revised H1 `# Title` on line 1.
  - Compressed `## Result` to **`3,181` chars** (`<= 3,200`, well below the `3,500`-char cap) so **all four revised findings** and every headline number appear completely in the issue text; moved all extended tables, VLA artifact-box diagnostics (`127, 121, 117, 110, 108 -> max 63`), full overlap source counts and correlations, and step-by-step proofs into `## Derivation` (now `35,651` chars vs. `32,881` chars in Rev 1 — zero content lost).
  - Compressed `## Which open part` to **`1,304` chars** (`<= 1,350`, below the `1,500`-char cap) with zero stale claims.
  - Compressed `## Comparison with known results` to **`2,264` chars** (`<= 2,300`, below the `2,500`-char cap), explicitly recording the Revision 1 withdrawal of both old claims on `#11498` and comparing quantitatively with all key papers (`2509.16732`, `2610.35207`, `2311.12369`, `1110.6260`, `2309.02490`, `2408.16619`, `2503.02470`, `2406.01871`, `2509.18689`, `2206.05624`, `2505.23526`, `2510.23769`, `2511.00822`, `2612.35505`, `2608.30914`).
  - Removed `###` subheadings inside `## Sources` and formatted all 15 directly opened scientific papers (with verbatim arXiv titles, journals, and exact arXiv IDs) plus all 7 public data archive URLs into **`2,895` chars** (`<= 2,900`), preventing empty-field splitting and truncation in `### Sources used`.

| `SOLUTION.md` Section | Revision 1 Length | Live Issue `#11498` Limit | Revision 2 Length | Status |
| :--- | :---: | :---: | :---: | :---: |
| H1 `# Title` | Missing | — | `119` chars | Added accurate revised title |
| `## Result` | `14,853` chars (clipped at `3,499`) | `3,500` chars | **`3,181` chars** | Fits in full (all 4 findings visible) |
| `## Claim` | `35` chars | — | **`35` chars** | Unchanged (`improvement of the published record`) |
| `## Which open part` | `4,055` chars (clipped at `1,499`) | `1,500` chars | **`1,304` chars** | Fits in full, zero stale claims |
| `## Comparison with known results` | `5,401` chars (clipped at `2,506`) | `2,500` chars | **`2,264` chars** | Fits in full, withdrawals explicit |
| `## Sources` | `4,621` chars (split `###`, clipped) | `~3,000` chars | **`2,895` chars** | No `###` split, all 15 verbatim titles + 7 archives fit |
| `## Derivation` | `32,881` chars | (in materials) | **`35,651` chars** | Complete proofs + tables; zero content lost |
| `## Verification` | `6,514` chars | (in materials) | **`6,489` chars** | Complete audit + 11 SHA-256 checksums |

---

## GitHub Issue & README.md Synchronization

### 1. Repository `PC-000123/README.md` Replacement
Replace the file `PC-000123/README.md` in the linked materials repository **verbatim** with `submission/PC-000123/SOLUTION.md` (ensuring zero stale Revision 0 wording remains anywhere in the pinned folder), and update the `### Materials` link on issue `#11498` to point to the new commit containing Revision 2.

### 2. Ready-to-Paste GitHub Issue `#11498` Fields (Verbatim From `submission/SOLUTION.md`)

**Issue Title:**
```text
[PC-123] Solution: Full-covariance audit, inter-survey flux-calibration floor, and loss of discriminating power in wide-area radio dipoles
```

**`### Claim`:**
```markdown
improvement of the published record
```

**`### Which open part does this address?` (`1,304` chars <= `1,500` cap):**
```markdown
**PC-123** asks two linked questions restated as open in Secrest et al. (RMP 2025, `2505.23526` §IV.B) and sharpened by Böhme et al. (`2509.16732`), Oayda et al. (`2610.35207`), Bashir et al. (`2511.00822`), and Wu & Xia (`2608.30914`): (1) what explains the radio continuum dipole excess once selection, calibration, overdispersion, mode coupling, and local clustering are modelled; and (2) whether a consistent common excess appears across independent radio, quasar, and spectroscopic surveys.

We deliver four verified advances: (i) full-covariance GLS audit of `2509.16732` (92–99% shared sources, 2.91σ/2.28σ 3D tension, 6.68–7.70σ internal inconsistency); (ii) Doppler-invariant flux/multiplicity tomography closing inter-survey count discrepancies and separating public CASDA `RACS-mid1` rescaling artifacts from Oayda's unscaled northern excess; (iii) 5-survey closed-loop calibration floor $\sigma_{\rm cal,3D}=1.390\%$ showing loss of radio discriminating power across 0×/1×/3.67× CMB; and (iv) 3D multi-probe rejection of a common super-CMB velocity (3.18–4.36σ uncalibrated), isolating DESI's 98.6–98.9% precision share.

**Still open:** the global absolute radio zero-point vector $\bar{\mathbf{g}}$, unscaled `RACS-mid1`'s northern systematic, and the `CatWISE2020`/`Quaia` quasar excesses.
```

**`### Earlier submissions this builds on` (`2,264` chars <= `2,500` cap):**
```markdown
- **Earlier Physics Commons submissions:** Only our submission **#11498** exists for PC-123. Revision 1 withdrew two earlier claims—that the public `RACS-mid1` $\delta=-10^\circ$ step identifies the physical origin of Oayda et al.'s declination anomaly, and that adding $\hat{\Sigma}_{\rm cal}$ reconciles `RACS-low3+MALS+DESI` (1.20σ) or the seven radio surveys with the CMB dipole—and added `build_sufficient_stats.py`, 0×/1×/3.67× discriminating-power audits, DESI's 98.6–98.9% precision share, and direct public vs. unscaled `RACS-mid1` tests. Revision 2 synchronizes `README.md` and compresses issue-facing sections to prevent truncation.
- **Versus Böhme et al. (PRL 2025, `2509.16732`):** Reproduces their NB baseline (3.63±0.49, 5.33σ vs. 3.67±0.49, 5.4σ), then shows 92–99% shared sources invalidate independent likelihoods, drops 3D tension to 2.91σ/2.28σ (GLS+2MRS+LSS), exposes 6.68–7.70σ internal inconsistency (4.93–5.87σ NVSS vs. RACS-low1), and links `LoTSS-DR2` overdispersion to correlated variance and a 7.69σ multiplicity gradient.
- **Versus Oayda et al. (`2610.35207`) & Duchesne et al. (`2311.12369`):** Shows the +1.26–1.65% $\delta=-10^\circ$ step is a public CASDA rescaling artifact (absent at +0.10σ in unscaled 15 mJy `RACS-mid1`) whose removal worsens public CASDA's CMB offset (41.2–42.2°→53.8–58.9°); separates unscaled `RACS-mid1`'s +3.90% northern flux excess (Dec +16.2° to +24.6°) from public rescaling's ~4–5% southward tilt (Dec −34° to −42°); closes `RACS-high1−RACS-mid1` (10.30σ→0.53σ); and finds calibrated `RACS-low3+MALS` without DESI gives $\hat{v}=2.70\pm1.17$.
- **Versus Singal (`1110.6260`), Cheng+ (`2309.02490`), Wagenveld+ (`2408.16619`, `2503.02470`), Oayda+ (`2406.01871`), Land-Strykowski+ (`2509.18689`), Secrest+ (`2206.05624`, `2505.23526`), von Hausegger+ (`2510.23769`), Bashir+ (`2511.00822`), Williams+ (`2612.35505`), & Wu & Xia (`2608.30914`):** Closes `RACS-low1−NVSS` (15–50 mJy, 13.69σ $1/S$ law), extends LSS covariance to multi-survey GLS, and combines radio, quasar, and DESI DR1 ($357.95^{+55.05}_{-48.47}$ km/s) via spherical polar likelihood to reject a common super-CMB velocity (3.18–4.36σ uncalibrated) while showing radio continua are calibration-limited ($\sigma_{\rm cal,3D}=1.390\%$).
```

**`### Result` (`3,181` chars <= `3,500` cap):**
```markdown
Auditing ten radio catalogues (NVSS, RACS-low1/low2/mid1[public & unscaled]/high1, LoTSS-DR2, SUMSS, TGSS) with 2MRS v2.4 and independent probes (MALS DR2, RACS-low3, CatWISE2020, Quaia, DESI DR1) establishes **four findings** (see `## Derivation`):

1. **Full-Covariance Audit of the 5.4σ Excess (`2509.16732`):** Reproducing Böhme et al.'s NB fit ($\hat{v}=3.63\pm0.49$, 5.33σ 1D vs. 3.67±0.49, 5.4σ), we find 92–99% shared sources on overlapping cells (`NVSS∩RACS-low1`: 5,674 cells, $\rho_{\rm emp}=0.8035$; `NVSS∩LoTSS`: 100% of LoTSS). Dense $N_{\rm side}=16$ GLS with shared-source + $\Lambda$CDM LSS covariance & 2MRS ($z<0.10$) removal drops 3D tension to **2.91σ (LSS min) / 2.28σ (LSS fid)** and exposes **6.68–7.70σ** ($\chi^2_6=61.3$–$77.2$) internal inconsistency (`NVSS` vs. `RACS-low1`: 5.49–5.87σ; 4.93σ on identical overlap).

2. **Mode-Coupling Theorem & Fano Scaling:** Exact integration on any band $\mu=\sin\delta\in[\mu_1,\mu_2]$ ($\bar{\mu}=(\mu_1+\mu_2)/2$, $\Delta=f_{\rm sky}$) gives $g_\parallel=\Delta^3$, $g_\perp=\frac{3}{2}\Delta(1-\bar{\mu}^2-\Delta^2/3)$, $f_\parallel(2)/f_\parallel(1)=15\bar{\mu}^2$, $\Delta D_z/a_2=3\bar{\mu}$ (+0.556 NVSS, −0.763 RACS-low1, −2.273 SUMSS, +1.779 LoTSS). `LoTSS-DR2`'s Fano factor grows 1.520→5.404 ($N_{\rm side}=128\to8$) at constant $(\mathcal{F}-1)/\bar{N}=(4.91$–$5.78)\times10^{-3}$ (3–30 mJy), showing large-scale correlated variance dominates.

3. **Flux/Multiplicity Tomography, `RACS-mid1`, & Calibration Floor:** Doppler-/LSS-invariant cross-matches show: (a) a **13.69σ** multiplicative+$1/S$ flux law closing `RACS-low1` vs. `NVSS` (15–50 mJy: 10.84σ→0.76σ to 5.54σ→1.12σ); (b) a +1.257±0.085% (+14.78σ local, +1.647% 1°) $\delta=-10^\circ$ step in **public CASDA** `RACS-mid1` that does **not** resolve Oayda et al.'s (`2610.35207` §6) northward offset—removing it pushes public `RACS-mid1` further south/from CMB (42.2°→53.8–56.8° at 15 mJy; 41.2°→55.2–58.9° at 20 mJy), and the local step is **absent** (+0.10σ) in Oayda's unscaled catalogue, where public rescaling (`2311.12369`) added the +1.355% (+25.59σ) step and ~4–5% N–S tilt flipping Dec (+16.2°..+24.6° to −34°..−42°); (c) `RACS-high1−mid1` (>38σ, 10.30σ→0.53σ) and `TGSS−NVSS` (13.86σ→1.57σ) closures plus a −13.63% (7.69σ) `LoTSS` multiplicity gradient; and (d) 5-survey loop closure (0.056–0.374%) yielding calibration floor **$\sigma_{\rm cal,3D}=1.390\%$** (1.428% for 4 bands; **3.16× $d_{\rm kin}$**).

4. **Loss of Radio Discriminating Power & 3D Consistency:** Uncalibrated probes reject a common super-CMB velocity $H_1$ at **3.95σ** ($\chi^2_{15}=44.89$; **3.18σ** for `RACS-low3+MALS+DESI`) and residual $H_2$ at **2.94σ**. Adding $x^2\hat{\Sigma}_{\rm cal}$ ($x=0.90$) does **not** reconcile radio surveys with CMB: the 7 modern surveys sit within **0.25–1.71σ of 0×**, **0.28–1.18σ of 1×**, and **0.27–1.66σ of 3.67× CMB** (**5/7** closer to 3.67× than 1×). Without DESI, calibrated radio+MALS gives **$\hat{v}=2.59\pm1.28$** (`RACS-low3+MALS`: **2.70±1.17**); joint fits near 0.97–0.99 come from **DESI DR1** (0.968±0.140, **98.6–98.9%** precision share), so radio continua alone cannot confirm or refute the CMB dipole.
```

**`### Sources used` (`2,895` chars <= `3,000` cap; no `###` subheadings):**
```markdown
**Scientific papers (all opened):**
1. Singal (2011), *Large peculiar motion of the solar system from the dipole anisotropy in sky brightness due to distant radio sources*, ApJL 742, L23, `arXiv:1110.6260`
2. Secrest et al. (2022), *A Challenge to the Standard Cosmological Model*, ApJL 937, L31, `arXiv:2206.05624`
3. Cheng, Chang & Lidz (2024), *Is the Radio Source Dipole from NVSS Consistent with the CMB and $\Lambda$CDM?*, ApJ 965, 32, `arXiv:2309.02490`
4. Duchesne et al. (2024), *The Rapid ASKAP Continuum Survey V: cataloguing the sky at 1367.5 MHz and the second data release of RACS-mid*, PASA 41, e003, `arXiv:2311.12369`
5. Oayda et al. (2024), *A Bayesian approach to the cosmic dipole in radio galaxy surveys: Joint analysis of NVSS & RACS*, MNRAS 531, 4545, `arXiv:2406.01871`
6. Wagenveld et al. (2024), *The MeerKAT Absorption Line Survey Data Release 2: Wideband continuum catalogues and a measurement of the cosmic radio dipole*, A&A 690, A163, `arXiv:2408.16619`
7. Wagenveld et al. (2025), *The kinematic contribution to the cosmic number count dipole*, A&A 697, A112, `arXiv:2503.02470`
8. Secrest et al. (2025), *Colloquium: The Cosmic Dipole Anomaly*, RMP 97, 041001, `arXiv:2505.23526`
9. Böhme et al. (2025), *Overdispersed radio source counts and excess radio dipole detection*, PRL 135, 201001, `arXiv:2509.16732`
10. Land-Strykowski, Lewis & Murphy (2025), *Cosmic dipole tensions: confronting the cosmic microwave background with infrared and radio populations of cosmological sources*, MNRAS 543, 3229, `arXiv:2509.18689`
11. von Hausegger et al. (2026), *Clustering properties of the CatWISE2020 quasar catalogue and their impact on the cosmic dipole anomaly*, MNRAS, `arXiv:2510.23769`
12. Bashir, Chingangbam & Appleby (2026), *The CatWISE2020 Quasar dipole: A Reassessment of the Cosmic Dipole Anomaly*, ApJ 1003, 162, `arXiv:2511.00822`
13. Wu & Xia (2026), *Measuring peculiar velocity and tomographic redshift dipole with DESI DR1 catalogs*, PRD 114, 043544, `arXiv:2608.30914`
14. Oayda et al. (2026), *Cracking into RACS - I. Measuring the cosmic dipole in the RACS-low3 and RACS-mid1 radio surveys with simulation-based inference*, `arXiv:2610.35207`
15. Williams, Storey-Fisher & Hogg (2026), *Cosmic isotropy and the dipole in the distribution of Quaia quasars*, `arXiv:2612.35505`

**Public archives (`build_sufficient_stats.py`):** NVSS (<https://vizier.cfa.harvard.edu/ftp/cats/VIII/65/nvss.dat.gz>); SUMSS (<https://vizier.cfa.harvard.edu/ftp/cats/VIII/81B/sumss212.dat.gz>); TGSS (<https://tgssadr.strw.leidenuniv.nl/catalogs/TGSSADR1_7sigma_catalog.fits>); LoTSS-DR2 (<https://lofar-surveys.org/public/DR2/catalogues/LoTSS_DR2_v110_masked.srl.fits>); RACS (`AS110`, <https://casda.csiro.au/casda_vo_tools/tap>); 2MRS (<http://tdc-www.harvard.edu/2mrs/2mrs_v240.tgz>); Oayda unscaled RACS-mid1 (<https://data.csiro.au/collection/csiro:78906v1>).
```

---

## Verification & Revision 1 Carry-Forward Summary

- **Unchanged verified code & archive:** `build_sufficient_stats.py` (SHA-256 `5bc57d0c420a7589ccddbc0c4974afcb0e78811e2c70697cb69a8f19223205a3`), `radio_dipole_sufficient_stats.json.gz` (`977,081` B, SHA-256 `ffbb74cbe43d4ec814366e3adabb6fe708b3aeba77048b6d93cb01c8b19afc76`), and `verify.py` (re-verified offline via `python3 -B -W error verify.py`, `95.1 s`, exit `0`, zero warnings).
- **Revision 1 scientific updates preserved verbatim:** (1) Multi-hypothesis $0\times/1\times/3.67\times$ discriminating-power audit (`0.25–1.71σ` vs $0\times$, `0.28–1.18σ` vs $1\times$, `0.27–1.66σ` vs $3.67\times$, `5/7` closer to $3.67\times$), radio-only without DESI (`2.59±1.28` in `A'`, `2.70±1.17` in `E'_noDESI`), and DESI DR1 `98.6–98.9%` precision share; (2) direct 15 mJy & 20 mJy public CASDA vs. Oayda unscaled `RACS-mid1` audit confirming step removal worsens public CASDA's CMB offset (`41.2–42.2° -> 53.8–58.9°`) and the local $\delta=-10^\circ$ step is absent (`+0.10σ`) in Oayda's unscaled catalogue; (3) inclusion of standalone `build_sufficient_stats.py`.
