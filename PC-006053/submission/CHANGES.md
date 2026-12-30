# Revision Summary for PC-006053 (GitHub Issue #11412 — Revision Round 2)

This Round 2 revision directly addresses both points in the `pc-intake:revision-2` review on GitHub Issue `#11412`: it supplies a complete, ready-to-drop-in replacement **`README.md`** (superseding the stale pre-revision `PC-006053/README.md` at pinned commit `b59bdc949818dd6220e33925561f7d1ec94caeb3`), re-audits and verifies `SOLUTION.md`, `verify.py`, `cf4_compact_catalog.npz`, and `DATA_PROVENANCE.json` offline, and supplies exact, untruncated replacement text for **Issue `#11412`'s Title** and every stale or truncated Issue metadata field (`### Which open part does this address?`, `### Result`, `### Materials`, `### Sources used`, and `### Notes`).

---

## Round 2 Reviewer Requests (Verbatim)

> 1. Please update PC-006053/README.md, which still has the pre-revision text (your CHANGES.md describes the replacement, but it has not been applied): cite the published Nusser & Tully paper (AJ 172, 333, doi:10.3847/1538-3881/aeb880) with its Section 6.3 test and compare your numbers with it, remove the statements that yours is the first such propagation or resolves a gap they left open, and remove the claim that Whitford et al. (2023), Section 4.3.3, considered only 0.017 mag and overlooked a 2.8 times larger uncertainty (their offset is 0.017 in log10 distance ratio, about 0.085 mag, as your updated SOLUTION.md says).
> 2. Please also change the issue title, which still leads with the 3.4σ to 1.9σ shell result, so that it leads with what you add beyond Nusser & Tully Section 6.3, for example with the Minimum Variance title already proposed in your CHANGES.md.

---

## Response to Reviewer Point 1: Complete Replacement of Stale `PC-006053/README.md`

We fetched the live `PC-006053/README.md` at pinned commit `b59bdc949818dd6220e33925561f7d1ec94caeb3` (`TianyuCodings/physics-commons-solutions`) and confirmed that Round 1's updates had only been placed in `PC-006053/submission/SOLUTION.md` while top-level `PC-006053/README.md` still contained the pre-revision text. We have now created the complete revised **`README.md`** in this submission directory so it directly replaces top-level `PC-006053/README.md` (mirroring `submission/SOLUTION.md` with updated `## Reproduce` and `## Provenance` sections and an explicit top revision banner).

### Exact Stale Claims Removed from `PC-006053/README.md` (Old vs. New)

| Stale location in `PC-006053/README.md` (`b59bdc94...`) | Removed pre-revision text | Replacement in revised `README.md` |
|---|---|---|
| **Line 1 (Title)** | `# PC-6053: Origin of the excess galaxy peculiar-velocity bulk flow at 150-200 h^-1 Mpc in CosmicFlows-4` | `# PC-6053: Multi-survey zero-point-invariant MV estimator and calibration covariance on CosmicFlows-4` + top revision banner linking `submission/SOLUTION.md` and `Nusser & Tully (2026, AJ 172, 333, Sec. 6.3, doi:10.3847/1538-3881/aeb880)`. |
| **Lines 5–15 (`## Result`)** | Overstated *"does not survive"* and led with 6-shell `3.38σ -> 1.91σ` citing only `arXiv:2608.14265` (`Eq. 14`, `Eq. 19 & Table 7`, `275±43`, `628±82`), with zero mention of *AJ* 172, 333 Sec. 6.3; quoted `<2.5 km/s` noise cost and omitted Multi-ZP window-projection & monopole/$H_0$ caveats. | Leads with **Multi-ZP MV & 4-survey jackknife** (`436.6 -> 341.1 km/s`; spread `122.0 -> 36.9 km/s`, `3.30×` tighter; exact `2.56 km/s` 1D noise cost) and **8-class calibration covariance on Watkins et al. (2023) MV**, then benchmarks directly against **Nusser & Tully (*AJ* 172, 333, Sec. 6.3)**; explicitly states the surviving `~334–341 km/s` flow (`2.6–3.1σ` before W3.78 or Shapley+Vela subtraction), window-projection caveat, and monopole/$H_0$ degeneracy. |
| **Line 25 (`## Which open part`, item 1)** | *"Both Watkins et al. (2023, 2026) and Nusser & Tully (2026) omit cross-catalog calibration tying covariance (Nusser & Tully explicitly note 'without cross-catalog calibration covariance'), while Whitford et al. (2023, Sec. 4.3.3) benchmarked only against Tully et al. (2023) Fig. 16's $\sigma=0.017\ \mathrm{mag}$ inter-method uncertainty and overlooked Fig. 7's $2.8\times$ larger intra-FP $\sigma(\Delta\mu_{\rm 6dFGS}-\Delta\mu_{\rm SDSS})=0.048\ \mathrm{mag}$ tying uncertainty. We compute the first linear propagation..."* | Removed completely. Acknowledges **Nusser & Tully (*AJ* 172, 333, Sec. 6.3)**'s shared 2% 6dFGS covariance and **Whitford et al. (2023, Sec. 4.3.3)**'s deterministic $\sigma_\eta = \pm 0.017$ in $\log_{10}$ distance ratio ($\approx \pm 0.085\ \mathrm{mag}$, $5\times$ Tully et al. Fig. 16's $0.017\ \mathrm{mag}$ and $1.77\times$ *larger* than Fig. 7's $0.048\ \mathrm{mag}$); leads with the 4 specific open parts addressed (Multi-ZP MV + jackknife, MV calibration covariance, 8-class hierarchical extension & overlap audit, linear-gravity / matter bounds). |
| **Line 26 (`## Which open part`, item 2)** | Claimed *"first Multi-Survey Zero-Point-Invariant MV estimator"*. | Removed priority claim; states directly what Multi-ZP MV and the 4-survey jackknife add beyond Nusser & Tully Sec. 8.2 and Watkins et al. (2023, 2026). |
| **Lines 46–85 (`## Derivation`)** | Omitted *AJ* 172, 333 Eqs. (A8) & (A14) comparison, Whitford `0.085 mag` convention & Multi-ZP invariance check, window-projection caveat, and monopole/$H_0$ degeneracy; cited unverified internal filenames `mcmc_fp_221122.png` / `mcmc_Groups_221029.png`. | Shows *AJ* Eq. (A14) as the 1-parameter special case of $\mathbf{C}_{\rm cal}$, states Whitford's exact $\sigma_{\Delta\mu} = 5\sigma_\eta = 0.085\ \mathrm{mag}$ relation, includes `<1e-8 km/s` Multi-ZP invariance verification, documents the window-projection and monopole/$H_0$ caveats, removes internal filenames, and provides the explicit spherical-Bessel derivation of $W_{\rm int}=j_2(kR)$ and $W_{\rm ext}=j_0(kR)$. |
| **Lines 90–146 (`## Verification`)** | Led with 6-shell table (missing *AJ* Sec. 6.3 2% benchmark and *AJ* rounded vector); MV table omitted `+NT26 2%` column, Watkins+2023 published joint 6-dof row, and Whitford `0.085 mag` shifts; cited stale `Hollinger et al. Table 1`. | **Table 1** now leads with Full 38,004-Group MV + 4-Survey Jackknife (including `+NT26 2%`, Watkins+2023 published joint 6-dof, and Whitford `0.085 mag` responses); **Table 2** compares directly side-by-side against **NT26 AJ Sec. 6.3 Published (2% 6dF)**, our 2% 6dF-only, our 6dF-only (`0.048 mag`), and full 8-class RelCal; **Table 3** cites **Hollinger et al. (2026) Table 2 & Eq. 2**. |
| **Lines 151–164 (`## Sources`)** | Cited only `arXiv:2608.14265` for Nusser & Tully (missing *AJ* 172, 333); cited Hollinger Table 1; omitted Peery et al. (2018) and Eisenstein & Hu (1998). | Lists **Nusser & Tully (2026), *AJ* 172, 333 (19 Nov 2026), `doi:10.3847/1538-3881/aeb880`** as Source #1 (noting `arXiv:2608.14265` as earlier preprint lacking Sec. 6.3), updates Hollinger Table 2 & Eq. 2, and includes all 16 verified references with DOIs. |
| **Line 171 (`## Comparison with known results`)** | *"Nusser & Tully (2026, `2608.14265`): ... We directly resolve the cross-catalog calibration gap they explicitly left open (Abstract & Sec. 8.1)"*. | Removed completely. Explicitly credits Nusser & Tully (*AJ* 172, 333, Sec. 6.3 & Eq. A14) for their 2% 6dFGS test (`120–160`: `2.1σ/1.9σ`; 6-shell: `1.2σ/1.1σ`), compares our reproduction (`2.10σ/1.90σ` and `1.28σ/1.18σ`) and 8-class extension (`1.94σ/1.66σ` and `1.19σ/1.05σ`), and highlights our MV additions. |
| **Line 172 (`## Comparison with known results`)** | *"Whitford, Howlett & Davis (2023, `2306.11269`): ... and correct the calibration benchmark in their Sec. 4.3.3 by propagating Tully et al. (2023) Fig. 7's $\sigma_{\Delta\mu}=0.048\ \mathrm{mag}$ ($\sigma_\eta=0.0096$) rather than only Fig. 16's $0.017\ \mathrm{mag}$ ($\sigma_\eta=0.0034$)."* | Removed completely. Accurately states that Whitford et al. Sec. 4.3.3 tested $\sigma_\eta = \pm 0.017$ in $\log_{10}$ distance ratio ($\approx \pm 0.085\ \mathrm{mag}$, $5\times$ Tully et al. Fig. 16's $0.017\ \mathrm{mag}$ and $1.77\times$ *larger* than Fig. 7's $0.048\ \mathrm{mag}$), and clarifies our quantitative CF4 data additions beyond Sec. 4.3.3. |

### Side-by-Side Comparison Summary vs. Nusser & Tully (*AJ* 172, 333, Sec. 6.3)

| Quantity / Shell ($h^{-1}\mathrm{Mpc}$) | Baseline ($p_V / p_{m+V}$) | **NT26 AJ Sec. 6.3 Published (2% 6dF)** | Our 2% 6dF-only (`0.0434 mag`) | Our 6dF-only (`0.048 mag`) | **Our Full 8-Class RelCal (`0.048 mag`)** |
|---|---|---|---|---|---|
| `90–120` (reconstructed, $\delta\mu_S=-0.035$) | `3.34σ / 3.28σ` | `2.6σ / 2.4σ` (from `3.1 / 3.1σ`) | `2.78σ / 2.54σ` | `2.69σ / 2.43σ` | `2.70σ / 2.42σ` |
| `120–160` (reconstructed, $\delta\mu_S=-0.035$) | `3.43σ / 3.86σ` | **`2.1σ / 1.9σ`** (from `3.4 / 3.9σ`) | **`2.10σ / 1.90σ`** | `1.94σ / 1.72σ` | **`1.94σ / 1.66σ`** |
| `120–160` (direct on NT26 AJ Eq. 26/Tab. 8 vector) | `3.40σ / 3.86σ` | **`2.1σ / 1.9σ`** | **`2.08σ / 1.90σ`** | `1.93σ / 1.72σ` | **`1.93σ / 1.66σ`** |
| `120–160` (direct on NT26 arXiv v1 vector) | `3.38σ / 3.87σ` | — | `2.06σ / 1.90σ` | `1.91σ / 1.72σ` | `1.91σ / 1.65σ` |
| All 6 shells (`40–300`, $\delta\mu_S=-0.035$) | `2.47σ / 2.51σ` | **`1.2σ / 1.1σ`** (from `2.3 / 2.4σ`) | **`1.28σ / 1.18σ`** | `1.18σ / 1.09σ` | **`1.19σ / 1.05σ`** |
| Watkins+ 2023 Pub MV ($R=150$, $\chi^2_3$) | `16.02 (3.26σ)` | *(not in NT26)* | `12.81 (2.80σ)` | `12.30 (2.73σ)` | **`12.24 (2.72σ)`** [`2.52σ` w/ W3.78] |
| Watkins+ 2023 Pub MV ($R=200$, $\chi^2_3$) | `23.55 (4.17σ)` | *(not in NT26)* | `16.02 (3.26σ)` | `15.07 (3.13σ)` | **`14.86 (3.10σ)`** [`2.77σ` w/ W3.78] |
| Watkins+ 2023 Pub MV Joint 6-dof $(150,200)$ | `31.91 (4.30σ)` | *(not in NT26)* | `17.43 (2.66σ)` | — | **`15.79 (2.43σ)`** [`2.00σ` w/ W3.78] |

---

## Response to Reviewer Point 2 & Full Audit of `SOLUTION.md`, `verify.py`, and Issue `#11412`

### Audit of `SOLUTION.md`, `verify.py`, `cf4_compact_catalog.npz`, and `DATA_PROVENANCE.json`
- Re-opened and directly verified all 16 primary literature references (including IOPscience HTML for Nusser & Tully *AJ* 172, 333 `doi:10.3847/1538-3881/aeb880`, high-resolution ApJ Figs. 7 & 16 of Tully et al. 2023, Whitford et al. 2023 Sec. 4.3.3 & Table 2, Watkins et al. 2023 / CosmoVerse Table 3, Watkins et al. 2026, and Hollinger et al. 2026 Table 2).
- Audited `SOLUTION.md` and `README.md` line-by-line (including Round-3 adversarial verification): confirmed zero stale priority or Whitford claims, verified exact spherical-Bessel proof of $W_{\rm int}(kR) = j_2(kR)$ and $W_{\rm ext}(kR) = j_0(kR)$ in Derivation §5, verified `verify.py` Eqs. (A6)/(A8)/(A14) against IOPscience *AJ* 172, 333 and Tully et al. Figs. 7 & 16 corner plots, tightened three subtle precision statements (`160–200` bin-count match `<= 0.2%` $\to$ `<= 0.24%` against *AJ* Table 1's `6,347` vs. `6,362`; 7-class $p_{m+V}$ shift qualified for `120–160`/6-shell `<= 0.06σ` vs. `0.12–0.25σ` monopole shifts in SDSS-dominated `160–300`; `< 10^-11` [max `8.2e-12`] for J-constraint residuals and explicit `ω_s >= 0.5` majority-weight LOO drop qualifier), removed unverified internal arXiv-tarball filenames (`mcmc_fp_221122.png` / `mcmc_Groups_221029.png`), added the verified `+6dF-only (0.048 mag)` column to Table 2, and updated journal/DOI metadata (Watkins, Clark & Feldman 2026 *Open J. Astrophys.* **9**, CosmoVerse DOI).
- Updated `verify.py` (Module 3 per-bin output) to print `+6dF(0.048)` alongside `NT26-6.3(2%)` and `+RelCal` so every single cell of Tables 1–3 and the side-by-side comparison table is printed verbatim.
- Executed `cd /tmp && python3 -I -W error <submission-dir>/verify.py`: **exit code `0`, zero warnings, all assertions passed in `112.9 s`** (Python 3 stdlib, `numpy`, `scipy` only; zero network access; loads `cf4_compact_catalog.npz` and `DATA_PROVENANCE.json` via `Path(__file__).resolve().parent`).

---

## Issue & Repository Metadata Updates (Apply Before Posting `/recheck`)

Inspecting live GitHub Issue `#11412` revealed four metadata issues in addition to the stale `PC-006053/README.md`: (1) the **Issue Title** still had the pre-revision `Solution:` prefix and `3.4σ to 1.9σ` shell lead; (2) **`### Result`** was truncated mid-LaTeX at `$2.82\sigma\text{–}3.12\`; (3) **`### Sources used`** was pre-revision (missing *AJ* 172, 333) and truncated mid-URL at `[arXiv:2507.22236](https:/`; and (4) **`### Which open part does this address?`** and **`### Notes`** were outdated (referencing old Table 2 and pre-revision text). Below are exact, untruncated replacements ready to apply to Issue `#11412` and `TianyuCodings/physics-commons-solutions`:

### 1. Replacement Issue Title for GitHub Issue `#11412`

```text
[PC-6053] Partial result: Multi-survey zero-point-invariant MV estimator flattens the CF4 150–200 h⁻¹Mpc bulk flow (437→341 km/s) and cuts 4-survey jackknife spread 3.3× (122→37 km/s)
```

*(Replaces stale title: `[PC-6053] Solution: CF4's ±0.048 mag 6dFGS–SDSS tie uncertainty, propagated as covariance, cuts the 120–160 h⁻¹Mpc dipole tension from 3.4σ to 1.9σ`.)*

### 2. Replacement `### Which open part does this address?` for Issue `#11412`

> Building beyond the published shell-dipole shared 2% 6dFGS distance-scale test of Nusser & Tully (2026, *AJ* **172**, 333, Sec. 6.3, `doi:10.3847/1538-3881/aeb880`) and the mock relative-offset diagnostics of Whitford, Howlett & Davis (2023, Sec. 4.3.3), we address four open parts of PC-6053: (1) constructing a Multi-Survey Zero-Point-Invariant Minimum Variance (MV) bulk-flow estimator and full 4-survey leave-one-out jackknife on all 38,004 CF4 groups; (2) propagating the 8-class hierarchical Tully et al. (2023) Figs. 7 & 16 relative calibration covariance into the Watkins et al. (2023, 2026) MV estimator; (3) benchmarking Nusser & Tully Sec. 6.3 against the full 8-class covariance on the 6-shell estimator plus a disjoint same-group overlap audit; and (4) testing linear gravitational-instability bounds ($W_{\rm TH} = j_2 + j_0$) and Shapley + Vela propagation through the MV weights. Still open: direct north–south overlap data for the realized 6dFGS–SDSS offset, mock validation of the Multi-ZP MV window, and mapping external mass beyond $200\,h^{-1}\mathrm{Mpc}$ for the remaining $\sim 334\text{–}341\ \mathrm{km\,s^{-1}}$ flow.

### 3. Replacement `### Result` for Issue `#11412` (Complete & Untruncated, < 3,000 chars)

> Extending the published shell-dipole shared 2% 6dFGS distance-scale test of Nusser & Tully (2026, *AJ* **172**, 333, Sec. 6.3, `doi:10.3847/1538-3881/aeb880`) to the **38,004-group Watkins et al. (2023) Minimum Variance (MV) bulk-flow estimator**, we find:
> - **Multi-Survey Zero-Point-Invariant MV & 4-survey jackknife:** Replacing Peery et al.'s single global $H_0$ constraint with four per-survey constraints ($\sum_n w_{i,n} f_n cz_n \omega_{n,s} = 0$ for SDSS, 6dFGS, TFR, Other) zeroes linear zero-point sensitivity for those blocks ($\mathbf{J}_{{\rm MZP},s} \equiv \mathbf{0}$, $<10^{-8}\ \mathrm{km\,s^{-1}}$ under the $\sigma_\eta = \pm 0.017 \approx \pm 0.085\ \mathrm{mag}$ offsets tested on mocks by Whitford et al. 2023, Sec. 4.3.3) at $2.56\ \mathrm{km\,s^{-1}}$ 1D noise cost at $R = 200$. On 38,004 CF4 groups, it flattens the $100 \to 150 \to 200\,h^{-1}\mathrm{Mpc}$ curve from `325.0 → 405.5 → 436.6 km/s` to **`299.7 → 336.2 → 341.1 km/s`**, giving $\chi^2_3(150) = 11.38\ (2.58\sigma)$ and $\chi^2_3(200) = 14.77\ (3.09\sigma)$ ($2.31\sigma / 2.56\sigma$ w/ Whitford $3.78\times$; joint 6-dof $(150,200)$ drops from $4.70\sigma \to 2.59\sigma$, or $1.78\sigma$ w/ W3.78), and cuts the 4-survey LOO jackknife spread at $R = 200$ by **$3.30\times$** (`122.0 → 36.9 km/s`, `321.0–357.9`).
> - **8-class calibration covariance on Watkins et al. (2023) MV:** Propagating $\mathbf{C}_{\rm cal} = \mathbf{J}\boldsymbol{\Sigma}_{\rm cal}\mathbf{J}^{\mathsf T}$ from Tully et al. (2023) Figs. 7 & 16 ($\sigma_{\rm 6dF} = 0.048\ \mathrm{mag} \equiv 2.21\%$) onto Watkins et al.'s published $395$ and $427\ \mathrm{km\,s^{-1}}$ vectors cuts $\chi^2_3(150)$ from `16.02 (3.26σ)` to **`12.24 (2.72σ)`** [`2.80σ` at NT26 2%; `2.52σ` w/ W3.78], $\chi^2_3(200)$ from `23.55 (4.17σ)` to **`14.86 (3.10σ)`** [`3.26σ` at 2%; `2.77σ` w/ W3.78], and joint 6-dof $(150,200)$ from `31.91 (4.30σ)` to **`15.79 (2.43σ)`** [`2.00σ` w/ W3.78].
> - **6-shell comparison with Nusser & Tully (*AJ* 172, 333, Sec. 6.3):** Reproducing their 2% (`0.0434 mag`) 6dFGS-only test gives `2.10σ / 1.90σ` at `120–160` (`2.08σ / 1.90σ` AJ rounded) and `1.28σ / 1.18σ` across 6 shells (vs. published `2.1σ / 1.9σ`, `1.2σ / 1.1σ`); extending to the full 8-class covariance gives `1.94σ / 1.66σ` (`1.93σ / 1.66σ` AJ) and `1.19σ / 1.05σ`.
> - **Linear growth & caveats:** Via $W_{\rm TH}(kR) = j_2(kR) + j_0(kR)$, external-only linear $\Lambda$CDM cannot explain an uncalibrated $427\ \mathrm{km\,s^{-1}}$ flow ($5.89\sigma$), while subtracting fiducial optical/redshift Shapley + Vela leaves Multi-ZP residuals at $1.26\sigma / 1.87\sigma$ ($R = 150/200$, mass-dependent). **Not shown:** that the flow vanishes (a calibration-invariant $\sim 334\text{–}341\ \mathrm{km\,s^{-1}}$ flow at $2.6\text{–}3.1\sigma$ remains before W3.78 or supercluster subtraction), that the realized 6dFGS–SDSS offset equals the shell free-fit pull (`−0.134 ± 0.030 mag`), or that Multi-ZP MV's altered window is bias-free on asymmetric mocks.

### 4. Replacement `### Sources used` for Issue `#11412` (Complete & Untruncated)

> All 16 sources below were opened and verified directly:
> 1. **Nusser & Tully (2026)**, *AJ* **172**, 333 (19 Nov 2026; Secs. 5, 6.3, 7, 8, App. A Eqs. A8 & A14) — [doi:10.3847/1538-3881/aeb880](https://doi.org/10.3847/1538-3881/aeb880); earlier preprint (no Sec. 6.3): [arXiv:2608.14265](https://arxiv.org/abs/2608.14265).
> 2. **Watkins et al. (2023)**, *MNRAS* **524**, 1885 — [arXiv:2302.02028](https://arxiv.org/abs/2302.02028), `doi:10.1093/mnras/stad1984`.
> 3. **Whitford, Howlett & Davis (2023)**, *MNRAS* **526**, 3051 (Tables 2–3, Secs. 4.3.2, 4.3.3) — [arXiv:2306.11269](https://arxiv.org/abs/2306.11269), `doi:10.1093/mnras/stad2764`; CAMB `powerspectrum.csv`.
> 4. **Watkins, Clark & Feldman (2026)**, *Open J. Astrophys.* **9** (Sec. 7 & Fig. 9) — [arXiv:2512.03168](https://arxiv.org/abs/2512.03168), `doi:10.33232/001c.165870`.
> 5. **Di Valentino et al. (2025)**, CosmoVerse White Paper, *Phys. Dark Univ.* **49**, 101965 (Sec. 2.3.14 & Table 3) — [arXiv:2504.01669](https://arxiv.org/abs/2504.01669), `doi:10.1016/j.dark.2025.101965`.
> 6. **Tully et al. (2023)**, *ApJ* **944**, 94 (Secs. 4.3 & 10.1; Figs. 7 & 16; VizieR `J/ApJ/944/94`) — [arXiv:2209.11238](https://arxiv.org/abs/2209.11238), `doi:10.3847/1538-4357/ac94d8`.
> 7. **Hoffman et al. (2024)**, *MNRAS* **527**, 3788 — [arXiv:2311.01340](https://arxiv.org/abs/2311.01340), `doi:10.1093/mnras/stad3433`.
> 8. **Howlett et al. (2022)**, *MNRAS* **515**, 953 (`sdss_pv.dat`, Zenodo `6640513`) — [arXiv:2201.03112](https://arxiv.org/abs/2201.03112), `doi:10.1093/mnras/stac1681`.
> 9. **Springob et al. (2014)**, *MNRAS* **445**, 2677 (VizieR `J/MNRAS/445/2677`) — [arXiv:1409.6161](https://arxiv.org/abs/1409.6161), `doi:10.1093/mnras/stu1743`.
> 10. **Hollinger et al. (2026)**, CF4++ZOA (Table 2 & Eq. 2) — [arXiv:2603.09339](https://arxiv.org/abs/2603.09339).
> 11. **Courtois et al. (2025)**, *A&A* **701**, A187 — [arXiv:2502.01308](https://arxiv.org/abs/2502.01308), `doi:10.1051/0004-6361/202553677`.
> 12. **Duangchan et al. (2026)**, *A&A* **708**, A119 — [arXiv:2507.22236](https://arxiv.org/abs/2507.22236), `doi:10.1051/0004-6361/202556645`.
> 13. **Stiskalek, Desmond & Lavaux (2026)**, *MNRAS* — [arXiv:2509.14997](https://arxiv.org/abs/2509.14997), `doi:10.1093/mnras/staf2048`; **Stiskalek (2026)**, *MNRAS* — [arXiv:2509.20235](https://arxiv.org/abs/2509.20235), `doi:10.1093/mnras/stag1266`.
> 14. **Nusser (2026)**, 2MRS Bayesian Reconstruction — [arXiv:2606.08593](https://arxiv.org/abs/2606.08593).
> 15. **Peery, Watkins & Feldman (2018)**, *MNRAS* **481**, 1368 — [arXiv:1808.07772](https://arxiv.org/abs/1808.07772), `doi:10.1093/mnras/sty2332`.
> 16. **Eisenstein & Hu (1998)**, *ApJ* **496**, 605 — [arXiv:astro-ph/9709112](https://arxiv.org/abs/astro-ph/9709112), `doi:10.1086/305424`.

### 5. Replacement `### Notes` for Issue `#11412`

> **Points we would especially appreciate reviewers checking:**
> 1. $\sigma(\Delta\mu_{\rm 6dF}) = 0.048\ \mathrm{mag}$ is the $1\sigma$ width of the $\Delta\mu_{\rm 6dfgs} = -0.083 \pm 0.048$ posterior in Tully et al. (2023) Fig. 7 (intra-FP merge vs. SDSS). Sensitivity across $\{0.020, 0.030, 0.0434, 0.048\}\ \mathrm{mag}$ is reported in Table 2 (with $0.030\ \mathrm{mag}$ the `120–160` shell stays at $2.57\sigma$, and with $0.020\ \mathrm{mag}$ the 4-shell $p_V$ is $0.044$).
> 2. A free 1-parameter fit to all 24 shell moments prefers $\delta\mu_{\rm 6dF} = -0.134 \pm 0.030\ \mathrm{mag}$ (MAP $-0.097\ \mathrm{mag}$, $-2.0\sigma_{\rm prior}$), steeper than the disjoint-galaxy group overlaps in `verify.py` Module 1 (`6dFGS−TFR` $-0.028 \pm 0.028$, `6dFGS−SNIa` $-0.057 \pm 0.047\ \mathrm{mag}$).
> 3. Derivation §1 documents a sign inversion in VizieR `J/ApJ/944/94` SDSS `DMfp` ($\mathrm{corr} = -0.9975$ with $-5\eta_{\rm corr}$) and reconstructs post-May 2023 EDD moduli with $\delta\mu_S \in \{-0.035, -0.021, 0.000\}\ \mathrm{mag}$; `C_cal` reductions on published Watkins et al. (2023) and Nusser & Tully (2026) vectors do not depend on $\delta\mu_S$, and Multi-ZP MV is algebraically invariant to uniform $\delta\mu_S$ shifts.
> 4. Multi-ZP MV (per-survey constraints $\sum_n w_{i,n} f_n cz_n \omega_{n,s} = 0$, Table 1) preserves unbiased recovery of uniform flows but alters the effective spatial window by nulling any real physical outflow proportional to a single survey's radial monopole; selection-matched mock validation remains an open step.
> 5. In Table 3, gravitational convergence in `120–160` gives negative shell monopole ($m = -41$ to $-68\ \mathrm{km\,s^{-1}}$), opposite to CF4's localized positive peak ($\widehat{m} = +270 \pm 40\ \mathrm{km\,s^{-1}}$ in *AJ* Eq. 26), though absolute shell monopoles are degenerate with $H_0$ and global zero-point. The Shapley + Vela residual ($1.26\sigma / 1.87\sigma$) depends on the adopted supercluster masses and is kept secondary to the MV and calibration-covariance claims.
>
> `submission/verify.py` reproduces every number in `submission/SOLUTION.md`, `README.md`, and `submission/CHANGES.md` offline (`python3 -I -W error submission/verify.py`, stdlib + `numpy` + `scipy` only, `112.9 s`); its captured output is `verify_output.txt`.

### 6. Repository Sync & Pre-`/recheck` Checklist for `TianyuCodings/physics-commons-solutions`

Before commenting `/recheck` on Issue `#11412`, the repository publisher must:
1. **Overwrite top-level `PC-006053/README.md`** with this submission's `README.md` (NOT only inside `PC-006053/submission/`).
2. Sync `PC-006053/submission/` with `SOLUTION.md`, `CHANGES.md`, `verify.py`, `cf4_compact_catalog.npz`, and `DATA_PROVENANCE.json` (and optionally copy `README.md` or leave it at `PC-006053/README.md`), and refresh `PC-006053/verify_output.txt` from `python3 -I -W error PC-006053/submission/verify.py`.
3. Commit and push to `TianyuCodings/physics-commons-solutions`, then update Issue `#11412`:
   - **Title** -> Replacement Title in §1 above.
   - **`### Materials`** -> New pinned commit URL `https://github.com/TianyuCodings/physics-commons-solutions/tree/<NEW_COMMIT_SHA>/PC-006053`.
   - **`### Which open part does this address?`**, **`### Result`**, **`### Sources used`**, and **`### Notes`** -> Untruncated replacements in §§2–5 above.
4. Confirm on the live GitHub URLs that (a) `PC-006053/README.md` at `<NEW_COMMIT_SHA>` cites Nusser & Tully (*AJ* 172, 333, `doi:10.3847/1538-3881/aeb880`) Sec. 6.3 and has zero stale priority or Whitford `0.017 mag / 2.8×` claims, and (b) Issue `#11412`'s title leads with the Multi-ZP MV result, then post `/recheck`.
