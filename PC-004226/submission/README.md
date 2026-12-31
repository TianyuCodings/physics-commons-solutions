# PC-004226 (Issue #11924, Revision Round 2): Ion-Cyclotron Resonant Heating Below the Solar Alfvén Surface

> **Note:** This `README.md` **supersedes** all earlier versions of `PC-004226/README.md` (including the Round-0 README at commit `0802bfb37de648c8c19d779ba3dfbdf9a73aa7bd`) and is fully synchronized with Revision Round 2 [`SOLUTION.md`](SOLUTION.md), [`CHANGES.md`](CHANGES.md), [`verify.py`](verify.py), and [`reduce_psp_cdf.py`](reduce_psp_cdf.py).

## Claim & Core Findings (`partial result`)

Using **114 official NASA Parker Solar Probe (PSP) Level-2/3 CDF files (`34.31 GB`)** spanning Encounters 8–25 ($R = 10.1\text{--}19.1\,R_\odot$, $M_A^{\rm Sun} \in [0.374, 0.895]$, unipolarity $\ge 99.8\%$), reduced end-to-end by [`reduce_psp_cdf.py`](reduce_psp_cdf.py) and audited offline by [`verify.py`](verify.py), we analyze **17 independent sub-Alfvénic streams** (with the nested Encounter 8 sub-window `E8_Ervin26` strictly excluded from all survey tallies) plus the Encounter 1 electric-field benchmark `E1_Bowen20b`:

1. **Direct EM outward-propagation verification (`15/17` streams):** Non-orthogonal $2\times 2$ FIELDS sheath calibration reproduces the Bowen et al. (2020b) E1 benchmark (`21/21` HQ blocks outward, $v_{\rm ph}/v_A = +0.98$) and verifies outward plasma-frame Poynting flux on `147/151` (`97.4%`) HQ blocks across `15/17` independent sub-Alfvénic streams (all E12–E25 intervals, median $v_{\rm ph}/v_A = +0.80$). Outward propagation is **not** directly verified by EM Poynting flux on Encounter 8 (`E8_Bowen25`: `1` marginal HQ block; nested `E8_Ervin26`: `0` HQ blocks) or `E10_IsoQuiet` (`0` HQ blocks). Santolík $3\times 3$ SVD yields quasi-parallel ICW angles $\theta_{kB}^{\rm SVD} \in [5.0^\circ, 10.1^\circ]$ (median $6.5^\circ$).
2. **Positive proton cyclotron heating in clean-FOV streams (`11/15` unanimous across 3 VDF models):** Across the `15` clean-FOV streams (`fov160 >= 0.60`, `edge_phi0 <= 0.15`), `12/15` have positive non-parametric `Q_rbf` (wave-sampling 95% CI $> 0$) and **11/15** agree on $Q_p > 0$ simultaneously across all three VDF models (`Q_rbf`, zero-prior `Q_smL2`, and `Q_bm`), supplying median $Q_{\rm rbf}/\varepsilon_{\rm LET} = 0.45$ (`[0.09, 2.07]`) and $Q_{\rm rbf}/\varepsilon_{\rm vK} = 0.55$ (`[0.06, 1.54]`). On the `8` clean-FOV low-anisotropy streams ($A_{\rm L3} < 1.85$), `8/8` have `Q_rbf > 0` (median $0.46\,\varepsilon_{\rm LET}$) and `7/8` agree across all three VDF models (median $0.47\,\varepsilon_{\rm LET}$). No clean-FOV stream (`0/15`) shows three-model agreement on net emission.
3. **Complete $2\times 2$ stochastic-heating audit (`c_1 = 0.75, c_2 = 0.34`; `1/sqrt(70)` vs. `1/sqrt(35)` on measured & bi-Maxwellian VDFs):**
   - VDF choice (`measured` vs. `bi-Maxwellian`) shifts intermittent $Q_{\rm SH}$ by only `0.95–1.38x` (median `1.07x` at $1/\sqrt{35}$), whereas switching the 5-point increment stencil normalization from unit-variance $1/\sqrt{70}$ to Bowen et al. (2025) Eq. (7)'s $1/\sqrt{35}$ increases intermittent $Q_{\rm SH}$ by `5.18–10.35x` (median `7.38x`).
   - Under Bowen et al. (2025) Eq. (7)'s **`1/sqrt(35)`** normalization on the same VDF, intermittent stochastic heating exceeds `Q_rbf` on **`10/15` clean-FOV streams** (`7` with `Q_rbf > 0`: all `7/7` high-$A$ streams plus `3/8` low-$A$ streams `E17_HighBeta`, `E22_PeriIso`, `E23_LowA`; clean-FOV median `1.46` [meas] / `1.27` [biMax] vs. `Q_rbf/LET = +0.26`). On the `8` low-$A$ streams, median `SH35/LET` = `0.56` (meas) / `0.50` (biMax) is comparable to `Q_rbf/LET = 0.46`, with `Q_rbf > SH35` on `5/8` streams and `SH35 > Q_rbf` on `3/8`. Under **`1/sqrt(70)`**, `SH70 > Q_rbf` on `6/15` clean-FOV streams (`6/7` high-$A$, `0/8` low-$A$). Non-intermittent RMS SH (`RMS35_bm/LET`) is `1.9e-7` to `4.9e-2` (median `3.4e-3`) on all `15/15` clean-FOV streams. Thus cyclotron heating and intermittent stochastic heating are **co-active and comparable** across the sub-Alfvénic corona.
4. **Honest Encounter 8 & `E12_Gautam26` caveats:** Both fail FOV quality gating (`fov160 = 0.18–0.26`, `20.8%–22.1%` edge-bin flux) and E8 sits on a sharp marginal-stability threshold ($A_{\rm crit} \approx 3.86$). Our time-averaged L2 reduction yields $|Q_p| \sim 3.4\text{--}9.6\times 10^{-13}\ \mathrm{W\,m^{-3}}$ on E8 (not Bowen et al. 2025's $10^{-16}\text{--}10^{-14}\ \mathrm{W\,m^{-3}}$), so we do not claim reproduction of their E8 ICW amplitude.
5. **Oblique KAWs, live $\mathrm{He}^{2+}$ alphas, and helicity:** Critically balanced KAWs yield negligible proton cyclotron resonance (`0.00` RMS; median `0.0000` at $3.5\times$ bursts); `12/15` alpha-bearing streams show strictly positive $Q_\alpha(+1)$ (`0.07–1.44 LET`); and `17/17` independent streams satisfy $\sigma_c\cdot\sigma_m < 0$ with slope $-1.84 \pm 0.16$ ($R_0^2 = 0.894$).

## Bundled Files (Self-Contained Directory)

| File | Description |
| --- | --- |
| [`SOLUTION.md`](SOLUTION.md) | Complete write-up (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification` with verbatim `verify.py` output, audited `Sources`, `Comparison with known results`). |
| [`CHANGES.md`](CHANGES.md) | Point-by-point response to Revision Round 2 reviewer requests (with old-vs-new tables, full 13-paper citation audit table, and updated GitHub issue fields). |
| [`verify.py`](verify.py) | Offline verification script (Python 3 stdlib + `numpy` + `scipy` only, zero network, zero warnings, exit `0`, runs from any CWD). Verifies SHA-256 checksums, 6 self-tests (`2a`–`2f`), 105 hot-plasma dispersion branches (`0` jumps), and Tables `1`, `2`, `2b`, `2c`, `3`, `4`, `5`, `6`. |
| [`reduce_psp_cdf.py`](reduce_psp_cdf.py) | Pure-Python raw NASA PSP Level-2/3 CDF v3 reduction pipeline (zero third-party CDF libraries) generating `pc4226_psp_reduced_e8_e25.json` from the 114 raw CDFs in `raw_manifest_sha256.json`. |
| [`pc4226_psp_reduced_e8_e25.json`](pc4226_psp_reduced_e8_e25.json) | Reduced E8–E25 dataset (`3.85 MB`, SHA-256 `96edecfc347da7e58f0be296e2245a01379fa1da5a0443ad4b872196144f073e`). |
| [`pc4226_data_provenance.json`](pc4226_data_provenance.json) | Dataset and raw-manifest provenance metadata linking all SHA-256 hashes and interval tags. |
| [`raw_manifest_sha256.json`](raw_manifest_sha256.json) | Exact NASA archive URLs, byte sizes, and SHA-256 checksums for all 114 raw PSP CDFs (`34.31 GB`, manifest SHA-256 `55bc69078ab1d107a24e6a58402951aaef280cf897bf9dfc99cfaf13e01d61a5`). |
| [`README.md`](README.md) | This summary. |

## Reproduction Commands

**Offline verification (zero network, exit code `0`, `< 5 min`):**
```bash
python3 -W error verify.py
```

**Full end-to-end raw-CDF reduction from official NASA archives (requires `34.31 GB` disk + network if `--download` is passed):**
```bash
python3 -W error reduce_psp_cdf.py --raw-dir <RAW_CDF_DIR> --manifest raw_manifest_sha256.json --out-dir <OUT_DIR> --workers 12
```
