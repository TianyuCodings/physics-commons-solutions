# Summary of Changes Addressing Reviewer Requests on Issue #11924 (PC-004226)

Every numbered reviewer request on issue `#11924` has been addressed by rebuilding the entire PSP data-reduction pipeline from primary NASA Level-2/3 CDF files, diagnosing and fixing the root numerical/data-reduction bugs in `#11924`, regenerating all reduced products and cryptographic manifests, and revising `SOLUTION.md` and `verify.py` so every claim matches verified outputs.

---

## Reviewer Request 1: Bundle raw-data-to-JSON reduction code and `raw_manifest_sha256.json`

**What changed:**
- Added [`reduce_psp_cdf.py`](reduce_psp_cdf.py) (pure Python 3 stdlib + `numpy` + `scipy` with an embedded pure-Python NASA CDF v3 reader, zero third-party CDF libraries) that downloads (with `--download`) or verifies all **114 official NASA PSP Level-2/3 CDF files (`34.31 GB`)** from UC Berkeley SSL FIELDS and Harvard CfA SWEAP archives and reproduces `pc4226_psp_reduced_e8_e25.json` (`3.82 MB`, SHA-256 `8ef2234416491e1730b9bd9e79f45278902f02c14cb5124fb0c73441a99600f8`) and `pc4226_data_provenance.json` end-to-end.
- Added [`raw_manifest_sha256.json`](raw_manifest_sha256.json) (SHA-256 `55bc69078ab1d107a24e6a58402951aaef280cf897bf9dfc99cfaf13e01d61a5`), recording the exact NASA archive URL, filename, byte count, and SHA-256 checksum for every one of the 114 raw CDF files.
- `reduce_psp_cdf.py` transparently implements every stage previously missing from `#11924`:
  1. FIELDS `MAG_SC`/`MAG_RTN` loading, QTN/SPAN-I electron density, and spacecraft-frame/quaternion invariant checks (`max |V_rel - V_sc|/|V_sc| = 1.57e-8`, `max R_sc2rtn err = 8.86e-5`);
  2. Non-orthogonal $2\times 2$ FIELDS `DFB_WF_DVDC` sheath-matrix electric-field calibration in `[0.05, 0.75] Hz` and plasma-frame ICW Poynting blocks (including the E1 Bowen et al. 2020b benchmark: `21/21` HQ blocks outward, $v_{\rm ph}/v_A = +0.98$);
  3. Parseval-calibrated 56-scale Morlet wavelet spectra (`got/expected = 1.0007` in Self-Test 2e), cross-checked against evenly strided independent Welch PSD across every full interval (median Morlet/Welch ratio `1.13`, range `[0.97, 1.55]`), both `P_lh_ex` and Bowen et al. (2025)'s strict $\sigma_B > 0.7$ spectra (`P_lh_sig07`), and Santolík $3\times 3$ SVD wave-normal angles ($\theta_{kB} = 5.0^\circ\text{--}10.1^\circ$);
  4. Full-cadence SPAN-I L2 `SF00` proton VDF accumulation (`2,060–5,149` slices on 2–5 hr streams; `515` on 15-min `E12_Gautam26`), 1-component and guarded 2-component $\sqrt{f}$ bi-Maxwellian fits, `dv = 10 km/s` 2D binned grids (`rbf_binned`), and SPAN-I FOV quality metrics (`fov160`, `fov170`, `edge_phi0_frac_med`, Romeo `A_FOV`);
  5. Politano–Pouquet third-order cascade ($\varepsilon_{\rm LET}$), von Kármán decay ($\varepsilon_{\rm vK}$), intermittent (`c_2 = 0.70` and `c_2 = 0.35`) and RMS scale-dependent stochastic heating ($Q_{\rm SH}$);
  6. Live SPAN-I L3 `SF0A` $\mathrm{He}^{2+}$ moments (`n_a`, `U_a_par`, `A_alpha`).
- Updated [`verify.py`](verify.py) Step 1 to cryptographically verify SHA-256 hashes of `pc4226_psp_reduced_e8_e25.json`, `raw_manifest_sha256.json`, and `pc4226_data_provenance.json`, confirm presence of `reduce_psp_cdf.py`, and run 5 analytical/synthetic self-tests (including the new Morlet Parseval Self-Test 2e).

---

## Reviewer Request 2: Reconcile Encounter 8 with Bowen et al. (`arXiv:2509.20654`) & justify `E12_Gautam26`

**Root causes identified in `#11924`:**
Direct reprocessing of the raw CDFs uncovered **two systematic bugs** in `#11924`'s reduction and verification pipeline plus **partial SPAN-I FOV truncation**:
1. **Wavelet PSD inflation ($1.66\text{--}1.86\times$) in `#11924`:** On `E8_Bowen25`, independent Welch PSD gives $P_{\rm tot}(9.16\ \mathrm{Hz}) = 0.512\ \mathrm{nT^2\,Hz^{-1}}$ and our Parseval-calibrated Morlet wavelet gives $0.555\ \mathrm{nT^2\,Hz^{-1}}$, whereas `#11924` had $P_{\rm tot} = 0.961$ and $P_{\rm LH,ex} = 0.531\ \mathrm{nT^2\,Hz^{-1}}$ ($1.86\times$ too high). Similarly on `E12_Gautam26`, `#11924` was $1.66\times$ higher than Welch ($0.330$ vs. $0.199\ \mathrm{nT^2\,Hz^{-1}}$).
2. **VDF anisotropy inflation & core-masking bug in `#11924`:** `#11924` subsampled only $\sim 2.5\%$ of L2 slices (`104` vs. `4,119` on E8) and globally zeroed out 1-count bins (`EFLUX < 1.6 * EFLUX_1cnt`) while retaining zero-count bins, truncating the parallel wings and inflating fitted core anisotropy $A_{\rm core}$ across every stream (`E8_Bowen25`: $5.03 \to 3.47$ vs. L3 $2.81$ and 2D moment $2.97$; `E8_Ervin26`: $4.92 \to 3.89$ vs. L3 $2.89$; `E12_Gautam26`: $5.89 \to 4.47$ vs. L3 $2.99$; `E22_PeriAniso`: $10.08 \to 4.04$; `E22_PeriIso`: $2.04 \to 1.36$). In addition, `#11924`'s `verify.py` used `cnt >= max(4, 0.08 * n_sl)`, which dropped low-$v_\perp$ core bins on E8 and pushed the RBF residual back toward the biased $A_{\rm core} = 5.03$ bi-Maxwellian.
3. **Partial SPAN-I FOV occlusion (`marginal_fov`) & knife-edge marginal stability on E8 and `E12_Gautam26`:**
   - `E8_Bowen25` has `fov160 = 0.26`, `20.8%` of total energy flux in the heat-shield-adjacent $\phi = 174.4^\circ$ edge bin (`edge_phi0 = 0.208`), and `A_FOV = 0.79` (nested `E8_Ervin26`: `fov160 = 0.22`, `edge_phi0 = 0.221`, `A_FOV = 0.78`).
   - `E12_Gautam26` has `fov160 = 0.18`, `21.9%` edge-bin flux (`edge_phi0 = 0.219`), and `A_FOV = 0.78`—violating Gautam et al. (2026)'s own `fov160 >= 0.60` quality filter—and is only 15 minutes long (giving a noisy outer-scale $\varepsilon_{\rm LET}$).
   - At E8's peak ICW frequency ($\omega/\Omega_p \approx 0.68\text{--}0.74$), the linear cyclotron marginal-stability threshold lies at $A_{\rm crit} \approx 3.86$: our marginal-stability scan on `E8_Bowen25` (`verify.py` Table 2b) crosses zero between $A = 3.80$ ($+1.36\times 10^{-13}\ \mathrm{W\,m^{-3}}$) and $A = 4.30$ ($-9.06\times 10^{-13}\ \mathrm{W\,m^{-3}}$), spanning $+3.41\times 10^{-12}$ at L3 $A = 2.80$ to $-2.00\times 10^{-12}$ at `#11924`'s biased $A = 5.03$.

**Exact old (`#11924`) vs. new numbers (`verify.py` Tables 2b & 6):**

| Interval | Quantity | Issue `#11924` | Revised Pipeline | Notes |
| --- | --- | --- | --- | --- |
| `E8_Bowen25` | $A_{\rm core}$ (L3 = `2.81`) | `5.03` | `3.47` (`2Dmom = 2.97`) | `marginal_fov` (`fov160=0.26`, `edge_phi0=0.208`) |
| `E8_Bowen25` | $Q_{\rm rbf}$ ($\mathrm{W\,m^{-3}}$) | `-1.98e-12` (`-4.55 LET`) | `-6.34e-13` (`-1.36 LET`) | `3.3x` smaller; `Q_smL2 = -3.38e-13` (`-0.73 LET`) |
| `E8_Bowen25` | $Q_{\rm bm}$ ($\mathrm{W\,m^{-3}}$) | `-5.54e-12` | `+3.84e-13` (`+0.83 LET`) | Flips sign across $A_{\rm crit} \approx 3.86$! |
| `E8_Bowen25` | $|Q_{\rm rbf}|/Q_{\rm SH}$ | `1.69` vs SH70 | `1.08` (SH70), `0.15` (SH35) | `SH70 = 5.87e-13`, `SH35 = 4.16e-12 W m^-3` |
| `E8_Ervin26` *(nested)* | $A_{\rm core}$ (L3 = `2.89`) | `4.92` | `3.89` (`2Dmom = 3.39`) | `marginal_fov` (`fov160=0.22`, `edge_phi0=0.221`) |
| `E8_Ervin26` *(nested)* | $Q_{\rm rbf}$ ($\mathrm{W\,m^{-3}}$) | `-2.68e-12` (`-4.17 LET`) | `-1.94e-12` (`-2.87 LET`) | `Q_smL2 = -1.06e-12`; `|Q_rbf|/SH35 = 0.20` |
| `E12_Gautam26` | $A_{\rm core}$ (L3 = `2.99`) | `5.89` | `4.47` (`2Dmom = 4.11`) | `marginal_fov` (`fov160=0.18`, `edge_phi0=0.219`) |
| `E12_Gautam26` | $Q_{\rm rbf}$ ($\mathrm{W\,m^{-3}}$) | `-7.90e-12` (`-9.58 LET`) | `-4.08e-12` (`-4.39 LET`) | `2.2x` smaller; `|Q_rbf|/SH35 = 0.19` |

**Honest withdrawal of E8 benchmark-reproduction claim:**
- Even after fixing both bugs, our time-averaged L2 VDFs and 55.92-s block fits on `E8_Bowen25` (`med(|Q|) = 9.60e-13 W m^-3`, `27.6%` positive blocks) and `E8_Ervin26` (`med(|Q|) = 1.09e-12 W m^-3`, `17.2%` positive blocks) remain 1–2 orders of magnitude larger in $|Q_p|$ than Bowen et al. (2025) Fig. 1 ($\sim 10^{-15}\text{--}10^{-14}\ \mathrm{W\,m^{-3}}$), owing to partial-FOV core truncation and time-averaging smearing instantaneous pitch-angle contour flattening.
- We have therefore **completely removed** all claims that our pipeline reproduces the Bowen et al. (2025) E8 ICW benchmark amplitude, flagged `E8_Bowen25`, `E8_Ervin26`, and `E12_Gautam26` as `marginal_fov`, and separated the clean-FOV (`15/17`) proton heating budget from the `marginal_fov` (`2/17`) intervals.
- Notably, fixing the same VDF and wavelet bugs also resolved every unphysical clean-FOV sign discrepancy in `#11924`: `E22_PeriIso` (`-3.02e-12 -> +2.68e-11`), `E23_FastPCH` (`-1.92e-11 -> +2.60e-11`), `E22_PeriAniso` (`Q_bm: -2.45e-11 -> +1.51e-11`), `E25_FastSub` (`Q_bm: -3.02e-11 -> +4.80e-11`), and `E17_HighBeta` (`Q_bm: -1.14e-13 -> +1.40e-11`) now ALL show unanimous positive heating across all three VDF models (`Q_rbf`, `Q_smL2`, `Q_bm`), while `E24_PeriClean` dropped from `-3.02 LET` to `-0.57 LET` (and flips to `+5.41e-12` in `Q_smL2` and `+9.46e-12` in `Q_bm`).

---

## Reviewer Request 3: Correct unsupported claims

1. **`E22_PeriIso` smoothing variation (was claimed as `2%` when `#11924` varied by `~15%`):**
   - Removed the unsupported `2%` claim. `verify.py` Table 5 now computes and prints the exact $30\times$ RBF smoothing span (`smoothing = 0.10` to `3.00`, relative to `base = 0.35`) across all four audited regimes: `E8_Bowen25: 14.1%`, `E21_NearIsoA: 5.7%`, `E22_PeriIso: 10.6%` (now strictly positive `+2.607e-11` to `+2.891e-11 W m^-3`), and `E23_FastPCH: 6.4%`, alongside exact `nmax = 4` (`0.00%` shift), `nk = 144` (`0.04%–0.70%` shift), `bin20`, and $\alpha_{\rm spec} = 2.0$ checks.
2. **Encounter 8 outward-propagation verification:**
   - Removed all claims that outward propagation is directly verified on Encounter 8. `verify.py` Table 1 and `SOLUTION.md` explicitly state that **outward propagation is NOT directly verified by EM Poynting flux on Encounter 8** (`E8_Bowen25` has only `1` marginal HQ block at $R^2 = 0.49$; nested `E8_Ervin26` has `0` HQ blocks; `E10_IsoQuiet` also has `0` HQ blocks). Direct EM verification requires $\ge 2$ HQ blocks with $\ge 75\%$ outward and holds on **15/17 independent streams** (`E12–E25`, `147/151 = 97.4%` HQ blocks strictly outward across all 17 independent streams, median $v_{\rm ph}/v_A = +0.80$).
3. **Deduplicating `E8_Ervin26` inside `E8_Bowen25` (17 independent intervals, not 18):**
   - `E8_Ervin26` (`2021-04-28 11:00–13:00 UT`) is tagged `is_nested_subwindow = true` (`parent_interval = "E8_Bowen25"`) in both `pc4226_psp_reduced_e8_e25.json` and `pc4226_data_provenance.json`, and is strictly excluded from ALL survey counts, medians, clean-FOV statistics, alpha counts, KAW bounds, and the Gautam et al. (2026) $\sigma_c$–$\sigma_m$ regression.
   - All tallies now report **17 independent intervals** (`12/17` positive and `5/17` negative under `Q_rbf`; `11/17` positive and `1/17` negative unanimously across all 3 VDF models; `15/17` clean-FOV with `12/15` positive under `Q_rbf`, `11/15` unanimously positive across all 3 VDF models, and `0/15` unanimously negative; `17/17` $\sigma_c\cdot\sigma_m < 0$ with slope $-1.84 \pm 0.16$, $R_0^2 = 0.894$, $r = -0.949$).
4. **Explicit scope of confidence intervals vs. VDF-model uncertainty:**
   - Every mention of 95% confidence intervals in `SOLUTION.md` and `verify.py` (including the Table 2 header) explicitly states that block-bootstrap CIs cover **temporal wave-power sampling uncertainty only** (at fixed VDF), NOT VDF-reconstruction or FOV uncertainty.
   - `verify.py` Table 2 reports all three VDF models (`Q_rbf`, zero-prior `Q_smL2`, and `Q_bm`) plus strict `sigma_B > 0.7` (`Q_s07`) side by side, and `SOLUTION.md` explicitly identifies every stream whose sign changes across VDF models (`E8_Bowen25`, `E10_IsoQuiet`, `E12_LateClean`, `E14_PeriAniso`, `E24_PeriClean`), resting positive-heating conclusions on the `11/15` clean-FOV streams (`7/8` at $A_{\rm L3} < 1.85$) where all three VDF models and both wave-spectrum filters agree on $Q_p > 0$.

---

## Verification Command & Status

```bash
python3 -W error /workspace/submission/PC-004226/verify.py
```

Exits with code `0` in `69.8 s` (single-threaded, zero warnings, zero network access, stdlib + `numpy` + `scipy` only), verifying all SHA-256 checksums, all 5 analytical/synthetic self-tests, and every number reported in `SOLUTION.md` and `CHANGES.md`.
