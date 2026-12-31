# Ion-Cyclotron Resonant Heating Below the Solar Alfvén Surface: Reproducible Raw-CDF Survey, Direct Electromagnetic Propagation Check, and Regime Partitioning Across PSP Encounters 8–25

## Result

Using 114 official NASA Parker Solar Probe (PSP) Level-2/3 CDF files (`34.31 GB`, SHA-256 verified via `raw_manifest_sha256.json` and reduced end-to-end by the bundled pure-Python script `reduce_psp_cdf.py`), we evaluate ion-cyclotron resonant energy transfer across **17 independent, unipolar ($\ge 99.8\%$), sub-Alfvénic ($M_A^{\rm Sun} \in [0.374, 0.895]$, instantaneously sub-Alfvénic $87.1\%\text{--}100.0\%$) coronal streams** spanning Encounters 8–25 ($R = 10.1\text{--}19.1\,R_\odot$, $B_0 = 323\text{--}1896\ \mathrm{nT}$, $\beta_{p,\rm L3} = 0.031\text{--}0.096$), plus the nested Encounter 8 sub-window `E8_Ervin26` (reported strictly separately and excluded from all survey tallies) and the Encounter 1 electric-field benchmark `E1_Bowen20b`.

Our main quantitative findings are:

1. **Direct electromagnetic outward-propagation verification on 15/17 independent streams (and explicit non-verification on Encounter 8):**
   - Non-orthogonal $2\times 2$ FIELDS sheath-matrix calibration reproduces the Bowen et al. (2020b) Encounter 1 benchmark with `21/21` high-quality (HQ) blocks strictly outward and median plasma-frame phase speed $v_{\rm ph} = +78.5\ \mathrm{km\,s^{-1}}$ ($v_{\rm ph}/v_A = +0.98$, $R^2_{\rm med} = 0.94$).
   - Across the **17 independent sub-Alfvénic streams**, `147/151` (`97.4%`) HQ blocks exhibit strictly outward plasma-frame Poynting flux ($S_{\parallel,\rm out} > 0$), directly verifying outward left-hand ion-cyclotron wave (ICW) propagation on **15/17 streams** (all E12–E25 intervals, each with `2–16` HQ blocks and $\ge 75\%$ outward; median $v_{\rm ph}/v_A = +0.80$, range $+0.54\text{--}+0.95$).
   - **Outward propagation is NOT directly verified by EM Poynting flux on Encounter 8** (`E8_Bowen25` has only `1` marginal HQ block at $R^2 = 0.49$; nested `E8_Ervin26` has `0` HQ blocks) or on quiet `E10_IsoQuiet` (`0` HQ blocks).
   - Santolík et al. (2003) $3\times 3$ SVD polarization analysis across the 17 independent streams yields quasi-parallel ICW wave-normal angles $\theta_{kB}^{\rm SVD} \in [5.0^\circ, 10.1^\circ]$ (median $6.5^\circ$), planarity $0.85\text{--}0.88$, and left-hand ellipticity $+0.62\text{--}+0.89$.

2. **Positive net proton cyclotron heating established robustly across clean-FOV low-to-moderate anisotropy streams, with transparent VDF-model sensitivity and FOV gating:**
   - All reported block-bootstrap 95% confidence intervals quantify **temporal wave-power sampling uncertainty only** (at fixed VDF); VDF-modeling uncertainty is assessed separately by comparing three independent proton representations—core-preserving thin-plate-spline RBF (`Q_rbf`), zero-prior Gaussian-smoothed binned L2 (`Q_smL2`), and fitted bi-Maxwellian (`Q_bm`)—together with two wave-spectrum definitions (`P_lh_ex` excess LH power and Bowen et al. 2025's strict $\sigma_B > 0.7$ filter `Q_s07`).
   - Across all **17 independent streams**: `Q_rbf` has wave-sampling 95% CI strictly $> 0$ on `12/17` streams and $< 0$ on `5/17` streams. All three VDF models (`Q_rbf`, `Q_smL2`, `Q_bm`) simultaneously agree on strictly positive proton heating (`Q > 0`) on **11/17 streams** (and simultaneously agree on emission `< 0` on only `1/17`, the heat-shield-occluded 15-min `E12_Gautam26` interval).
   - Separating **clean-FOV streams** (`15/17`, satisfying `fov160 >= 0.60` and edge-bin flux `edge_phi0 <= 0.15`, edge-bin complement proxy $A_{\rm FOV,edge} \in [0.73, 0.96]$) from **marginal-FOV streams** (`2/17`: `E8_Bowen25` and `E12_Gautam26`, plus nested `E8_Ervin26`, all with `fov160 = 0.18–0.26`, `20.8%–22.1%` of proton energy flux in the heat-shield-adjacent $\phi = 174.4^\circ$ edge bin, $A_{\rm FOV,edge} = 0.78\text{--}0.79$):
     - **Clean-FOV subset (`15/17`):** `12/15` have `Q_rbf > 0` (wave-CI $> 0$, median $Q_{\rm rbf}/\varepsilon_{\rm LET} = +0.26$, range $[-0.57, +2.07]$) and **11/15 are strictly positive across ALL THREE VDF models** (`Q_rbf`, `Q_smL2`, `Q_bm` $> 0$, and `Q_s07 > 0`), with local heating-to-cascade ratios $Q_{\rm rbf}/\varepsilon_{\rm LET} \in [0.09, 2.07]$ (median $0.45$) and $Q_{\rm rbf}/\varepsilon_{\rm vK} \in [0.06, 1.54]$ (median $0.55$). None (`0/15`) of the clean-FOV streams show three-model agreement on emission: the `3/15` clean-FOV streams with `Q_rbf < 0` (`E12_LateClean`, `E14_PeriAniso`, `E24_PeriClean`, all high-anisotropy $A_{\rm L3} = 2.65\text{--}3.45$) have modest $|Q_{\rm rbf}|/\varepsilon_{\rm LET} \in [0.10, 0.57]$ and switch sign to `Q_bm > 0` (and `Q_smL2 > 0` on `2/3`), demonstrating proximity to cyclotron marginal stability rather than robust emission.
     - **Clean-FOV low-anisotropy subset ($A_{\rm L3} < 1.85$, `8` independent streams):** All `8/8` have `Q_rbf > 0` (wave-CI $> 0$, median $Q_{\rm rbf}/\varepsilon_{\rm LET} = 0.46$, range $[0.20, 2.07]$), `Q_s07 > 0`, and `Q_bm > 0` (median $Q_{\rm bm}/\varepsilon_{\rm LET} = 0.66$), and **7/8 are strictly positive across ALL THREE VDF models** (`E17_HighBeta`, `E21_NearIsoA`, `E21_NearIsoB`, `E22_PeriIso`, `E22_PostIso`, `E23_LowA`, `E25_LowA`; only quiet `E10_IsoQuiet` has a tiny negative `Q_smL2 = -9.45e-15 W m^-3`), supplying $Q_{\rm rbf}/\varepsilon_{\rm LET} \in [0.26, 2.07]$ (median $0.47$) and $Q_{\rm rbf}/\varepsilon_{\rm vK} \in [0.27, 1.54]$ (median $0.84$). Values of $Q/\varepsilon_{\rm LET}$ exceeding unity (`1.33` on `E21_NearIsoA`, `2.07` on `E25_LowA`) lie within the standard factor-of-2–3 systematic uncertainty of single-spacecraft third-order cascade estimates and intermittent ICW burstiness.

3. **Corrected $2\times 2$ stochastic-heating audit and restated comparison with proton cyclotron heating:**
   - All stochastic-heating calculations in `reduce_psp_cdf.py` (`compute_stochastic_heating`) use Chandran et al. (2010) / Martinović et al. (2019, 2020) / Bowen et al. (2025) constants **$c_1 = 0.75, c_2 = 0.34$**. We evaluate the complete **$2\times 2$ matrix** of **5-point increment stencil normalizations**—**$1/\sqrt{70}$** (unit-variance 5-point stencil, since $\sum_j c_j^2 = 70$) versus **$1/\sqrt{35}$** (Bowen et al. 2025 Eq. 7 / Ervin et al. 2026b Eq. 2, matching the $2\sigma^2$ variance of a 2-point increment on white noise, so $\delta B_{35} = \sqrt{2}\,\delta B_{70}$)—on **BOTH** the **same measured smoothed L2 reduced perpendicular VDF** (`SH70m`, `SH35m`) and the **fitted bi-Maxwellian VDF** (`SH70b`, `SH35b`), plus non-intermittent RMS stochastic heating (`RMS35b`; full per-stream breakdown in `verify.py` Table 2c).
   - **Sensitivity decomposition (15 clean-FOV streams):** Switching from the bi-Maxwellian VDF to the measured smoothed L2 VDF changes intermittent $Q_{\rm SH}$ only modestly (`0.95–1.38x`, median `1.07x` at $1/\sqrt{35}$ and `1.04x` at $1/\sqrt{70}$), whereas switching the 5-point increment normalization from $1/\sqrt{70}$ to Bowen et al. (2025) Eq. (7)'s $1/\sqrt{35}$ increases intermittent $Q_{\rm SH}$ by **`5.18–10.35x` (median `7.38x`)** due to the cubic $\delta u^3$ scaling and strong $\exp(-c_2 v_\perp/\delta u)$ sensitivity.
   - **Comparison with proton cyclotron heating (`verify.py` Table 2c):**
     - **Under Bowen et al. (2025) Eq. (7)'s $1/\sqrt{35}$ normalization:** Intermittent stochastic heating **exceeds `Q_rbf` on `10/15` clean-FOV streams** on both VDFs (`7` with `Q_rbf > 0`—`E14_ModAniso`, `E17_HighBeta`, `E22_PeriIso`, `E22_PeriAniso`, `E23_LowA`, `E23_FastPCH`, `E25_FastSub`—plus `3` with `Q_rbf < 0`), with clean-FOV median $Q_{\rm SH,35}/\varepsilon_{\rm LET} = 1.46$ (measured VDF; range `0.06–7.24`) and $1.27$ (bi-Maxwellian VDF; range `0.05–7.63`) against median $Q_{\rm rbf}/\varepsilon_{\rm LET} = +0.26$ (`Q_SH,35,bm > Q_bm` on `8/15`). Across the `11` clean-FOV all-3-VDF-positive streams, `Q_SH,35 > Q_rbf` on `7/11` (median `1.46` [meas] / `1.20` [biMax] vs. `0.45`).
       - In the **high-anisotropy clean-FOV subset ($A_{\rm L3} \ge 1.85$, `7` streams):** intermittent SH at $1/\sqrt{35}$ exceeds $Q_{\rm rbf}$ on all `7/7` streams (median `4.51` [meas] / `4.50` [biMax] vs. `Q_rbf/LET = +0.09`; `Q_SH,35,bm > Q_bm` on `6/7`).
       - In the **low-anisotropy clean-FOV subset ($A_{\rm L3} < 1.85$, `8` streams):** intermittent SH at $1/\sqrt{35}$ has subset median $Q_{\rm SH,35}/\varepsilon_{\rm LET} = 0.56$ (meas; range `0.06–3.80`) and $0.50$ (biMax; range `0.05–3.63`), **comparable to** median $Q_{\rm rbf}/\varepsilon_{\rm LET} = 0.46$ (and `0.63` [meas] / `0.56` [biMax] vs. `0.47` on the `7` all-3-VDF-positive low-$A$ streams). Individually, `Q_SH,35` exceeds `Q_rbf` on `3/8` low-$A$ streams (`E17_HighBeta`: `1.46`/`1.27` vs. `0.26`; `E22_PeriIso`: `3.80`/`3.63` vs. `0.96`; `E23_LowA`: `0.63`/`0.56` vs. `0.47`), while `Q_rbf` exceeds `Q_SH,35` on the other `5/8` quieter low-$A$ streams (`E10_IsoQuiet`: `0.20` vs. `0.06`/`0.05`; `E21_NearIsoA`: `1.33` vs. `0.48`/`0.44`; `E21_NearIsoB`: `0.41` vs. `0.07`/`0.05`; `E22_PostIso`: `0.45` vs. `0.07`/`0.05`; `E25_LowA`: `2.07` vs. `0.92`/`0.72`).
     - **Under the unit-variance $1/\sqrt{70}$ stencil normalization:** Clean-FOV median $Q_{\rm SH,70}/\varepsilon_{\rm LET} = 0.181$ (meas; range `0.006–1.205`) and $0.166$ (biMax; range `0.005–1.277`), with `Q_SH,70 > Q_rbf` on `6/15` clean-FOV streams (`6/7` high-$A$ streams; `0/8` low-$A$ streams, where median $Q_{\rm SH,70}/\varepsilon_{\rm LET} = 0.063$ [meas] / `0.058` [biMax] vs. `Q_rbf/LET = 0.46`).
     - **Non-intermittent RMS stochastic heating:** Under $1/\sqrt{35}$ on the bi-Maxwellian VDF, $Q_{\rm SH,35}^{\rm RMS}/\varepsilon_{\rm LET} \in [1.9\times 10^{-7}, 4.9\times 10^{-2}]$ (median $3.4\times 10^{-3}$) across all `15/15` clean-FOV streams—orders of magnitude below both $\varepsilon_{\rm LET}$ and $Q_{\rm rbf}$, confirming that intermittency is essential for stochastic heating.
     - **Takeaway:** Cyclotron resonant heating and intermittent stochastic heating are **co-active and comparable in order of magnitude** across the sub-Alfvénic corona. Neither mechanism universally dominates across all low-anisotropy streams once Bowen et al. (2025) Eq. (7)'s $1/\sqrt{35}$ normalization is applied on the same VDF; instead, proton cyclotron heating supplies a robust $\sim 0.46\,\varepsilon_{\rm LET}$ median budget in low-$A$ streams (exceeding $Q_{\rm SH,35}$ on `5/8` streams), while intermittent stochastic heating dominates in high-anisotropy/high-fluctuation streams (`7/7` high-$A$ streams and `3/8` low-$A$ streams under $1/\sqrt{35}$).

4. **Honest Encounter 8 and `E12_Gautam26` reconciliation (no claimed reproduction of Bowen et al. 2025's $10^{-15}\ \mathrm{W\,m^{-3}}$ amplitude):**
   - Fixing two reduction bugs from earlier submission `#11924` (a $1.66\text{--}1.86\times$ Morlet wavelet PSD inflation on narrowband ICWs and a single-slice 1-count zero-out + core-masking bug that biased $A_{\rm core}$ from $\sim 3.5$ to $5.03$ on E8 and $5.89$ on `E12_Gautam26`) reduces `E8_Bowen25` $|Q_{\rm rbf}|/\varepsilon_{\rm LET}$ by $3.3\times$ (from $4.55$ to $1.36$: $Q_{\rm rbf} = -6.34\times 10^{-13}$, $Q_{\rm smL2} = -3.38\times 10^{-13}$, $Q_{\rm bm} = +3.84\times 10^{-13}\ \mathrm{W\,m^{-3}}$ against $\varepsilon_{\rm LET} = 4.65\times 10^{-13}\ \mathrm{W\,m^{-3}}$, intermittent $Q_{\rm SH,70} = 5.87\times 10^{-13}$ [meas] / $6.07\times 10^{-13}$ [biMax], and $Q_{\rm SH,35} = 4.06\times 10^{-12}$ [meas] / $4.16\times 10^{-12}\ \mathrm{W\,m^{-3}}$ [biMax], i.e., $|Q_{\rm rbf}|/Q_{\rm SH,35} = 0.15\text{--}0.16$) and cuts `E12_Gautam26` from $-9.58\,\varepsilon_{\rm LET}$ to $-4.39\,\varepsilon_{\rm LET}$ ($-4.08\times 10^{-12}\ \mathrm{W\,m^{-3}}$, $|Q_{\rm rbf}|/Q_{\rm SH,35} = 0.19\text{--}0.21$ against $Q_{\rm SH,35} = 1.95\times 10^{-11}$ [meas] / $2.16\times 10^{-11}\ \mathrm{W\,m^{-3}}$ [biMax]).
   - A marginal-stability scan on `E8_Bowen25` shows a sharp zero crossing at $A_{\rm crit} \approx 3.86$ (`+3.41e-12` at $A=2.80$, `+1.36e-13` at $A=3.80$, `-9.06e-13` at $A=4.30$, `-2.00e-12` at $A=5.03\ \mathrm{W\,m^{-3}}$), explaining why E8 sits on a knife-edge between damping and instability and why SPAN-I heat-shield truncation (`fov160 = 0.26`, `20.8%` edge-bin flux) shifts time-averaged L2 fits across $A_{\rm crit}$.
   - **Crucially**, our time-averaged L2 VDFs and 55.92-s block fits (`med(|Q|) = 9.60e-13 W m^-3`, `27.6%` positive blocks on `E8_Bowen25`; `1.09e-12 W m^-3` on nested `E8_Ervin26`) still exceed Bowen et al. (2025)'s Fig. 1 net parallel transfer ($\sim 10^{-16}\text{--}10^{-14}\ \mathrm{W\,m^{-3}}$, tail to $\sim 10^{-13}$) by 1–2 orders of magnitude, likely due to partial-FOV core truncation and smearing of instantaneous pitch-angle contour flattening. We therefore **do not** claim reproduction of Bowen et al. (2025)'s E8 ICW amplitude and exclude both `marginal_fov` intervals (`E8_Bowen25` and `E12_Gautam26`) from our clean-FOV proton budget.

5. **Oblique wave contributions, alpha-particle cyclotron heating, and deduplicated helicity test:**
   - **Oblique kinetic Alfvén wave (KAW) cascade:** Critically balanced RMS KAWs ($\theta_{kB} = 89.3^\circ\text{--}89.8^\circ$) produce identically zero cyclotron resonance ($\max |Q_{n=\pm 1}|/\varepsilon_{\rm LET} = 0.00$ on `17/17`); even intermittent $3.5\times$ amplitude bursts ($\theta_{kB} = 87.4^\circ\text{--}89.4^\circ$) contribute only $[-0.0002, +0.0129]\,\varepsilon_{\rm LET}$ (median $0.0000$). An artificial fixed-$82^\circ$ oblique KAW spectrum yields proton $n=\pm 1$ median $+0.281\,\varepsilon_{\rm LET}$ but requires unphysical electron Landau/TTD damping of $3.28\,\varepsilon_{\rm LET}$, showing that sub-Alfvénic cyclotron heating is driven by quasi-parallel ($\theta_{kB} \approx 5^\circ\text{--}10^\circ$) ICWs rather than the oblique KAW cascade.
   - **Multi-species $\mathrm{He}^{2+}$ cyclotron heating:** Incorporating live SPAN-I `SF0A` alpha moments (`15/17` independent streams with $n_\alpha/n_e = 0.37\%\text{--}4.94\%$, $U_{\alpha\parallel}/v_A = -0.01\text{--}+0.34$), **12/15 alpha-bearing streams** exhibit strictly positive $n=+1$ alpha cyclotron heating ($Q_\alpha/\varepsilon_{\rm LET} \in [0.07, 1.44]$; wave-sampling 95% CI $> 0$), with specific per-mass heating exceeding protons even in streams where protons sit near marginal stability.
   - **Deduplicated Gautam et al. (2026) helicity check (`17` independent streams):** Standard unrectified RTN $\sigma_c \cdot \sigma_m < 0$ on `17/17` independent streams, with zero-intercept slope $\sigma_c / \sigma_m = -1.84 \pm 0.16$ ($R_0^2 = 0.894$, Pearson $r = -0.949$), consistent with outward-propagating LH waves across both magnetic sector polarities.

## Claim

partial result

## Which open part

We address the open observational and quantitative problem posed by Bowen et al. (2024, `arXiv:2306.04881`, Introduction), Bowen et al. (2025, `arXiv:2509.20654`, Introduction), and Ervin et al. (2026a, `arXiv:2607.11880`, Abstract): whether in situ wave and ion-distribution measurements below the solar Alfvén surface ($M_A < 1$) establish **positive net energy transfer from turbulence to ions via cyclotron resonance**, and what its quantitative share of the local proton heating budget is across plasma regimes (including oblique wave contributions).

We claim a **partial result** rather than a full solution because:
1. Positive net proton cyclotron heating is established robustly across **11/15 clean-FOV sub-Alfvénic streams** (and `7/8` clean-FOV low-anisotropy streams with $A_{\rm L3} < 1.85$, where `Q_rbf`, `Q_smL2`, and `Q_bm` all agree on $Q_p > 0$, directly EM-verified outward propagation holds on `15/17` independent streams, and $Q_p/\varepsilon_{\rm LET} \approx 0.26\text{--}2.07$, median $0.47$), alongside `12/15` alpha-bearing streams with positive $Q_\alpha(+1)$.
2. Relative to intermittent stochastic heating evaluated on the same VDF with $c_1=0.75, c_2=0.34$, the partition between cyclotron and stochastic heating is strongly sensitive to the 5-point increment normalization ($5.18\text{--}10.35\times$ between $1/\sqrt{70}$ and Bowen et al. 2025 Eq. 7's $1/\sqrt{35}$): under $1/\sqrt{35}$, intermittent stochastic heating exceeds $Q_{\rm rbf}$ on `10/15` clean-FOV streams (all `7/7` high-$A$ streams plus `3/8` low-$A$ streams), while $Q_{\rm rbf}$ exceeds $Q_{\rm SH,35}$ on `5/8` low-$A$ streams.
3. On high-anisotropy streams ($A_{\rm L3} \gtrsim 2.6$) and heat-shield-occluded encounters (`E8_Bowen25`, `E12_Gautam26`), linear/quasi-linear resonant transfer sits near marginal stability ($A_{\rm crit} \approx 3.6\text{--}4.0$), making both sign and amplitude sensitive to VDF reconstruction and partial-FOV occlusion; our time-averaged L2 reduction does not recover Bowen et al. (2025)'s $\sim 10^{-16}\text{--}10^{-14}\ \mathrm{W\,m^{-3}}$ E8 amplitude.
4. Single-spacecraft outer-scale cascade proxies ($\varepsilon_{\rm LET}$, $\varepsilon_{\rm vK}$) carry factor-of-2–3 systematic uncertainties, direct EM Poynting flux does not resolve propagation direction on E8 or `E10_IsoQuiet`, and fully nonlinear / non-gyrotropic wave-particle transfer (beyond hot-plasma linear/quasi-linear susceptibility) remains open.

## Derivation

### 1. End-to-End Raw NASA PSP Level-2/3 CDF Reduction (`reduce_psp_cdf.py`)

To make every intermediate input auditable from primary spacecraft files, `reduce_psp_cdf.py` embeds a pure-Python NASA CDF v3 binary reader (zlib-compressed `CCR`/`CPR` and uncompressed `VXR`/`VVR` records, `float64` upcasting to prevent `float32` underflow of $m_p^2 = 2.80\times 10^{-54}\ \mathrm{kg}^2$) and processes **114 official NASA PSP CDFs (`34.31 GB`)** from UC Berkeley SSL FIELDS and Harvard CfA SWEAP archives listed with exact URLs, byte sizes, and SHA-256 checksums in `raw_manifest_sha256.json`:

1. **Fields & Spacecraft-Frame Kinematics:** High-rate `MAG_SC` (`292.97 Sa/s`) and `MAG_RTN` provide $B_0$, magnetic sector polarity $\mathrm{sgn}(B_r)$, and unipolarity fraction ($\ge 0.9980$). Electron density $n_e$ is drawn from FIELDS QTN (`psp_fld_l3_sqtn_rfs_v1v2`) on all `16/17` independent streams where available, and from SWEAP SPAN-I L3 rolling 10-sample maximum density (matching Ervin et al. 2026a, Fig. 1d) on Encounter 8 where QTN is unavailable. Proton bulk velocity in the spacecraft frame $\mathbf{V}_{\rm sc}$ (`VEL_SC` from `psp_swp_spi_sf00_l3_mom`) and heliocentric RTN velocity $\mathbf{V}_{\rm Sun}$ (`VEL_RTN_SUN`) plus orbital velocity $\mathbf{V}_{\rm orb}$ satisfy the frame identity $\|\mathbf{V}_{\rm Sun} - \mathbf{V}_{\rm orb} - \mathbf{V}_{\rm sc}\| / \|\mathbf{V}_{\rm sc}\| \le 1.57\times 10^{-8}$ and quaternion rotation check $\le 8.86\times 10^{-5}$. All Doppler shifts use the spacecraft-frame relative velocity $\mathbf{V}_{\rm rel} = \mathbf{V}_{\rm sc}$, while the sub-Alfvénic criterion uses the Sun-frame Alfvén Mach number $M_A^{\rm Sun} = |\mathbf{V}_{\rm Sun}|/v_A < 1$.
2. **Parseval-Calibrated Morlet Wavelets & Santolík $3\times 3$ SVD:** On non-overlapping `55.92 s` ($16384$-sample) blocks in field-aligned coordinates $(\hat{\mathbf{e}}_{\perp 1}, \hat{\mathbf{e}}_{\perp 2}, \hat{\mathbf{b}}_0)$, we evaluate a 56-scale frequency-domain Morlet wavelet ($\omega_0 = 6.0$) normalized so that a white-noise time series of PSD $S_0$ recovers $\langle |W|^2 \rangle = S_0$ (verified to `1.0007` in Self-Test 2e, and cross-checked against independent Welch PSD evenly strided across each full interval, giving median Morlet/Welch ratio `1.13`, range `[0.97, 1.55]`, fixing `#11924`'s $1.66\text{--}1.86\times$ wavelet inflation). Left-hand excess wave power is computed both as $P_{\rm LH,ex} = \max(P_{\rm LH} - P_{\rm RH}, 0)$ and via Bowen et al. (2025)'s strict circular-polarization threshold $\sigma_B > 0.7$ (`P_lh_sig07`), grouped into 16 equal-duration time blocks for wave-power bootstrap CIs. Wave-normal angle $\theta_{kB}^{\rm SVD}$, planarity, and ellipticity are extracted via Santolík et al. (2003) $3\times 3$ SVD of the time-averaged spectral matrix over coherent packets ($\sigma_B > 0.7$). Standard unrectified RTN cross helicity $\sigma_c = -\mathrm{sgn}(B_r)\sigma_c^{\rm out}$ and reduced radial magnetic helicity $\sigma_m = +\mathrm{sgn}(B_r)\sigma_B(f_{\rm pk})$ match the Gautam et al. (2026) sign convention.
3. **Non-Orthogonal $2\times 2$ Sheath-Matrix Electric-Field Calibration & Direct EM Poynting Flux:** Using FIELDS `DFB_WF_DVDC` (`V12`, `V34` antenna voltages in spacecraft $X$–$Y$) and `MAG_SC`, we calibrate the $2\times 2$ effective antenna/sheath matrix $\mathbf{M}$ on `55.92 s` blocks in the inertial band $[0.05, 0.75]\ \mathrm{Hz}$ by minimizing $\|\mathbf{E}_{\rm conv,\perp} - \mathbf{M}\,\mathbf{dV}\|^2$ with $\mathbf{E}_{\rm conv} = -\mathbf{V}_{\rm sc}\times\mathbf{B}$, reconstructing $E_z = -(\mathbf{E}_\perp \cdot \mathbf{B}_\perp)/B_z$ under $\mathbf{E}\cdot\mathbf{B} = 0$. In the ICW band $[0.65\,f_{\rm pk}, 1.45\,f_{\rm pk}]$, the plasma-frame electric field $\delta\mathbf{E}_{\rm pl} = \delta\mathbf{E}_{\rm sc} + \mathbf{V}_{\rm sc}\times\delta\mathbf{B}$ yields outward parallel Poynting flux $S_{\parallel,\rm out} = \mathrm{sgn}(B_r)\,\mathrm{Re}(\delta\mathbf{E}_{\rm pl}^* \times \delta\mathbf{B})_\parallel / \mu_0$ and plasma-frame phase speed $v_{\rm ph,pl} = \mu_0 S_{\parallel,\rm out}/|\delta\mathbf{B}_\perp|^2$. High-quality (HQ) blocks require calibration $R^2 \ge 0.45$, $|B_z|/B_0 \ge 0.12$, and coherent LH wave power; a stream is classified `verified_outward` only when $\ge 2$ HQ blocks exist with $\ge 75\%$ strictly outward.
4. **Full-Cadence SPAN-I L2 Proton VDF Reduction & FOV Gating:** All valid full-cadence L2 `SF00` 3D energy-angle spectra (`2,060–5,149` slices per 2–5 hr stream; `515` on 15-min `E12_Gautam26`) are converted into SI phase-space density via
   $$f_p(\mathbf{v})\,[\mathrm{s^3\,m^{-6}}] = \frac{10^4\,\mathrm{EFLUX}\,[\mathrm{eV\,cm^{-2}\,s^{-1}\,sr^{-1}\,eV^{-1}}]\,m_p^2}{2 E_J^2},$$
   which is the exact SI equivalent of Shankarappa et al. (2026, Eq. A2: $f_p\,[(\mathrm{km\,s^{-1}})^{-3}\,\mathrm{cm}^{-3}\,\mathrm{sr}^{-1}] = \mathrm{EFLUX}\,m_{p,\rm eV}^2 \cdot 10^{-5}/(2 E_{\rm eV}^2)$ with $m_{p,\rm eV} = 0.010438870\ \mathrm{eV}/(\mathrm{km\,s^{-1}})^2$). Each slice is shifted into its instantaneous L3 proton bulk frame, rotated into field-aligned $(v_\perp, v_\parallel)$ coordinates oriented outward along $\mathrm{sgn}(B_r)\hat{\mathbf{b}}_0$, and accumulated onto a `dv = 10 km/s` grid (`48 x 96` over $v_\perp \in [0, 480]$, $v_\parallel \in [-480, 480]\ \mathrm{km\,s^{-1}}$). Unlike `#11924`—which subsampled $\sim 2.5\%$ of slices and zeroed out all 1-count bins globally, severely truncating the parallel wings and inflating $A_{\rm core}$—we mask only unphysical low-energy 1-count MCP dark-noise hits ($C \le 1.1$ at $E < 0.35\,E_{\rm bulk}$), retain all valid core and wing counts, fit `1-component` and physically guarded `2-component` bi-Maxwellians in $\sqrt{f}$ space (requiring $0.04 \le n_b/n_e \le 0.35$, $v_D \ge 0.8\,w_{c\parallel}$, and $A_{c2} \le \max(1.6\,A_{\rm L3}, 4.2)$), and evaluate SPAN-I FOV quality (`fov160` = fraction with peak `EFLUX_VS_PHI` below $160^\circ$ following Ruffolo et al. 2024 / Gautam et al. 2026, heat-shield-adjacent edge-bin flux `edge_phi0`, and a simplified edge-bin complement proxy $A_{\rm FOV,edge} = (1 - f_{\phi,0} - f_{\phi,\rm last})(1 - f_{\theta,0} - f_{\theta,\rm last})$ inspired by Romeo 2024's Gaussian-fit $A_{\rm FOV}$). Streams failing `fov160 >= 0.60` or `edge_phi0 <= 0.15` are flagged `marginal_fov`.
5. **Cascade, $2\times 2$ Scale-Dependent Stochastic Heating, and Live $\mathrm{He}^{2+}$ Moments:**
   - Third-order Politano–Pouquet (1998) cascade rate $\varepsilon_{\rm LET}$ is computed from Elsässer increments across inertial lags, alongside the von Kármán decay rate $\varepsilon_{\rm vK}$ (Bowen et al. 2024a, Eq. 14, $\alpha = 0.03$).
   - Scale-dependent intermittent and RMS stochastic heating $Q_{\rm SH}$ follows Chandran et al. (2010), Klein & Chandran (2016), Bowen et al. (2025, arXiv Eqs. 1–11; PRL Eq. 7), and Ervin et al. (2026b, Eq. 2), using **$c_1 = 0.75, c_2 = 0.34$** identically for **all** variants, kinetic-Alfvén velocity conversion $\delta u_\perp = (\delta B_\perp/B_0)\,v_A\sqrt{1 + (k_\perp \rho_{\rm th})^2}$, modified Taylor hypothesis $v_\perp(f) = \frac{\Omega_p}{2\pi f}[\delta u^{\rm rms}(1 + (V_{\rm rel}/v_A)\cos\theta_{VB}^{\rm sc}) + V_{\rm rel}\sin\theta_{VB}^{\rm sc}]$, and 5-point magnetic increments (Cho 2019) with stencil weights $\mathbf{c} = (1, -4, 6, -4, 1)$ ($\sum_j c_j^2 = 70$).
   - Because $\sum_j c_j^2 = 70$ while a 2-point increment $B(t+\tau) - B(t)$ has variance $2\sigma^2$ on white noise of variance $\sigma^2$, there are two distinct 5-point increment normalizations:
     $$\delta B_{70}(t,\tau) = \frac{1}{\sqrt{70}}\,\Delta_{5\rm pt} B(t,\tau) \quad\text{(unit-variance stencil)}, \qquad \delta B_{35}(t,\tau) = \frac{1}{\sqrt{35}}\,\Delta_{5\rm pt} B(t,\tau) = \sqrt{2}\,\delta B_{70}(t,\tau) \quad\text{(Bowen et al. 2025 Eq. 7)},$$
     verified directly on white noise in Self-Test 2f (`Var(d5/sqrt70)/Var(x) = 0.9989`, `Var(d5/sqrt35)/Var(d2) = 0.9999`).
   - Using the perpendicular diffusion coefficient $D_{\perp\perp}^{\rm int}(v_\perp) = \langle c_1 v_\perp \delta u_\perp^3 \Omega_p \exp(-c_2 v_\perp / \delta u_\perp) \rangle / v_\perp^2$ (and $D_{\perp\perp}^{\rm RMS}$ replacing instantaneous $\delta u_\perp$ by $\delta u_\perp^{\rm rms}$), we evaluate the volumetric heating integral $Q_{\rm SH} = -2\pi m_p \int_0^\infty v_\perp^2 D_{\perp\perp}(v_\perp)\,(\partial F / \partial v_\perp)\,dv_\perp$ for **both** normalizations ($1/\sqrt{70}$ and $1/\sqrt{35}$) on **both** the **measured smoothed L2 reduced perpendicular VDF** $F_{\rm meas}(v_\perp) = \int f_{\rm L2}(v_\perp, v_\parallel)\,dv_\parallel$ and the **fitted core bi-Maxwellian VDF** $F_{\rm bm}(v_\perp) = (n_e / \pi w_{c\perp}^2)\exp(-v_\perp^2/w_{c\perp}^2)$, eliminating the round-1 normalization mislabelling and VDF mixing.
   - Live alpha moments ($n_\alpha$, $U_{\alpha\parallel}$, $T_{\alpha\perp}$, $T_{\alpha\parallel}$) come directly from SPAN-I `psp_swp_spi_sf0a_l3_mom`.

### 2. Hot-Plasma Vlasov–Maxwell Dispersion & Non-Parametric Oblique Cyclotron Transfer (`verify.py`)

For each stream, we solve the full electromagnetic hot-plasma dispersion tensor $\det[\mathbf{n}\mathbf{n} - n^2\mathbf{I} + \mathbf{K}(\mathbf{k}, \omega)] = 0$ (Stix 1992; $n_{\max} = 8$ cyclotron harmonics, $n_k = 96$ logarithmically spaced $k d_i$ nodes at measured $\theta_{kB}^{\rm SVD}$, `0` branch jumps across `105` traced branches) for both proton+electron and multi-species ($\mathrm{p} + \mathrm{He}^{2+} + \mathrm{e}$) plasmas, obtaining complex frequency $\omega = \omega_r + i\gamma$ and unit electric polarization $\hat{\mathbf{E}}_\mathbf{k}$.

For any non-parametric gyrotropic proton VDF $f_s(v_\perp, v_\parallel)$ evaluated on a `201 x 401` (`dv = 3 km/s`) grid over $v_\perp \in [0, 600]$, $v_\parallel \in [-600, 600]\ \mathrm{km\,s^{-1}}$, the harmonic-$n$ oblique resonant energy transfer rate per unit magnetic variance $\langle|\delta\mathbf{B}_\mathbf{k}|^2\rangle$ is (Kennel & Engelmann 1966; Stix 1992 Ch. 10):
$$
Q_{s,n}(\mathbf{k}) = -\frac{2\pi^2 q_s^2}{m_s |k_\parallel|}\,\langle|\mathbf{E}_\mathbf{k}|^2\rangle \int_0^\infty dv_\perp\, \left|\mathbf{a}_{s,n}^\dagger(\mathbf{k}, v_\perp, v_{\parallel,\rm res})\cdot\hat{\mathbf{E}}_\mathbf{k}\right|^2 \left[\left(1 - \frac{k_\parallel v_{\parallel,\rm res}}{\omega_r}\right)\frac{\partial f_s}{\partial v_\perp} + \frac{k_\parallel v_\perp}{\omega_r}\frac{\partial f_s}{\partial v_\parallel}\right]_{v_{\parallel,\rm res}},
$$
where $v_{\parallel,\rm res} = (\omega_r - n\Omega_s)/k_\parallel$, $\langle|\mathbf{E}_\mathbf{k}|^2\rangle = \langle|\delta\mathbf{B}_\mathbf{k}|^2\rangle\,|\omega|^2 / |\mathbf{k}\times\hat{\mathbf{E}}_\mathbf{k}|^2$, and
$$
\mathbf{a}_{s,n}^\dagger \cdot \hat{\mathbf{E}}_\mathbf{k} = v_\perp \frac{n J_n(\lambda)}{\lambda}\hat{E}_x + i v_\perp J_n'(\lambda)\hat{E}_y + v_{\parallel,\rm res} J_n(\lambda)\hat{E}_z, \qquad \lambda = \frac{k_\perp v_\perp}{\Omega_s}.
$$
Self-Test 2a verifies this non-parametric quadrature against the analytical bi-Maxwellian Stix anti-Hermitian susceptibility tensor at $\theta_{kB} = 45^\circ$ and $82^\circ$ across $n = -2\dots +2$ to maximum relative error `4.23e-5`, and Self-Test 2b verifies multi-species ($\mathrm{p} + 5\%\,\mathrm{He}^{2+} + \mathrm{e}$) energy conservation $\sum_s Q_s / (-2\gamma U_{\rm wave}) = 1.00254$.

Wave power measured in spacecraft frequency $f_{\rm sc}$ is mapped to plasma wavenumber via the azimuthally averaged Fredricks–Coroniti (1976) Doppler Jacobian over $24$ wavevector azimuths $\phi \in [0, 2\pi)$:
$$
f_{\rm sc}(k, \phi) = \frac{\omega_r(k) + k_\parallel V_{\rm rel,\parallel} + k_\perp V_{\rm rel,\perp}\cos\phi}{2\pi},
$$
preserving multi-valued branch folding with a spectral-weight prior $k^{-\alpha_{\rm spec}}$ ($\alpha_{\rm spec} = 2.8$; checked against $\alpha_{\rm spec} = 2.0$ in Table 5).

To separate **wave-power sampling uncertainty** from **VDF-modeling uncertainty**, we evaluate three independent proton VDF models on every interval:
1. **`Q_rbf` (primary non-parametric):** Core-preserving (`cnt >= 5`, fixing `#11924`'s `cnt >= 0.08 * n_sl` core-dropping mask) thin-plate-spline RBF residual in $\sqrt{f}$ space (`smoothing = 0.35`, verified across a $30\times$ smoothing span `0.10–3.00` and $2\times$ bin coarsening in Table 5).
2. **`Q_smL2` (zero-prior non-parametric):** Pure Gaussian-smoothed (`sigma = 1.2` bins in $\sqrt{f}$ space, symmetric reflection across $v_\perp = 0$) binned L2 VDF with **zero bi-Maxwellian prior**.
3. **`Q_bm` (parametric):** Fitted bi-Maxwellian VDF.

Block-bootstrap 95% confidence intervals (2000 resamples across the 16 equal-duration time blocks of $P_{\rm LH,ex}$) quantify **temporal wave-power variability only** at fixed VDF, and are explicitly distinguished from inter-model VDF spread in all tables and claims.

## Verification

All numerical claims, tables, provenance checksums, self-tests, convergence checks, and old-vs-new comparisons are reproduced offline (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, zero warnings) from any working directory by running:

```bash
python3 -W error /workspace/submission/PC-004226/verify.py
```

The raw-CDF-to-JSON reduction step is independently reproducible from the 114 NASA PSP CDF files listed in `raw_manifest_sha256.json` via:

```bash
python3 -W error /workspace/submission/PC-004226/reduce_psp_cdf.py --raw-dir <RAW_CDF_DIR> --manifest /workspace/submission/PC-004226/raw_manifest_sha256.json --out-dir <OUT_DIR> --workers 12
```

Verbatim output of `(cd /tmp && python3 -W error /workspace/submission/PC-004226/verify.py)` (exit code `0`, `161.2 s` wall time under shared-host load; ~70 s on an idle core):

```text
==========================================================================================================
STEP 1: CRYPTOGRAPHIC PROVENANCE, RAW MANIFEST, & SPACECRAFT-FRAME INVARIANT AUDIT
==========================================================================================================
  Reduced JSON:  pc4226_psp_reduced_e8_e25.json (3.85 MB; 17 independent + 1 nested E8 sub-window)
  Dataset SHA:   96edecfc347da7e58f0be296e2245a01379fa1da5a0443ad4b872196144f073e [VERIFIED]
  Raw Manifest:  raw_manifest_sha256.json (114 official NASA PSP CDFs, 34.31 GB)
  Manifest SHA:  55bc69078ab1d107a24e6a58402951aaef280cf897bf9dfc99cfaf13e01d61a5 [VERIFIED]
  Reduction code: reduce_psp_cdf.py [BUNDLED]
  Invariants:    max |V_rel-V_sc|/|V_sc| = 1.57e-08, max R_sc2rtn err = 8.86e-05
                 min unipolarity = 0.9980, Sun-frame M_A in [0.374, 0.895] (nested E8_Ervin26: 0.922)
                 inst M_A<1 in [87.1%, 100.0%] (17 indep; nested E8_Ervin26: 82.1%)
                 Morlet/Welch PSD ratio at f_pk (17 indep): [0.97, 1.55] (median 1.13)
                 2x2 SH schema (c1=0.75, c2=0.34; 1/sqrt(70) & 1/sqrt(35) x meas & biMax): ALL 18 intervals verified
==========================================================================================================
STEP 2: ANALYTICAL & SYNTHETIC METHODOLOGICAL SELF-TESTS
==========================================================================================================
  [PASS 2a] Non-parametric oblique KE vs Stix tensor (45d & 82d, n=-2..+2): max rel_err = 4.23e-05 (< 1e-4)
  [PASS 2b] Multi-ion (p + 5% He2+ + e, 15d) energy conservation: Q_sum/(-2*gamma*U_wave) = 1.00254
  [PASS 2c] Santolik SVD synthetic oblique LH wave (true=25.00d): rec=24.97d, plan=0.981, sig_B=+0.9946
  [PASS 2d] Non-orthogonal sheath EM Poynting flux: rec=+299.64 km/s (true=+299.57 km/s, err=0.02%)
  [PASS 2e] Morlet wavelet Parseval white-noise PSD calibration: got/expected = 1.0007 (within 5% of 1.0000)
  [PASS 2f] 5-pt stencil (1,-4,6,-4,1): Var(d5/sqrt70)/Var(x)=0.9989, Var(d5/sqrt35)/Var(d2)=0.9999, d5_35/d5_70=1.414214 (=sqrt(2))

==========================================================================================================
STEP 3: DEDUPLICATED 17-INTERVAL SUB-ALFVENIC SURVEY + NESTED E8 BENCHMARK (105 BRANCHES, 0 JUMPS)
==========================================================================================================

[TABLE 1] Spacecraft-Frame Kinematics, Santolik SVD Obliquity, & Direct EM Poynting Flux
  E1 Benchmark (2018-11-04 00:00-06:00): B0=71.9 nT, vA=80.2 km/s, EM_HQ=21/21 outward (verified_outward), R2_med=0.94, vph_pl=+78.5 km/s (vph/vA=+0.98)
  Name           R    Ma_s Msc  Vrel thVB  fpk/fc | SVD   plan ell   | nHQ   R2   vph_pl  vph/vA EM_status               
  E8_Bowen25     19.1 0.89 1.10  425 24.9d   1.99 |  6.9d 0.85 +0.87 |  1/ 1 0.49  +179.0  +0.46 single_hq_block_outward 
  E10_IsoQuiet   15.5 0.37 0.46  131 62.6d   0.60 | 10.1d 0.86 +0.62 |  0/ 0   --      --     -- no_hq_blocks            
  E12_Gautam26   16.7 0.68 0.85  469 24.1d   1.91 |  5.2d 0.86 +0.87 |  3/ 3 0.65  +341.2  +0.62 verified_outward        
  E12_LateClean  13.3 0.54 0.64  342 40.4d   1.67 |  6.5d 0.86 +0.85 |  8/ 8 0.81  +434.9  +0.82 verified_outward        
  E14_PeriAniso  13.3 0.51 0.59  413 32.8d   1.49 |  5.0d 0.85 +0.84 |  7/ 7 0.81  +559.8  +0.80 verified_outward        
  E14_ModAniso   13.3 0.62 0.73  300 40.5d   0.99 |  6.5d 0.86 +0.86 | 11/12 0.68  +346.3  +0.85 verified_outward        
  E17_HighBeta   11.5 0.78 0.97  319 43.7d   1.11 |  8.8d 0.85 +0.86 | 10/10 0.70  +273.1  +0.83 verified_outward        
  E21_NearIsoA   11.5 0.57 0.81  249 47.2d   0.88 |  7.4d 0.86 +0.81 |  4/ 5 0.55  +291.1  +0.95 verified_outward        
  E21_NearIsoB   11.6 0.58 0.73  247 49.2d   0.78 |  6.6d 0.87 +0.85 |  7/ 8 0.57  +225.6  +0.66 verified_outward        
  E22_PeriIso    10.3 0.66 0.90  349 33.2d   1.03 |  5.7d 0.86 +0.87 | 13/13 0.73  +219.9  +0.57 verified_outward        
  E22_PeriAniso  10.1 0.43 0.49  362 43.0d   0.84 |  5.1d 0.87 +0.86 | 16/16 0.75  +656.6  +0.89 verified_outward        
  E22_PostIso    13.7 0.69 0.61  196 55.2d   0.66 |  6.2d 0.88 +0.79 |  2/ 2 0.56  +249.4  +0.78 verified_outward        
  E23_LowA       13.4 0.63 0.97  309 35.3d   0.90 |  6.0d 0.87 +0.89 | 10/10 0.92  +296.1  +0.93 verified_outward        
  E23_FastPCH    10.5 0.55 0.57  453 40.9d   1.01 |  5.5d 0.85 +0.87 | 16/16 0.72  +637.2  +0.80 verified_outward        
  E24_PeriClean  10.9 0.60 0.62  359 41.3d   1.00 |  6.6d 0.86 +0.86 | 12/12 0.57  +313.9  +0.54 verified_outward        
  E25_FastSub    10.6 0.68 0.69  399 40.0d   1.01 |  6.5d 0.86 +0.89 | 14/14 0.66  +382.2  +0.66 verified_outward        
  E25_LowA       12.6 0.70 0.63  262 47.9d   1.04 |  6.3d 0.87 +0.86 | 13/14 0.76  +250.5  +0.60 verified_outward        
  --- NESTED SUB-WINDOW (excluded from all tallies) ---
  E8_Ervin26     19.1 0.92 1.13  447 27.3d   1.99 |  7.3d 0.85 +0.85 |  0/ 0   --      --     -- no_hq_blocks            
  EM Summary (17 independent): 147/151 (97.4%) HQ blocks strictly outward; 15/17 streams directly verified outward (>=2 HQ blocks, >=75% outward, med vph/vA=+0.80); E8 NOT directly verified (E8_Bowen25: 1 marginal HQ block; E8_Ervin26: 0 HQ blocks).
  SVD Summary (17 independent): theta_kB in [5.0d, 10.1d] (median 6.5d).

[TABLE 2] Proton Cyclotron Heating, VDF-Model Sensitivity, FOV Gating, & Budget
          (95% CIs = wave-power sampling ONLY; SH70m/L & SH35m/L = BOTH on measured VDF, c1=0.75, c2=0.34; full 2x2 SH in Table 2c)
  Name           Al3  Ac   f160 FOV  | Q_rbf [95% wave CI]       Q_s07     Q_smL2    Q_bm      | Q/LT   Q/vK   SH70m/L SH35m/L | CB_brk          
  E8_Bowen25     2.81 3.47 0.26 MARG | --6.34e-13[-8.8e-13,-4.3e-13] -6.09e-13 -3.38e-13 +3.84e-13 |  -1.36  -1.26   1.263    8.74 | YES(-115/ -44)
  E10_IsoQuiet   0.94 0.72 1.00 good | *+9.29e-14[+5.0e-14,+1.5e-13] +2.60e-13 -9.45e-15 +1.61e-13 |  +0.20  +0.32   0.007    0.06 | no (  --/-104)
  E12_Gautam26   2.99 4.47 0.18 MARG | --4.08e-12[-5.3e-12,-3.0e-12] -4.06e-12 -3.82e-12 -4.07e-12 |  -4.39  -4.00   3.432   20.94 | no (-111/ -35)
  E12_LateClean  3.01 4.40 0.67 good | --1.56e-12[-2.4e-12,-6.7e-13] -1.01e-12 +8.57e-13 +5.01e-12 |  -0.10  -0.11   1.015    5.84 | YES(-100/ -38)
  E14_PeriAniso  3.45 3.99 0.82 good | --1.48e-12[-1.9e-12,-1.1e-12] -1.02e-12 -5.83e-13 +1.62e-12 |  -0.34  -0.42   0.630    3.80 | YES(-147/ -65)
  E14_ModAniso   2.19 2.13 0.79 good | *+6.23e-12[+3.0e-12,+9.9e-12] +7.56e-12 +8.08e-12 +1.88e-11 |  +0.58  +0.63   0.163    1.46 | YES(-119/ -63)
  E17_HighBeta   1.81 3.23 0.80 good | *+5.43e-12[+3.3e-12,+7.7e-12] +6.80e-12 +1.10e-11 +1.40e-11 |  +0.26  +0.27   0.181    1.46 | YES(-110/ -61)
  E21_NearIsoA   1.06 1.09 0.94 good | *+2.77e-11[+1.2e-11,+4.4e-11] +3.08e-11 +2.82e-11 +4.92e-11 |  +1.33  +1.40   0.056    0.48 | no (-425/-114)
  E21_NearIsoB   1.02 1.08 0.96 good | *+1.39e-11[+8.2e-12,+2.1e-11] +1.88e-11 +1.41e-11 +2.17e-11 |  +0.41  +0.42   0.006    0.07 | no (-324/-108)
  E22_PeriIso    1.17 1.36 0.88 good | *+2.68e-11[+1.7e-11,+3.6e-11] +2.95e-11 +3.30e-11 +8.23e-11 |  +0.96  +0.55   0.582    3.80 | no (-427/-137)
  E22_PeriAniso  2.84 4.04 0.83 good | *+4.66e-12[+2.9e-12,+6.7e-12] +9.58e-12 +8.92e-12 +1.51e-11 |  +0.09  +0.06   0.343    2.06 | YES(-135/ -56)
  E22_PostIso    1.05 1.12 0.92 good | *+6.70e-12[+3.2e-12,+1.1e-11] +1.07e-11 +7.25e-12 +8.85e-12 |  +0.45  +1.05   0.006    0.07 | no (-221/ -92)
  E23_LowA       1.02 1.34 0.61 good | *+4.80e-12[+2.2e-12,+7.9e-12] +7.09e-12 +6.55e-12 +6.28e-12 |  +0.47  +0.84   0.070    0.63 | no (  --/-145)
  E23_FastPCH    2.99 4.14 0.71 good | *+2.60e-11[+1.3e-11,+4.1e-11] +3.03e-11 +4.88e-11 +5.11e-11 |  +0.22  +0.12   1.205    7.24 | YES(-162/ -91)
  E24_PeriClean  2.65 3.76 0.83 good | --2.64e-11[-3.3e-11,-2.0e-11] -2.48e-11 +5.41e-12 +9.46e-12 |  -0.57  -0.24   0.613    4.51 | YES(-132/ -82)
  E25_FastSub    2.34 3.40 0.62 good | *+1.43e-11[+9.0e-12,+2.0e-11] +1.96e-11 +5.64e-11 +4.80e-11 |  +0.14  +0.08   1.140    5.90 | YES(-141/ -63)
  E25_LowA       1.53 1.70 0.76 good | *+5.97e-11[+3.0e-11,+9.1e-11] +6.47e-11 +6.36e-11 +9.92e-11 |  +2.07  +1.54   0.125    0.92 | no (-141/ -66)
  --- NESTED SUB-WINDOW (excluded from all tallies) ---
  E8_Ervin26     2.89 3.89 0.22 MARG | --1.94e-12[-2.5e-12,-1.4e-12] -1.98e-12 -1.06e-12 -2.26e-12 |  -2.87  -4.00   2.222   13.71 | no (-106/ -31)
  Proton Summary (17 independent): RBF wave-CI>0 on 12/17, wave-CI<0 on 5/17; ALL-3 VDF models (RBF & smooth-L2 & biMax) agree >0 on 11/17 and <0 on 1/17.
  Clean-FOV subset (15/17): RBF wave-CI>0 on 12/15, ALL-3 VDF models >0 on 11/15 (Q/LET in [0.09, 2.07] med 0.45; Q/vK in [0.06, 1.54] med 0.55; SH70m/LET med 0.163; SH35m/LET med 1.46).
  Low-A subset (A_l3<1.85, 8 clean streams): ALL 8 have RBF wave-CI>0 (Q/LET in [0.20, 2.07] med 0.46; SH70m/LET med 0.063; SH35m/LET med 0.56);
    all-3-VDF-positive low-A (7/8): Q/LET in [0.26, 2.07] med 0.47, Q/vK in [0.27, 1.54] med 0.84, SH70m/LET med 0.070, SH35m/LET med 0.63.

[TABLE 2b] Encounter 8 (Bowen+2025 / Ervin+2026a) & E12_Gautam26 Reconciliation Audit
  E8_Bowen25  : fov160=0.26, edge_phi0=0.208, A_FOV_edge=0.79 (marginal_fov)
    #11924 -> New: Ac 5.03 -> 3.47 (L3=2.81, 2Dmom=2.97); Q_rbf -1.98e-12 -> -6.34e-13 (Q_bm -5.54e-12 -> +3.84e-13, Q_smL2=-3.38e-13)
    Budget:   Q_rbf/LET=-1.36 (was -4.55); LET=4.65e-13 W/m3
    SH (c1=0.75, c2=0.34): 1/sqrt(70) meas=5.87e-13 (1.26 LET), biMax=6.07e-13 (1.31 LET) | 1/sqrt(35) meas=4.06e-12 (8.74 LET), biMax=4.16e-12 (8.95 LET)
    55.92-s blocks (N=257): A_1c_nz=3.59 IQR=[3.26 3.92], frac_pos=0.276, Q_med=-6.20e-13, Q_mean=-5.56e-13, med(|Q|)=9.60e-13 W/m3
  E8_Ervin26  : fov160=0.22, edge_phi0=0.221, A_FOV_edge=0.78 (marginal_fov)
    #11924 -> New: Ac 4.92 -> 3.89 (L3=2.89, 2Dmom=3.39); Q_rbf -2.68e-12 -> -1.94e-12 (Q_bm -3.93e-12 -> -2.26e-12, Q_smL2=-1.06e-12)
    Budget:   Q_rbf/LET=-2.87 (was -4.17); LET=6.76e-13 W/m3
    SH (c1=0.75, c2=0.34): 1/sqrt(70) meas=1.50e-12 (2.22 LET), biMax=1.59e-12 (2.35 LET) | 1/sqrt(35) meas=9.27e-12 (13.71 LET), biMax=9.86e-12 (14.58 LET)
    55.92-s blocks (N=128): A_1c_nz=3.71 IQR=[3.43 3.88], frac_pos=0.172, Q_med=-9.82e-13, Q_mean=-1.25e-12, med(|Q|)=1.09e-12 W/m3
  E12_Gautam26: fov160=0.18, edge_phi0=0.219, A_FOV_edge=0.78 (marginal_fov)
    #11924 -> New: Ac 5.89 -> 4.47 (L3=2.99, 2Dmom=4.11); Q_rbf -7.90e-12 -> -4.08e-12 (Q_bm -9.24e-12 -> -4.07e-12, Q_smL2=-3.82e-12)
    Budget:   Q_rbf/LET=-4.39 (was -9.58); LET=9.29e-13 W/m3
    SH (c1=0.75, c2=0.34): 1/sqrt(70) meas=3.19e-12 (3.43 LET), biMax=3.56e-12 (3.83 LET) | 1/sqrt(35) meas=1.95e-11 (20.94 LET), biMax=2.16e-11 (23.20 LET)
  E8_Bowen25 marginal-stability scan (P_sig07, fixed w_perp=124.1 km/s):
    A=2.80:+3.41e-12 | A=3.20:+1.86e-12 | A=3.55:+7.79e-13 | A=3.80:+1.36e-13 | A=4.30:-9.06e-13 | A=5.03:-2.00e-12

[TABLE 2c] Complete 2x2 Stochastic Heating Audit (ALL use c1=0.75, c2=0.34; 5-pt stencil 1/sqrt(70) vs 1/sqrt(35) [Bowen+2025 Eq. 7])
  Name           Al3  FOV  | Q_rb/L Q_bm/L | SH70m/L SH70b/L SH35m/L SH35b/L | 35/70 m/bm RMS35b/L | SH35m>Qrb
  E8_Bowen25     2.81 MARG |  -1.36  +0.83 |   1.263   1.306    8.74    8.95 |  6.92 0.98  2.9e-01 | YES(Q<0) 
  E10_IsoQuiet   0.94 good |  +0.20  +0.35 |   0.007   0.006    0.06    0.05 |  8.84 1.05  3.4e-03 | no       
  E12_Gautam26   2.99 MARG |  -4.39  -4.38 |   3.432   3.834   20.94   23.20 |  6.10 0.90  1.8e+00 | YES(Q<0) 
  E12_LateClean  3.01 good |  -0.10  +0.33 |   1.015   1.027    5.84    5.85 |  5.75 1.00  4.9e-02 | YES(Q<0) 
  E14_PeriAniso  3.45 good |  -0.34  +0.37 |   0.630   0.648    3.80    3.93 |  6.03 0.97  1.1e-02 | YES(Q<0) 
  E14_ModAniso   2.19 good |  +0.58  +1.75 |   0.163   0.133    1.46    1.20 |  8.93 1.21  2.1e-03 | YES(Q>0) 
  E17_HighBeta   1.81 good |  +0.26  +0.68 |   0.181   0.166    1.46    1.27 |  8.03 1.14  6.5e-03 | YES(Q>0) 
  E21_NearIsoA   1.06 good |  +1.33  +2.36 |   0.056   0.055    0.48    0.44 |  8.54 1.09  1.3e-05 | no       
  E21_NearIsoB   1.02 good |  +0.41  +0.64 |   0.006   0.005    0.07    0.05 | 10.31 1.31  1.9e-07 | no       
  E22_PeriIso    1.17 good |  +0.96  +2.95 |   0.582   0.495    3.80    3.63 |  6.54 1.05  6.9e-03 | YES(Q>0) 
  E22_PeriAniso  2.84 good |  +0.09  +0.28 |   0.343   0.331    2.06    1.93 |  6.00 1.07  2.1e-03 | YES(Q>0) 
  E22_PostIso    1.05 good |  +0.45  +0.60 |   0.006   0.005    0.07    0.05 | 10.35 1.38  1.3e-06 | no       
  E23_LowA       1.02 good |  +0.47  +0.61 |   0.070   0.061    0.63    0.56 |  9.08 1.13  5.5e-06 | YES(Q>0) 
  E23_FastPCH    2.99 good |  +0.22  +0.44 |   1.205   1.277    7.24    7.63 |  6.01 0.95  2.8e-02 | YES(Q>0) 
  E24_PeriClean  2.65 good |  -0.57  +0.21 |   0.613   0.613    4.51    4.50 |  7.35 1.00  4.9e-02 | YES(Q<0) 
  E25_FastSub    2.34 good |  +0.14  +0.46 |   1.140   1.136    5.90    5.89 |  5.18 1.00  3.2e-02 | YES(Q>0) 
  E25_LowA       1.53 good |  +2.07  +3.45 |   0.125   0.097    0.92    0.72 |  7.38 1.29  1.1e-03 | no       
  --- NESTED SUB-WINDOW (excluded from all tallies) ---
  E8_Ervin26     2.89 MARG |  -2.87  -3.34 |   2.222   2.353   13.71   14.58 |  6.17 0.94  3.5e-01 | YES(Q<0) 
  Clean-FOV all                (N=15): med Qrb/L=+0.26 Qbm/L=+0.60 | SH70m=0.181 SH70b=0.166 SH35m=1.46 SH35b=1.27 | SH35m>Qrb:10/15(7 Q>0) SH35b>Qrb:10/15 SH35b>Qbm:8/15 SH70m>Qrb:6/15(3 Q>0)
  Clean-FOV all-3-VDF>0        (N=11): med Qrb/L=+0.45 Qbm/L=+0.64 | SH70m=0.163 SH70b=0.133 SH35m=1.46 SH35b=1.20 | SH35m>Qrb:7/11(7 Q>0) SH35b>Qrb:7/11 SH35b>Qbm:5/11 SH70m>Qrb:3/11(3 Q>0)
  Low-A clean (A_l3<1.85)      (N= 8): med Qrb/L=+0.46 Qbm/L=+0.66 | SH70m=0.063 SH70b=0.058 SH35m=0.56 SH35b=0.50 | SH35m>Qrb:3/8(3 Q>0) SH35b>Qrb:3/8 SH35b>Qbm:2/8 SH70m>Qrb:0/8(0 Q>0)
  Low-A all-3-VDF>0            (N= 7): med Qrb/L=+0.47 Qbm/L=+0.68 | SH70m=0.070 SH70b=0.061 SH35m=0.63 SH35b=0.56 | SH35m>Qrb:3/7(3 Q>0) SH35b>Qrb:3/7 SH35b>Qbm:2/7 SH70m>Qrb:0/7(0 Q>0)
  High-A clean (A_l3>=1.85)    (N= 7): med Qrb/L=+0.09 Qbm/L=+0.37 | SH70m=0.630 SH70b=0.648 SH35m=4.51 SH35b=4.50 | SH35m>Qrb:7/7(4 Q>0) SH35b>Qrb:7/7 SH35b>Qbm:6/7 SH70m>Qrb:6/7(3 Q>0)
  2x2 Sensitivity (15 clean): 1/sqrt(35) vs 1/sqrt(70) factor = [5.18x, 10.35x] (med 7.38x); meas vs biMax VDF factor = [0.95x, 1.38x] (med 1.07x at 1/sqrt35; med 1.04x at 1/sqrt70).
  Non-intermittent RMS SH (1/sqrt(35), biMax, 15 clean): RMS35_bm/LET in [1.9e-07, 4.9e-02] (med 3.4e-03; << LET on 15/15).

[TABLE 3] Multi-Species (p + Live SPAN-I SF0A He2+ + e) Alpha Cyclotron Heating (17 Independent Streams)
  Name           na%   Ua/vA Aa   ok%  | Qp_multi  Q_alpha(+1) [95% wave CI]   Qa/LT  spec(a/p)
  E10_IsoQuiet    0.37 -0.01 1.41   52 | +9.31e-14 *+5.75e-14[+2.3e-14,+1.1e-13]  +0.12    +41.21
  E12_LateClean   0.43 +0.24 1.24  100 | -1.30e-12 *+1.51e-12[+1.3e-12,+1.8e-12]  +0.10    -67.43
  E14_PeriAniso   0.40 +0.23 1.67  100 | -1.43e-12 *+9.51e-13[+6.3e-13,+1.3e-12]  +0.22    -41.33
  E14_ModAniso    2.31 +0.27 2.04   96 | +6.82e-12 *+7.03e-12[+5.0e-12,+9.3e-12]  +0.65    +10.72
  E17_HighBeta    3.89 +0.33 1.49   95 | +7.17e-12 *+2.96e-11[+2.3e-11,+3.6e-11]  +1.44    +24.61
  E21_NearIsoA    2.89 +0.14 3.68   85 | +2.71e-11 --4.07e-12[-6.6e-12,-1.9e-12]  -0.20     -1.23
  E21_NearIsoB    4.37 +0.12 3.66   80 | +1.07e-11 *+1.74e-11[+1.0e-11,+2.5e-11]  +0.51     +8.50
  E22_PeriIso     4.94 +0.25 2.55   82 | +2.77e-11 --8.26e-12[-1.0e-11,-6.5e-12]  -0.30     -1.37
  E22_PeriAniso   1.62 +0.24 3.02  100 | +5.16e-12 *+3.95e-12[+2.8e-12,+5.2e-12]  +0.07    +11.53
  E22_PostIso     4.00 +0.14 3.46   89 | +6.12e-12 *+4.79e-12[+2.1e-12,+7.8e-12]  +0.32     +4.53
  E23_LowA        4.05 +0.09 3.65   82 | +3.72e-12 *+1.05e-11[+5.2e-12,+1.6e-11]  +1.02    +16.16
  E23_FastPCH     2.60 +0.28 2.81  100 | +3.19e-11  +2.30e-12[-2.3e-12,+7.4e-12]  +0.02     +0.66
  E24_PeriClean   3.49 +0.34 1.87   99 | -1.62e-11 *+4.58e-11[+3.5e-11,+5.7e-11]  +1.00    -18.98
  E25_FastSub     3.44 +0.29 2.24  100 | +1.91e-11 *+5.44e-11[+4.5e-11,+6.4e-11]  +0.53    +19.45
  E25_LowA        3.01 +0.23 2.58   95 | +6.46e-11 *+1.88e-11[+1.2e-11,+2.6e-11]  +0.65     +2.29
  He2+ Summary (independent): 12/15 alpha-bearing streams have strictly positive Q_alpha(+1) (wave-CI > 0).

[TABLE 4] Oblique KAW Cascade Budget & Deduplicated 17-Interval Gautam+2026 sigma_c-sigma_m Regression
  RMS CB KAW (theta=89.3-89.8d): max |Q_n=+-1|/LET = 0.00e+00 (ZERO on 17/17)
  Int 3.5x CB KAW (theta=87.4-89.4d): Q_n=+-1/LET in [-0.0002, +0.0129] (med +0.0000)
  Fixed 82d KAW: proton n=+-1/LET med=+0.281, electron Landau/TTD/LET med=+3.28
  Gautam+2026 helicity test (17 independent): sigma_c * sigma_m < 0 on 17/17; slope = -1.84 +/- 0.16 (R0^2 = 0.894, r = -0.949)

[TABLE 5] Multi-Regime Numerical Convergence & Exact 30x RBF Smoothing-Variation Audit
  E8_Bowen25   : base=-6.341e-13 | nmax4=-6.341e-13 nk144=-6.297e-13 s0.1=-6.557e-13 s3.0=-5.664e-13 (30x span=14.1%) bin20=-5.438e-13 a2.0=-6.324e-13 sgn_ok=True
  E21_NearIsoA : base=+2.767e-11 | nmax4=+2.767e-11 nk144=+2.768e-11 s0.1=+2.734e-11 s3.0=+2.892e-11 (30x span= 5.7%) bin20=+2.940e-11 a2.0=+2.833e-11 sgn_ok=True
  E22_PeriIso  : base=+2.678e-11 | nmax4=+2.678e-11 nk144=+2.681e-11 s0.1=+2.607e-11 s3.0=+2.891e-11 (30x span=10.6%) bin20=+2.862e-11 a2.0=+2.695e-11 sgn_ok=True
  E23_FastPCH  : base=+2.603e-11 | nmax4=+2.603e-11 nk144=+2.586e-11 s0.1=+2.518e-11 s3.0=+2.686e-11 (30x span= 6.4%) bin20=+3.024e-11 a2.0=+2.634e-11 sgn_ok=True

[TABLE 6] Quantitative Revision Audit: Issue #11924 -> Revised Raw-CDF Pipeline (17 Independent + Nested E8)
  Name           | Ac(#11924->New)  | Q_rbf (#11924 -> New)   | Q_bm (#11924 -> New)    | Q/LET (#11924->New)
  E8_Bowen25     |  5.03 ->  3.47   | -1.98e-12 -> -6.34e-13 | -5.54e-12 -> +3.84e-13 |  -4.55 ->  -1.36
  E8_Ervin26     |  4.92 ->  3.89   | -2.68e-12 -> -1.94e-12 | -3.93e-12 -> -2.26e-12 |  -4.17 ->  -2.87 [nested]
  E10_IsoQuiet   |  0.79 ->  0.72   | +1.19e-13 -> +9.29e-14 | +1.69e-13 -> +1.61e-13 |  +0.28 ->  +0.20
  E12_Gautam26   |  5.89 ->  4.47   | -7.90e-12 -> -4.08e-12 | -9.24e-12 -> -4.07e-12 |  -9.58 ->  -4.39
  E12_LateClean  |  4.91 ->  4.40   | -4.17e-12 -> -1.56e-12 | -2.20e-12 -> +5.01e-12 |  -0.29 ->  -0.10
  E14_PeriAniso  |  7.03 ->  3.99   | -7.65e-12 -> -1.48e-12 | -1.22e-11 -> +1.62e-12 |  -2.00 ->  -0.34
  E14_ModAniso   |  4.06 ->  2.13   | +7.21e-12 -> +6.23e-12 | +3.16e-12 -> +1.88e-11 |  +0.72 ->  +0.58
  E17_HighBeta   |  3.67 ->  3.23   | +2.64e-11 -> +5.43e-12 | -1.14e-13 -> +1.40e-11 |  +1.54 ->  +0.26
  E21_NearIsoA   |  1.37 ->  1.09   | +2.50e-11 -> +2.77e-11 | +3.95e-11 -> +4.92e-11 |  +1.37 ->  +1.33
  E21_NearIsoB   |  1.51 ->  1.08   | +1.03e-11 -> +1.39e-11 | +1.74e-11 -> +2.17e-11 |  +0.35 ->  +0.41
  E22_PeriIso    |  2.04 ->  1.36   | -3.02e-12 -> +2.68e-11 | +1.39e-11 -> +8.23e-11 |  -0.12 ->  +0.96
  E22_PeriAniso  | 10.08 ->  4.04   | +5.74e-12 -> +4.66e-12 | -2.45e-11 -> +1.51e-11 |  +0.12 ->  +0.09
  E22_PostIso    |  1.17 ->  1.12   | +7.05e-12 -> +6.70e-12 | +7.04e-12 -> +8.85e-12 |  +0.47 ->  +0.45
  E23_LowA       |  1.85 ->  1.34   | +4.87e-12 -> +4.80e-12 | +3.70e-12 -> +6.28e-12 |  +0.53 ->  +0.47
  E23_FastPCH    |  4.98 ->  4.14   | -1.92e-11 -> +2.60e-11 | -2.62e-11 -> +5.11e-11 |  -0.16 ->  +0.22
  E24_PeriClean  |  6.15 ->  3.76   | -1.28e-10 -> -2.64e-11 | -9.79e-11 -> +9.46e-12 |  -3.02 ->  -0.57
  E25_FastSub    |  5.82 ->  3.40   | +9.28e-12 -> +1.43e-11 | -3.02e-11 -> +4.80e-11 |  +0.10 ->  +0.14
  E25_LowA       |  1.72 ->  1.70   | +3.55e-11 -> +5.97e-11 | +9.93e-11 -> +9.92e-11 |  +1.39 ->  +2.07

==========================================================================================================
ALL VERIFICATION CHECKS PASSED (0 jumps / 105 branches, 161.2s wall time)
==========================================================================================================
```

## Sources

Primary sources 1–14 below were opened and verified directly against their full texts / primary NASA CDF archives and published metadata (Crossref / IOPscience / arXiv API) during this study; item 15 records the foundational methodology references cited via entries 1–13 (bibliographic metadata verified via Crossref):

1. Bowen, T. A., Bale, S. D., Chandran, B. D. G., Chasapis, A., Chen, C. H. K., Dudok de Wit, T., Mallet, A., Meyrand, R., & Squire, J. (2024), *Mediation of collisionless turbulent dissipation through cyclotron resonance*, Nature Astronomy 8, 482–490, DOI: `10.1038/s41550-023-02186-4`, https://arxiv.org/abs/2306.04881
2. Bowen, T. A., Ervin, T., Mallet, A., Chandran, B. D. G., Sioulas, N., Isenberg, P. A., Bale, S. D., Squire, J., Klein, K. G., & Pezzi, O. (2025), *Stochastic Heating in the Sub-Alfvénic Solar Wind*, Phys. Rev. Lett. 135, 255201, DOI: `10.1103/rxd8-22m9`, https://arxiv.org/abs/2509.20654
3. Ervin, T., Bowen, T. A., Mallet, A., Isenberg, P. A., Klein, K. G., Bale, S. D., Chandran, B. D. G., Livi, R., Rahmati, A., & Larson, D. E. (2026a), *Direct Measurement of Diffusion Coefficients: Evidence for Diffusive Stochastic Heating in Collisionless Plasmas*, Phys. Rev. Lett. 137, 065201, DOI: `10.1103/s4q4-v7rm`, https://arxiv.org/abs/2607.11880
4. Bowen, T. A., Bale, S. D., Bonnell, J. W., Larson, D., Mallet, A., McManus, M. D., Mozer, F., Pulupa, M., Vasko, I., & Verniero, J. L. (2020b), *The Electromagnetic Signature of Outward Propagating Ion-scale Waves*, ApJ 899, 74, DOI: `10.3847/1538-4357/ab9f37`, https://arxiv.org/abs/2005.11181
5. Bowen, T. A., Chandran, B. D. G., Squire, J., Bale, S. D., Duan, D., Klein, K. G., Larson, D., Mallet, A., McManus, M. D., Meyrand, R., Verniero, J. L., & Woodham, L. D. (2022), *In Situ Signature of Cyclotron Resonant Heating in the Solar Wind*, Phys. Rev. Lett. 129, 165101, DOI: `10.1103/PhysRevLett.129.165101`, https://arxiv.org/abs/2111.05400 (arXiv title: *The In Situ Signature of Cyclotron Resonant Heating*)
6. Bowen, T. A., Vasko, I. Y., Bale, S. D., Chandran, B. D. G., Chasapis, A., Dudok de Wit, T., Mallet, A., McManus, M., Meyrand, R., Pulupa, M., & Squire, J. (2024a), *Extended Cyclotron Resonant Heating of the Turbulent Solar Wind*, ApJL 972, L8, DOI: `10.3847/2041-8213/ad6b2e`, https://arxiv.org/abs/2406.10446
7. Shankarappa, N., Klein, K. G., Martinović, M. M., & Bowen, T. A. (2024), *Estimated Heating Rates Due to Cyclotron Damping of Ion-scale Waves Observed by the Parker Solar Probe*, ApJ 973, 20, DOI: `10.3847/1538-4357/ad5f2a`, https://arxiv.org/abs/2407.02708
8. Shankarappa, N., Klein, K. G., Martinović, M. M., Bowen, T. A., Larson, D. E., Livi, R., Rahmati, A., Whittlesey, P. L., & Stevens, M. L. (2026), *Free Energy Sources of Ion-scale Waves Observed by Parker Solar Probe*, ApJS 284, 4, DOI: `10.3847/1538-4365/ae48b7`, https://arxiv.org/abs/2512.11182
9. Yerger, E. L., Chandran, B. D. G., David, V., Bowen, T. A., & Bale, S. D. (2026), *Cyclotron breaking: a mechanism for parallel ion cyclotron waves to heat the fast solar wind*, J. Plasma Phys. 92, E92, DOI: `10.1017/S0022377826101925`, https://arxiv.org/abs/2605.25117
10. Zhao, G. Q., Meyrand, R., Feng, H. Q., Yang, H. F., Xiang, L., & Wang, Z. (2026), *Ion-scale Waves Regulated by Plasma Beta and Cross Helicity: Observational Evidence for the Helicity Barrier in Imbalanced Solar Wind Turbulence*, ApJL 1008, L34, DOI: `10.3847/2041-8213/ae9cb4`, https://arxiv.org/abs/2608.29752
11. Bandyopadhyay, R., Gautam, S. P., Matthaeus, W. H., Rivera, Y. J., & Badman, S. T. (2026), *The First Observation of a Polar Coronal Hole-like Fast Solar Wind Stream in the Sub-Alfvénic Solar Corona: An Analysis of Turbulence Properties*, ApJL 1010, L11, DOI: `10.3847/2041-8213/aeaae2`, https://arxiv.org/abs/2609.26720
12. Ervin, T., Bowen, T. A., Mallet, A., Bale, S. D., Klein, K. G., Martinović, M., Chandran, B. D. G., Isenberg, P. A., Romeo, O., Livi, R., Rahmati, A., & Larson, D. E. (2026b), *Intermittent Turbulence as the Driver of Stochastic Heating in the Near-Sun Solar Wind*, ApJL 1013, L21, DOI: `10.3847/2041-8213/aec39c`, https://arxiv.org/abs/2610.24296
13. Gautam, S. P., Bandyopadhyay, R., Adhikari, S., Pecora, F., & Matthaeus, W. H. (2026), *Contribution of Cyclotron-resonant Damping to Kinetic Dissipation in the Sub-Alfvénic Solar Wind*, ApJL 1013, L16, DOI: `10.3847/2041-8213/aec143`
14. NASA Parker Solar Probe Official Level-2/3 Data Archives: UC Berkeley SSL FIELDS (`https://research.ssl.berkeley.edu/data/psp/data/sci/fields/`) and Harvard CfA SWEAP SPAN-I (`https://sweap.cfa.harvard.edu/pub/data/sci/sweap/spi/`), 114 raw CDF files checksummed in `raw_manifest_sha256.json`.
15. Foundational methodology references cited within the papers above: Chandran, B. D. G., Li, B., Rogers, B. N., Quataert, E., & Germaschewski, K. (2010), *Perpendicular Ion Heating by Low-frequency Alfvén-wave Turbulence in the Solar Wind*, ApJ 720, 503–515, DOI: `10.1088/0004-637X/720/1/503`; Cho, J. (2019), *A Technique for Removing Large-scale Variations in Regularly and Irregularly Spaced Data*, ApJ 874, 75, DOI: `10.3847/1538-4357/ab06f3`; Fredricks, R. W., & Coroniti, F. V. (1976), *Ambiguities in the deduction of rest frame fluctuation spectrums from spectrums computed in moving frames*, JGR 81, 5591–5595, DOI: `10.1029/JA081i031p05591`; Kennel, C. F., & Engelmann, F. (1966), *Velocity Space Diffusion from Weak Plasma Turbulence in a Magnetic Field*, Phys. Fluids 9, 2377–2388, DOI: `10.1063/1.1761629`; Klein, K. G., & Chandran, B. D. G. (2016), *Evolution of the Proton Velocity Distribution due to Stochastic Heating in the Near-Sun Solar Wind*, ApJ 820, 47, DOI: `10.3847/0004-637X/820/1/47`; Politano, H., & Pouquet, A. (1998), *von Kármán–Howarth equation for magnetohydrodynamics and its consequences on third-order longitudinal structure and correlation functions*, Phys. Rev. E 57, R21–R24, DOI: `10.1103/PhysRevE.57.R21`; Romeo, O. M. (2024), PhD Thesis, Univ. of California, Berkeley; Santolík, O., Parrot, M., & Lefeuvre, F. (2003), *Singular value decomposition methods for wave propagation analysis*, Radio Science 38, 1010, DOI: `10.1029/2000RS002523`; Stix, T. H. (1992), *Waves in Plasmas*, AIP.

## Comparison with known results

- **Bowen et al. (2025, `arXiv:2509.20654`) & Ervin et al. (2026a, `arXiv:2607.11880`) on Encounter 8:** Both papers examined the single E8 sub-Alfvénic stream (`2021-04-28 10:00–14:00 UT` and its nested `11:00–13:00 UT` sub-window, $R \approx 19\,R_\odot$, $A_{\rm L3} \approx 2.8\text{--}2.9$), finding that intermittent stochastic heating (with $c_1=0.75, c_2=0.34$ and $1/\sqrt{35}$ 5-point increments) matches the LET cascade rate ($\sim 10^{-12}\ \mathrm{W\,m^{-3}}$), non-intermittent RMS stochastic heating is orders of magnitude smaller ($\sim 10^{-15}\ \mathrm{W\,m^{-3}}$), and net parallel ICW transfer is far smaller ($\sim 10^{-16}\text{--}10^{-14}\ \mathrm{W\,m^{-3}}$, oscillating in sign near marginal stability; in Ervin et al. 2026a Fig. 3, parallel ICW transfer peaks at $\sim 2.5\,v_{\rm th,\perp}$ vs. $\sim 1.1\,v_{\rm th,\perp}$ for empirical/stochastic heating). Our corrected pipeline confirms that E8 is dominated by intermittent stochastic heating under Bowen et al. (2025) Eq. (7)'s $1/\sqrt{35}$ normalization ($Q_{\rm SH,35} = 4.06\times 10^{-12}$ [meas] / $4.16\times 10^{-12}$ [biMax] vs. $\varepsilon_{\rm LET} = 4.65\times 10^{-13}\ \mathrm{W\,m^{-3}}$, and $Q_{\rm SH,70} = 5.87\times 10^{-13}$ [meas] / $6.07\times 10^{-13}$ [biMax]), exhibits heavy heat-shield-adjacent edge-bin flux (`fov160 = 0.26`, `20.8%` flux in the $\phi = 174.4^\circ$ edge bin), and sits on a knife-edge cyclotron marginal-stability threshold ($A_{\rm crit} \approx 3.86$). However, our time-averaged L2 VDFs and 55.92-s block fits yield $|Q_{\rm ICW}| \approx 3.4\text{--}9.6\times 10^{-13}\ \mathrm{W\,m^{-3}}$ (not $10^{-16}\text{--}10^{-14}\ \mathrm{W\,m^{-3}}$), so we explicitly do not claim reproduction of Bowen et al. (2025)'s E8 ICW amplitude. Our contribution extends beyond E8 by showing across `15` clean-FOV sub-Alfvénic streams in E10–E25 that proton cyclotron heating is robustly positive across all three VDF models on `11/15` streams (`7/8` at $A_{\rm L3} < 1.85$), supplying median $Q_{\rm rbf}/\varepsilon_{\rm LET} = 0.45$ (`0.46` across all `8` low-$A$ streams, `0.47` across the `7` all-3-VDF-positive low-$A$ streams).
- **Ervin et al. (2026b, `arXiv:2610.24296`) on intermittent stochastic heating across E4–E25:** Ervin et al. (2026b) evaluated intermittent vs. RMS stochastic heating (using $c_1=0.75, c_2=0.34$ and $1/\sqrt{35}$ 5-point increments on 1D Maxwellian VDFs, plus flat-top $p=3,4,6$ sensitivity tests in Appendix B) on `7,831` 56-s windows restricted to quasi-perpendicular sampling ($70^\circ < \theta_{VB} < 110^\circ$) and Romeo (2024) $A_{\rm FOV} \ge 0.865$, finding $Q_{\rm SH,35}^{\rm int} \sim 10^3\times Q_{\rm SH}^{\rm RMS}$ near $15\,R_\odot$ and $Q_{\rm SH,35}^{\rm int} \approx \varepsilon_{\rm LET}$ below $\sim 15\,R_\odot$ regardless of $M_A$, without computing VDF-based cyclotron heating rates. Evaluating the same $1/\sqrt{35}$ normalization on our `15` clean-FOV sub-Alfvénic intervals (which sample more oblique-to-parallel angles $\theta_{VB}^{\rm sc} = 32.8^\circ\text{--}62.6^\circ$ where parallel ICWs are prominently observable) confirms both their weak VDF-shape sensitivity (`meas/biMax = 0.95–1.38x`, median `1.07x`) and the large intermittent-over-RMS enhancement (`RMS35_bm/LET` median `3.4e-3`), and shows that $Q_{\rm SH,35}$ reaches $\mathcal{O}(\varepsilon_{\rm LET})$ (clean-FOV median `1.46` [meas] / `1.27` [biMax]) and exceeds $Q_{\rm rbf}$ on `10/15` clean-FOV streams (`7/7` high-$A$ streams and `3/8` low-$A$ streams: `E17_HighBeta`, `E22_PeriIso`, `E23_LowA`), while $Q_{\rm rbf}$ exceeds $Q_{\rm SH,35}$ on `5/8` low-$A$ streams (`E10_IsoQuiet`, `E21_NearIsoA`, `E21_NearIsoB`, `E22_PostIso`, `E25_LowA`), demonstrating that both channels are co-active and regime-dependent rather than mutually exclusive.
- **Bowen et al. (2020b, 2022, 2024a) & Shankarappa et al. (2024, 2026) & Zhao et al. (2026):** Our E1 benchmark (`2018-11-04 00:00–06:00 UT`) recovers Bowen et al. (2020b)'s outward EM phase speed (`21/21` HQ blocks, $v_{\rm ph}/v_A = +0.98$), and we extend direct EM outward-propagation verification into the sub-Alfvénic corona on `15/17` E8–E25 streams (`147/151 = 97.4%` HQ blocks outward, median $v_{\rm ph}/v_A = +0.80$). Our measured Santolík SVD wave-normal angles ($\theta_{kB}^{\rm SVD} = 5.0^\circ\text{--}10.1^\circ$, median $6.5^\circ$) agree with the quasi-parallel MVA distributions reported by Shankarappa et al. (2024, E1–E2 quartiles $5.2^\circ, 9.7^\circ, 18.8^\circ$) and Zhao et al. (2026, $88.4\%$ of left-handed waves at $\theta_{kb} < 10^\circ$, with occurrence $> 45\%$ for $\beta < 0.2, \sigma_c > 0.7$), and our clustering of high-$A$ streams near cyclotron marginal stability matches Shankarappa et al. (2026)'s mission-wide finding that LHW-bearing VDFs inside $0.09\ \mathrm{au}$ cluster near the A/IC threshold. Our clean-FOV $Q_{\rm rbf}/\varepsilon_{\rm LET}$ range ($0.09\text{--}2.07$, median $0.45$ across `11` all-3-VDF-positive streams) extends Bowen et al. (2022, 10%–20% on E4) and Bowen et al. (2024a, $\chi \approx 0.1\text{--}1$ at $14\text{--}55\,R_\odot$) into $M_A < 1$ plasma at $10.1\text{--}15.5\,R_\odot$.
- **Gautam et al. (2026, `DOI: 10.3847/2041-8213/aec143`), Bandyopadhyay et al. (2026, `arXiv:2609.26720`), & Yerger et al. (2026, `arXiv:2605.25117`):** Our deduplicated 17-interval helicity slope $\sigma_c/\sigma_m = -1.84 \pm 0.16$ ($R_0^2 = 0.894$) agrees qualitatively with Gautam et al. (2026)'s $-2.42 \pm 0.08$ ($R_0^2 = 0.69$, $\sim 58\%$ rate-balance partition), while directly evaluating the kinetic proton and $\mathrm{He}^{2+}$ VDF integrals that Gautam et al. (2026) and Bandyopadhyay et al. (2026) did not compute—explicitly noting Gautam et al. (2026) Sec. 4's caveat that their helicity channel does not measure proton heating directly and may overlap with nonlinear stochastic heating, and flagging that Gautam et al.'s Fig. 1 example (`E12_Gautam26`) fails their own Ruffolo et al. (2024) `fov160 >= 0.60` filter (`fov160 = 0.18`). In `8/15` clean-FOV streams (predominantly higher-anisotropy $A_{\rm L3} \ge 1.81$), velocity-space $dQ/dv_\parallel$ exhibits the bipolar cooling-fast / heating-slow ($v_{\rm cool} < v_{\rm heat} < 0$) structure predicted by Yerger et al. (2026) cyclotron breaking.
- **Earlier Physics Commons submissions (`#10425`, `#11924` round 0, and `#11924` revision round 1):** Relative to `#11924` round 0, the raw-CDF pipeline (`reduce_psp_cdf.py` + `raw_manifest_sha256.json`) fixed the $1.66\text{--}1.86\times$ Morlet PSD inflation and single-slice 1-count/core-masking VDF bugs, deduplicated `E8_Ervin26` to `17` independent streams, withdrew unsupported E8/EM/`2%` claims, and separated wave-sampling CIs from VDF-model and FOV uncertainty. Relative to revision round 1, this revision (round 2) corrects the stochastic-heating parameter/normalization mislabelling (`c_2 = 0.70 / 0.35` $\to$ `c_1 = 0.75, c_2 = 0.34` with 5-point stencil `1/sqrt(70)` vs. `1/sqrt(35)` [Bowen et al. 2025 Eq. 7]), adds the complete $2\times 2$ normalization $\times$ VDF audit (`verify.py` Table 2c + Self-Test 2f) on the same VDF, withdraws the overstated `"much smaller"` and `"exceeding by 3–7x"` SH comparisons in favor of the exact regime-dependent comparison above, and corrects all bibliographic titles, author lists, journals, DOIs, and text claims across all cited papers.
