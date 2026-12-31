# Changes Addressing Revision Round 2 Review on Issue #11495 (PC-000119)

This document addresses both numbered reviewer requests from `pc-intake:revision-2` (2026-12-29) on issue `#11495`, provides exact ready-to-paste synchronized GitHub issue fields (all strictly sized beneath the issue-body truncation caps), and documents the required replacement of the stale `PC-000119/README.md` at pinned commit `8dde17012caa795e9907b72f9722a1b3fca47a7e`. Every number below is reproduced cleanly by `python3 -B -W error verify.py` (exit code `0`).

---

## Request 1: Synchronize Issue #11495 Text (Title, Which open part, Earlier submissions, Result) with Revised `SOLUTION.md`

> *"Please bring the issue text in line with your revised SOLUTION.md: the title still says 'Harmonized' and gives a single 0.805 +/- 0.011 (a value with mixed alignment and neutrino-mass modelling under an assumed correlation matrix, so please say so or give the ranges), and 'Which open part' and 'Earlier submissions this builds on' still say 'prior-harmonized', 'physically derived', 'harmonized DES-KiDS difference', 'eliminate any coherent flat-LCDM discrepancy' and 'overturns both claims', with superseded numbers."*

- **Root causes identified in live issue `#11495`:**
  1. When Revision 1 was posted on 2026-12-29, only `### Result` and `### Materials` were updated on `#11495`; the issue **Title**, `### Which open part does this address?`, and `### Earlier submissions this builds on` remained the unrevised initial draft.
  2. Furthermore, the issue-posting pipeline truncates `### Which open part` at 1,500 chars, `### Earlier submissions` at 2,500 chars, and `### Result` at 3,500 chars—causing all three fields in `#11495` to cut off mid-sentence (`Stöl`, `($10`, and `with *`).
  3. An automatic arXiv title check on `### Sources used` also flagged shortened/paraphrased titles (`arXiv:2509.03582`, `arXiv:2601.16165`, etc.).
- **Changes made in `SOLUTION.md` and `verify.py`:**
  1. **Revised H1 `# Title`:** Replaced the stale title with an explicitly conditional title reporting the 5,029-matrix positive-definite correlation envelope ranges across Stage-III weak-lensing configurations (`0.790–0.808`, `σ = 0.008–0.016`) and both conditional CMB tension regimes (`1.7–2.9σ` vs. unanchored primary CMB; `0.4–1.9σ` vs. BAO-anchored/PR4 CMB).
  2. **Anti-truncation restructuring of all capped summary sections (losing zero scientific content):**
     - `## Result`: tightened from 17,585 chars to **3184 chars** (strictly `<= 3,200`), presenting all four quantitative pillars with exact envelope ranges (`C1` NLA, `C2` TATT, `T4a` all-TATT, `T3`, `N2`, `E1` $3\times 2\mathrm{pt}$+4CS vs. unanchored `CMB_SPA`, *Planck* PR3+L, and BAO-anchored/PR4/unlensed CMB, plus Pillar II $\Omega_m$-leverage, Pillar III $w_0 w_a$CDM fork & 8-probe Bayesian selection, and Pillar IV physical $P_{\rm NL}(k,z)$ baryonic vs. linear-growth bounds), while preserving every full derivation and all seven tables intact inside `## Derivation`.
     - `## Which open part`: tightened from 3,253 chars to **1340 chars** (strictly `<= 1,350`), removing all stale claims and preventing mid-sentence truncation.
     - `## Comparison with known results` (populates `### Earlier submissions this builds on`): tightened from 5,464 chars to **2276 chars** (strictly `<= 2,300`), removing every stale phrase and superseded number while explicitly crediting Pantos & Perivolaropoulos (`2602.12238` Fig. 2 / Sec. 5.2)'s own illustrative/uncorrelated caveats, DES Y6 (`2601.14559`), Stölzner et al. (`2503.19442`), and issue `#11495`.
  3. **Complete stale-term elimination audit:** Removed the last residual mentions of `R_phys` (formerly in a historical parenthetical in `## Derivation` Sec. 2), `harmonized` (formerly in a comment in `verify.py` and Revision 1 summary in `## Comparison`), and `overturn` (formerly in `## Comparison`), so `SOLUTION.md` and `verify.py` contain **zero** occurrences of `harmoniz*`, `R_phys`, `physically derived`, `overturn*`, `eliminate any coherent`, or `no coherent discrepancy persists`.
  4. **Clean `## Claim` & verbatim arXiv `## Sources`:** Removed markdown backticks from `## Claim` (`improvement of the published record`), queried the official arXiv API for all 44 cited papers, and replaced every paraphrased title in `## Sources` with its exact verbatim arXiv title (fixing `arXiv:2509.03582`, `arXiv:2601.16165`, and all other entries, with primary sources ordered first).
  5. **Expanded `verify.py` printout:** Added explicit `Diag` rows alongside `R_mod` for matched subsets `T3` (`0.7903±0.0136` diag, `0.7874±0.0157` `R_model`) and `N2` (`0.8068±0.0111` diag, `0.8064±0.0122` `R_model`), matching Table 4 in `SOLUTION.md` line-for-line.

---

## Request 2: Replace Stale `PC-000119/README.md` and Point Issue #11495 to the New Pinned Commit

> *"Please also update or remove PC-000119/README.md and point the issue to the new commit, because it is still the earlier write-up and states that no coherent discrepancy persists, calls the covariance matrix R_phys physically derived, calls the combination harmonized and says it overturns the Pantos and Perivolaropoulos results, all of which SOLUTION.md has withdrawn."*

- **Audit of pinned commit `8dde17012caa795e9907b72f9722a1b3fca47a7e`:** Confirmed that `PC-000119/README.md` (75,154 bytes) at that commit was indeed the unrevised Revision 0 write-up containing *"No coherent low-$S_8$ discrepancy persists"*, *"physically derived generalized least-squares (GLS) covariance matrix $\mathbf{R}_{\rm phys}$"*, *"Fixed-$\sum m_\nu = 0.06\,\mathrm{eV}$ harmonized cosmic shear"*, and *"audit and overturn"*.
- **Required repository synchronization steps on publish:**
  1. **Replace `PC-000119/README.md` verbatim** with the revised `submission/SOLUTION.md` (or remove `PC-000119/README.md` if only `submission/SOLUTION.md` is retained—replacing `PC-000119/README.md` with an exact byte-for-byte copy of `submission/SOLUTION.md` guarantees zero divergence between top-level README and `submission/SOLUTION.md`).
  2. **Regenerate `PC-000119/verify_output.txt`** by running `python3 -B -W error submission/verify.py > verify_output.txt` (verified clean, exit code `0`, zero warnings).
  3. **Commit and push** the updated `PC-000119/` directory (`README.md`, `submission/SOLUTION.md`, `submission/verify.py`, `submission/CHANGES.md`, `verify_output.txt`) to obtain a **new pinned commit SHA**.
  4. **Update Issue `#11495`** using the exact synchronized fields in the section below, update `### Materials` to point to `https://github.com/TianyuCodings/physics-commons-solutions/tree/<NEW_COMMIT_SHA>/PC-000119`, update `### Sources used` from the revised `## Sources`, and then comment `/recheck`.

---

## GitHub Issue & README.md Synchronization

Below are the exact ready-to-paste fields for Issue `#11495`, copied verbatim from `submission/SOLUTION.md` and strictly within all truncation limits:

### Revised Issue Title

```text
[PC-119] Solution: Conditional S₈ Discrepancy Assessment: Stage-III Weak Lensing Envelopes (0.790–0.808, σ = 0.008–0.016) Give 1.7–2.9σ vs. Primary CMB and 0.4–1.9σ vs. BAO-Anchored/PR4 CMB
```

### Revised `### Claim`

```text
improvement of the published record
```

### Revised `### Which open part does this address?` (1340 chars, `<= 1,350`)

```markdown
The problem asks whether a coherent low-$S_8$ discrepancy persists across weak lensing and galaxy clustering relative to CMB $\Lambda$CDM once calibration, intrinsic alignments (IA), and nonlinear matter modelling are accounted for, and what drives any remaining offset. Three synthesis gaps remain open:

1. **Stage-III significance, modelling heterogeneity, and covariance:** DES Y6 (`2602.10065` Sec. VI.2.3; `2601.14559` Sec. VIII) and Pantos & Perivolaropoulos (`2602.12238` Sec. 5.2, explicitly noting its annual averages are illustrative and uncorrelated) leave open a non-duplicated 5-survey combination tracking IA (NLA vs. TATT) and $\sum m_\nu$ differences over an explicit correlation envelope.
2. **2D $\Omega_m$-leverage and baryonic separation:** No synthesis decomposes 2025–2026 1D $S_8$ offsets into conditional growth vs. $\Omega_m$ leverage, nor projects kSZ+X-ray feedback (`2407.07152`, `2410.19905`, `2512.02954`) via physical Limber kernels across unanchored CMB, BAO-anchored $\Lambda$CDM, and $w_0 w_a$CDM.
3. **Multi-epoch Bayesian selection:** Stölzner et al. (`2503.19442` Sec. 1) restate the origin of $S_8$ offsets as open; we test scatter, nonlinear suppression, $\Omega_{\rm DE}(z)$ evolution, and cluster outliers ($z\in[0.3,1100]$), preserving Stage-IV forks (IA/$m_\nu$, $\Omega_m$/$w_0 w_a$CDM, eRASS1).
```

### Revised `### Earlier submissions this builds on` (2276 chars, `<= 2,300`)

```markdown
- **Earlier Physics Commons submissions (`#11495`):** One prior `[PC-119]` issue exists (`#11495`, `needs-changes`, 2026-12-28; Rev. 1 2026-12-29). This revision aligns the title, summary fields, and repository write-up with the conditional analysis: tracking IA/$\sum m_\nu$ heterogeneity across C1 NLA, C2 TATT, and IA-matched subsets (`T4a`, `T3`, `N2`); treating `R_model` as an assumed correlation benchmark inside a 5,029-matrix PD envelope; and reporting both unanchored primary-CMB (1.7–2.9σ) and BAO-anchored/PR4/unlensed CMB (0.42–1.89σ) ranges.
- **vs. Abdalla et al. (`2203.06142`):** Framed a 2–3σ discrepancy from KiDS-1000 (`0.759`), DES Y3 (`0.776`), and *Planck* PR3 (`0.834`). Post-2025 photo-$z$ recalibrations (KiDS-Legacy `+0.054`, HSC+DESI `+0.035–0.046`), DES Y6 (`0.789–0.807`), *Planck* PR4 (`0.819`), unlensed CMB (`0.822/0.795`), and DESI DR2 $\Omega_m$ anchoring (`0.8136`) narrow offsets to 0.42–1.89σ vs. BAO-anchored/PR4/unlensed CMB across 7 regimes ($p=0.541$–$0.657$), while 1.7–2.9σ persists vs. unanchored `CMB_SPA`.
- **vs. Stölzner et al. (`2503.19442`) and DES Y6 (`2601.14559`, `2602.10065`):** Reported pairwise tensions (DES Y6 3×2pt: 2.6σ 1D / 2.2σ 2D vs. primary CMB) and left multi-survey significance open. We add correlation-bounded 5-survey and IA-matched GLS envelopes ($I^2=0\%$), universal `CMB_SPA` ridge intersection at DESI DR2 $\Omega_m$, and explain `2601.14559` Sec. VII.3's $\Omega_m$ pull via $\alpha^*_{\rm WL}>\alpha^*_{\rm CMB}$.
- **vs. Pantos & Perivolaropoulos (`2602.12238`):** Already caveats its annual averages as illustrative and uncorrelated (Fig. 2, Sec. 5.2). Replacing 5 correlated DES rows in its 2026 mean (`0.7865±0.0066`, 3.4σ) with 5 non-duplicated surveys yields 1.60–2.27σ (CS) or 2.35–2.81σ (3×2pt+4CS) over the PD envelope; DES Y6 vs. KiDS-Legacy pairwise shifts are 0.24–1.21σ ($p=0.226$–$0.814$).
- **vs. baryonic/cluster studies (`2407.07152`, `2410.19905`, `2512.02954`, `2402.08458`, `2410.22397`):** kSZ+eROSITA feedback (10±2%) via physical Limber kernels absorbs the ~1% BAO-anchored $\Lambda$CDM offset ($|\delta_{\rm lin}|\le 0.81\sigma$) but not unanchored CMB or $w_0 w_a$CDM; 8-probe Bayesian selection isolates eRASS1 counts (`+4.22–4.55σ`, `+3.33σ` above eRASS1 X-ray $C_\ell$).
```

### Revised `### Result` (3184 chars, `<= 3,200`)

```markdown
Whether a low-$S_8$ discrepancy persists in flat $\Lambda$CDM is **conditional on both the CMB reference and LSS data product** (including IA and $\sum m_\nu$ modelling). Synthesizing 2023–Dec 2026 probes yields four results:

1. **Stage-III WL consistency, heterogeneity & conditional tensions:** Published tables across five non-duplicated Stage-III surveys ($>14{,}000\,\mathrm{deg}^2$: DES Y6, DECADE NGC/SGC, KiDS-Legacy, HSC Y3+DESI) remain **model-heterogeneous** in IA and $\sum m_\nu$ ($\Delta S_8\approx 0.005$–$0.015$). Over a 5,029-matrix PD correlation envelope (diagonal $\rho=0$, sky overlap, assumed `R_model`, high-IA `R_hiIA`, random PD $\rho_{ij}\le 0.55$), all five surveys agree ($I^2=0\%$, $p\in[0.406,0.951]$; DES Y6 vs. KiDS-Legacy 0.24–1.21σ):
   - **C1** (5-surv CS, DES fix-$m_\nu$ NLA `0.803±0.014`, mixed IA/$m_\nu$): `0.8012–0.8077`, σ `0.0088–0.0132` (`R_model`: `0.8053±0.0112`).
   - **C2** (5-surv CS, DES fix-$m_\nu$ TATT `0.789±0.017`, 4/5 TATT, mixed $m_\nu$): `0.7957–0.8036`, σ `0.0094–0.0147` (`0.8008±0.0122`).
   - **Matched subsets:** **T4a** (all-TATT 4-surv) `0.7902–0.7985`, σ `0.0110–0.0155` (`0.7964±0.0132`); **T3** (all-TATT, var-$m_\nu$, 0-ovlp DECam) `0.7874±0.0157` (`0.7903±0.0136` diag); **N2** (fix-$m_\nu$ NLA DES+KiDS) `0.8064±0.0122` (`0.8068±0.0111` diag).
   - **E1** (DES Y6 3×2pt TATT + 4 CS): `0.7897–0.7988`, σ `0.0082–0.0118` (`0.7962±0.0103`).
   - **Conditional tensions:** vs. unanchored `CMB_SPA` (`0.838±0.013`): **1.68–2.87σ** (C1 1.68–2.10σ, C2 1.83–2.33σ, T4a 2.01–2.58σ, E1 2.41–2.87σ; matching DES Y6 3×2pt's published 2.6σ 1D / 2.2σ 2D shift); vs. *Planck* PR3+L: 1.35–2.51σ; vs. BAO-anchored `CMB_SPA+κ_GPA+DESI DR2` (`0.8136±0.0067`), *Planck* PR4 (`0.819±0.014`), or unlensed CMB (`0.822±0.018`): **0.42–1.89σ** (C1 0.42–0.97σ, C2 0.66–1.24σ, E1 1.17–1.89σ).

2. **2D $\Omega_m$-leverage & ridge convergence:** Opposite slopes—fixed-$m_\nu$ `CMB_SPA` ($\alpha^*=-0.207$, leverage `+0.71`) vs. WL ($\alpha^*=+0.56$–$0.62$)—place all 12 quality-gated non-eROSITA intersections in $\Omega_m^{\rm int}\in[0.291,0.306]$, matching DESI DR2 BAO (`0.2975±0.0086`) and cutting growth tension to $|Z_{\rm cond}(0.2975)|\le 1.12\sigma$ (vs. `+2.31–4.25σ` at $\Omega_m=0.3157$).

3. **Dark-energy fork & 8-probe Bayesian selection:** Flat $w_0 w_a$CDM (`DESI+CMB+SNe`, `S8=0.831–0.836`) re-opens 1.78–3.24σ WL tension. Across 8 probes ($z\in[0.3,1100]$), eROSITA eRASS1 counts (`0.86±0.01`) are a `+4.22` to `+4.55σ` outlier (`+3.33σ` above eRASS1 X-ray $C_\ell$; `ln B_40∈[+6.78,+8.06]`, `ln B_41∈[+3.26,+3.58]`, look-elsewhere `ln B_4any,0∈[+4.70,+5.98]`); excluding them, 7 regimes fit `0.8060–0.8087 ± 0.0062–0.0069` ($p=0.541$–$0.657$, all `ln B_i0<0`; Sensitivity $\Omega_{\rm DE}(z)$ hint `[+1.56,+1.86]`).

4. **Physical $P_{\rm NL}(k,z)$ baryonic vs. linear-growth bounds:** Limber Fisher slopes (`α_CS,cut=0.1372`, 11.1× CMBL, 13.4× RSD) with kSZ+eROSITA feedback (`s_1=10±2%`) leave `-0.18` to `-1.10σ` vs. BAO-anchored $\Lambda$CDM (joint `δ_lin∈[-1.07,+0.01]%±1.3%`, 95% CL `<2.5–3.7%`), but not vs. unanchored `CMB_SPA` (`-1.55` to `-2.28σ`, `δ_lin∈[-3.7,-3.0]%`) or $w_0 w_a$CDM (`-1.65` to `-2.54σ`).
```

### Repository & Commit Actions Checklist

- [ ] Copy `submission/SOLUTION.md` verbatim over `PC-000119/README.md` (eliminating all withdrawn Revision 0 claims).
- [ ] Copy `submission/verify.py`, `submission/SOLUTION.md`, and `submission/CHANGES.md` into `PC-000119/submission/`.
- [ ] Regenerate `PC-000119/verify_output.txt` via `python3 -B -W error submission/verify.py > PC-000119/verify_output.txt`.
- [ ] Update Issue `#11495` Title, `### Which open part does this address?`, `### Earlier submissions this builds on`, `### Result`, `### Claim`, `### Sources used`, and `### Materials` (pointing to the new pinned commit SHA).
- [ ] Comment `/recheck` on Issue `#11495`.

---

## Continuity Note (Revision Round 1 Substantive Changes Retained)

All substantive scientific revisions from Revision Round 1 (`pc-intake:revision-1`, 2026-12-28) remain intact and fully reproduced by `verify.py`:
- **Modelling audit & matched subsets (Table 3, Table 4):** Explicit IA and $\sum m_\nu$ audit across all five Stage-III surveys; side-by-side reporting of `C1` (DES Y6 fixed-$m_\nu$ NLA), `C2` (DES Y6 fixed-$m_\nu$ TATT `0.789±0.017`, giving `0.8008±0.0122`, `+2.09σ` vs. `CMB_SPA` under `R_model`), `E1` (DES Y6 $3\times 2\mathrm{pt}$+4CS), and strictly IA-matched subsets (`T4a`, `T4b`, `T3`, `N2`, `N3c`), propagated through Pillars II-B, III, and IV.
- **Assumed structured correlation benchmark & 5,029-matrix PD envelope (Table 5):** Reclassification of the 5-component correlation matrix as explicitly assumed `R_model`, separation of directly sourced footprint/density parameters from single-survey nuisance diagnostics and assumed correlation inputs, addition of high-IA `R_hiIA`, and reporting of every headline uncertainty and tension as a range across 5,029 valid PD correlation matrices (`ρ = 0` to `ρ_ij <= 0.55`).
- **Conditional CMB conclusion & constructive framing of `2602.12238`:** Joint headline reporting of both unanchored primary CMB (`1.68–2.87σ`, matching DES Y6 $3\times 2\mathrm{pt}$'s published `2.6σ` 1D / `2.2σ` 2D shift) and BAO-anchored/PR4/unlensed CMB (`0.42–1.89σ`), inclusion of unanchored `CMB_SPA` in Pillar IV's joint $(\delta_{\rm lin}, s_1)$ separation table, and explicit credit to Pantos & Perivolaropoulos's own Fig. 2 / Sec. 5.2 caveats.
