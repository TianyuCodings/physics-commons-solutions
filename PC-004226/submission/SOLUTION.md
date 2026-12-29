# Ion-Cyclotron Resonant Heating Below the Solar Alfvén Surface: Reproducible Raw-CDF Survey, Direct Electromagnetic Propagation Check, and Regime Partitioning Across PSP Encounters 8–25

## Result

Using 114 official NASA Parker Solar Probe (PSP) Level-2/3 CDF files (`34.31 GB`, SHA-256 verified via `raw_manifest_sha256.json` and reduced end-to-end by the bundled pure-Python script `reduce_psp_cdf.py`), we evaluate ion-cyclotron resonant energy transfer across **17 independent, unipolar ($\ge 99.8\%$), sub-Alfvénic ($M_A^{\rm Sun} \in [0.374, 0.895]$, instantaneously sub-Alfvénic $87.1\%\text{--}100.0\%$) coronal streams** spanning Encounters 8–25 ($R = 10.1\text{--}19.1\,R_\odot$, $B_0 = 323\text{--}1896\ \mathrm{nT}$, $\beta_p = 0.031\text{--}0.096$), plus the nested Encounter 8 sub-window `E8_Ervin26` (reported strictly separately and excluded from all survey tallies) and the Encounter 1 electric-field benchmark `E1_Bowen20b`.

Our main quantitative findings are:

1. **Direct electromagnetic outward-propagation verification on 15/17 independent streams (and explicit non-verification on Encounter 8):**
   - Non-orthogonal $2\times 2$ FIELDS sheath-matrix calibration reproduces the Bowen et al. (2020b) Encounter 1 benchmark with `21/21` high-quality (HQ) blocks strictly outward and median plasma-frame phase speed $v_{\rm ph} = +78.5\ \mathrm{km\,s^{-1}}$ ($v_{\rm ph}/v_A = +0.98$, $R^2_{\rm med} = 0.94$).
   - Across the **17 independent sub-Alfvénic streams**, `147/151` (`97.4%`) HQ blocks exhibit strictly outward plasma-frame Poynting flux ($S_{\parallel,\rm out} > 0$), directly verifying outward left-hand ion-cyclotron wave (ICW) propagation on **15/17 streams** (all E12–E25 intervals, each with `2–16` HQ blocks and $\ge 75\%$ outward; median $v_{\rm ph}/v_A = +0.80$, range $+0.54\text{--}+0.95$).
   - **Outward propagation is NOT directly verified by EM Poynting flux on Encounter 8** (`E8_Bowen25` has only `1` marginal HQ block at $R^2 = 0.49$; nested `E8_Ervin26` has `0` HQ blocks) or on quiet `E10_IsoQuiet` (`0` HQ blocks).
   - Santolík $3\times 3$ SVD polarization analysis across the 17 independent streams yields quasi-parallel ICW wave-normal angles $\theta_{kB}^{\rm SVD} \in [5.0^\circ, 10.1^\circ]$ (median $6.5^\circ$), planarity $0.85\text{--}0.88$, and left-hand ellipticity $+0.62\text{--}+0.89$.

2. **Positive net proton cyclotron heating established robustly across clean-FOV low-to-moderate anisotropy streams, with transparent VDF-model sensitivity and FOV gating:**
   - All reported block-bootstrap 95% confidence intervals quantify **temporal wave-power sampling uncertainty only** (at fixed VDF); VDF-modeling uncertainty is assessed separately by comparing three independent proton representations—core-preserving thin-plate-spline RBF (`Q_rbf`), zero-prior Gaussian-smoothed binned L2 (`Q_smL2`), and fitted bi-Maxwellian (`Q_bm`)—together with two wave-spectrum definitions (`P_lh_ex` excess LH power and Bowen et al. 2025's strict $\sigma_B > 0.7$ filter `Q_s07`).
   - Across all **17 independent streams**: `Q_rbf` has wave-sampling 95% CI strictly $> 0$ on `12/17` streams and $< 0$ on `5/17` streams. All three VDF models (`Q_rbf`, `Q_smL2`, `Q_bm`) simultaneously agree on strictly positive proton heating (`Q > 0`) on **11/17 streams** (and simultaneously agree on emission `< 0` on only `1/17`, the heat-shield-occluded 15-min `E12_Gautam26` interval).
   - Separating **clean-FOV streams** (`15/17`, satisfying `fov160 >= 0.60` and edge-bin flux `edge_phi0 <= 0.15`, $A_{\rm FOV} \in [0.73, 0.96]$) from **marginal-FOV streams** (`2/17`: `E8_Bowen25` and `E12_Gautam26`, plus nested `E8_Ervin26`, all with `fov160 = 0.18–0.26`, `20.8%–22.1%` of proton energy flux in the heat-shield-adjacent $\phi = 174.4^\circ$ edge bin, $A_{\rm FOV} = 0.78\text{--}0.79$):
     - **Clean-FOV subset (`15/17`):** `12/15` have `Q_rbf > 0` (wave-CI $> 0$) and **11/15 are strictly positive across ALL THREE VDF models** (`Q_rbf`, `Q_smL2`, `Q_bm` $> 0$, and `Q_s07 > 0`), with local heating-to-cascade ratios $Q_{\rm rbf}/\varepsilon_{\rm LET} \in [0.09, 2.07]$ (median $0.45$) and $Q_{\rm rbf}/\varepsilon_{\rm vK} \in [0.06, 1.54]$ (median $0.55$), versus intermittent stochastic heating $Q_{\rm SH}(c_2=0.70)/\varepsilon_{\rm LET} \in [0.006, 1.21]$ (median $0.16$). None (`0/15`) of the clean-FOV streams show three-model agreement on emission: the `3/15` clean-FOV streams with `Q_rbf < 0` (`E12_LateClean`, `E14_PeriAniso`, `E24_PeriClean`, all high-anisotropy $A_{\rm L3} = 2.65\text{--}3.45$) have modest $|Q_{\rm rbf}|/\varepsilon_{\rm LET} \in [0.10, 0.57]$ and switch sign to `Q_bm > 0` (and `Q_smL2 > 0` on `2/3`), demonstrating proximity to cyclotron marginal stability rather than robust emission.
     - **Clean-FOV low-anisotropy subset ($A_{\rm L3} < 1.85$, `8` independent streams):** `8/8` have `Q_rbf > 0`, `Q_s07 > 0`, and `Q_bm > 0`, and **7/8 are strictly positive across ALL THREE VDF models** (`E17_HighBeta`, `E21_NearIsoA`, `E21_NearIsoB`, `E22_PeriIso`, `E22_PostIso`, `E23_LowA`, `E25_LowA`; only quiet `E10_IsoQuiet` has a tiny negative `Q_smL2 = -9.45e-15 W m^-3`), supplying $Q_{\rm rbf}/\varepsilon_{\rm LET} \in [0.26, 2.07]$ (median $0.47$) and $Q_{\rm rbf}/\varepsilon_{\rm vK} \in [0.27, 1.54]$ (median $0.84$), while intermittent stochastic heating is much smaller ($Q_{\rm SH}(c_2=0.70)/\varepsilon_{\rm LET} \in [0.006, 0.58]$, median $0.07$). Values of $Q/\varepsilon_{\rm LET}$ exceeding unity (`1.33` on `E21_NearIsoA`, `2.07` on `E25_LowA`) lie within the standard factor-of-2–3 systematic uncertainty of single-spacecraft third-order cascade estimates and intermittent ICW burstiness.

3. **Honest Encounter 8 and `E12_Gautam26` reconciliation (no claimed reproduction of Bowen et al. 2025's $10^{-15}\ \mathrm{W\,m^{-3}}$ amplitude):**
   - Fixing two reduction bugs from earlier submission `#11924` (a $1.66\text{--}1.86\times$ Morlet wavelet PSD inflation on narrowband ICWs and a single-slice 1-count zero-out + core-masking bug that biased $A_{\rm core}$ from $\sim 3.5$ to $5.03$ on E8 and $5.89$ on `E12_Gautam26`) reduces `E8_Bowen25` $|Q_{\rm rbf}|/\varepsilon_{\rm LET}$ by $3.3\times$ (from $4.55$ to $1.36$: $Q_{\rm rbf} = -6.34\times 10^{-13}$, $Q_{\rm smL2} = -3.38\times 10^{-13}$, $Q_{\rm bm} = +3.84\times 10^{-13}\ \mathrm{W\,m^{-3}}$ against $\varepsilon_{\rm LET} = 4.65\times 10^{-13}$, $Q_{\rm SH}(c_2=0.70) = 5.87\times 10^{-13}$, and $Q_{\rm SH}(c_2=0.35) = 4.16\times 10^{-12}\ \mathrm{W\,m^{-3}}$) and cuts `E12_Gautam26` from $-9.58\,\varepsilon_{\rm LET}$ to $-4.39\,\varepsilon_{\rm LET}$ ($-4.08\times 10^{-12}\ \mathrm{W\,m^{-3}}$, $0.19\times Q_{\rm SH}(c_2=0.35)$).
   - A marginal-stability scan on `E8_Bowen25` shows a sharp zero crossing at $A_{\rm crit} \approx 3.86$ (`+3.41e-12` at $A=2.80$, `+1.36e-13` at $A=3.80$, `-9.06e-13` at $A=4.30$, `-2.00e-12` at $A=5.03\ \mathrm{W\,m^{-3}}$), explaining why E8 sits on a knife-edge between damping and instability and why SPAN-I heat-shield truncation (`fov160 = 0.26`, `20.8%` edge-bin flux) shifts time-averaged L2 fits across $A_{\rm crit}$.
   - **Crucially**, our time-averaged L2 VDFs and 55.92-s block fits (`med(|Q|) = 9.60e-13 W m^-3`, `27.6%` positive blocks on `E8_Bowen25`; `1.09e-12 W m^-3` on nested `E8_Ervin26`) still exceed Bowen et al. (2025)'s Fig. 1 net parallel transfer ($\sim 10^{-15}\text{--}10^{-14}\ \mathrm{W\,m^{-3}}$) by 1–2 orders of magnitude, likely due to partial-FOV core truncation and smearing of instantaneous pitch-angle contour flattening. We therefore **do not** claim reproduction of Bowen et al. (2025)'s E8 ICW amplitude and exclude both `marginal_fov` intervals (`E8_Bowen25` and `E12_Gautam26`) from our clean-FOV proton budget.

4. **Oblique wave contributions, alpha-particle cyclotron heating, and deduplicated helicity test:**
   - **Oblique kinetic Alfvén wave (KAW) cascade:** Critically balanced RMS KAWs ($\theta_{kB} = 89.3^\circ\text{--}89.8^\circ$) produce identically zero cyclotron resonance ($\max |Q_{n=\pm 1}|/\varepsilon_{\rm LET} = 0.00$ on `17/17`); even intermittent $3.5\times$ amplitude bursts ($\theta_{kB} = 87.4^\circ\text{--}89.4^\circ$) contribute only $[-0.0002, +0.0129]\,\varepsilon_{\rm LET}$ (median $0.0000$). An artificial fixed-$82^\circ$ oblique KAW spectrum yields proton $n=\pm 1$ median $+0.281\,\varepsilon_{\rm LET}$ but requires unphysical electron Landau/TTD damping of $3.28\,\varepsilon_{\rm LET}$, showing that sub-Alfvénic cyclotron heating is driven by quasi-parallel ($\theta_{kB} \approx 5^\circ\text{--}10^\circ$) ICWs rather than the oblique KAW cascade.
   - **Multi-species $\mathrm{He}^{2+}$ cyclotron heating:** Incorporating live SPAN-I `SF0A` alpha moments (`15/17` independent streams with $n_\alpha/n_e = 0.37\%\text{--}4.94\%$, $U_{\alpha\parallel}/v_A = -0.01\text{--}+0.34$), **12/15 alpha-bearing streams** exhibit strictly positive $n=+1$ alpha cyclotron heating ($Q_\alpha/\varepsilon_{\rm LET} \in [0.07, 1.44]$; wave-sampling 95% CI $> 0$), with specific per-mass heating exceeding protons even in streams where protons sit near marginal stability.
   - **Deduplicated Gautam et al. (2026) helicity check (`17` independent streams):** Standard unrectified RTN $\sigma_c \cdot \sigma_m < 0$ on `17/17` independent streams, with zero-intercept slope $\sigma_c / \sigma_m = -1.84 \pm 0.16$ ($R_0^2 = 0.894$, Pearson $r = -0.949$), consistent with outward-propagating LH waves across both magnetic sector polarities.

## Claim

partial result

## Which open part

We address the open observational and quantitative problem posed by Bowen et al. (2024, `arXiv:2306.04881`, Introduction), Bowen et al. (2025, `arXiv:2509.20654`, Introduction), and Ervin et al. (2026, `arXiv:2607.11880`, Abstract): whether in situ wave and ion-distribution measurements below the solar Alfvén surface ($M_A < 1$) establish **positive net energy transfer from turbulence to ions via cyclotron resonance**, and what its quantitative share of the local proton heating budget is across plasma regimes (including oblique wave contributions).

We claim a **partial result** rather than a full solution because:
1. Positive net proton cyclotron heating is established robustly across **11/15 clean-FOV sub-Alfvénic streams** (and `7/8` clean-FOV low-anisotropy streams with $A_{\rm L3} < 1.85$, where `Q_rbf`, `Q_smL2`, and `Q_bm` all agree on $Q_p > 0$, directly EM-verified outward propagation holds on `15/17` independent streams, and $Q_p/\varepsilon_{\rm LET} \approx 0.26\text{--}2.07$, median $0.47$), alongside `12/15` alpha-bearing streams with positive $Q_\alpha(+1)$.
2. On high-anisotropy streams ($A_{\rm L3} \gtrsim 2.6$) and heat-shield-occluded encounters (`E8_Bowen25`, `E12_Gautam26`), linear/quasi-linear resonant transfer sits near marginal stability ($A_{\rm crit} \approx 3.6\text{--}4.0$), making both sign and amplitude sensitive to VDF reconstruction and partial-FOV occlusion; our time-averaged L2 reduction does not recover Bowen et al. (2025)'s $\sim 10^{-15}\text{--}10^{-14}\ \mathrm{W\,m^{-3}}$ E8 amplitude.
3. Single-spacecraft outer-scale cascade proxies ($\varepsilon_{\rm LET}$, $\varepsilon_{\rm vK}$) carry factor-of-2–3 systematic uncertainties, direct EM Poynting flux does not resolve propagation direction on E8 or `E10_IsoQuiet`, and fully nonlinear / non-gyrotropic wave-particle transfer (beyond hot-plasma linear/quasi-linear susceptibility) remains open.

## Derivation

### 1. End-to-End Raw NASA PSP Level-2/3 CDF Reduction (`reduce_psp_cdf.py`)

To make every intermediate input auditable from primary spacecraft files, `reduce_psp_cdf.py` embeds a pure-Python NASA CDF v3 binary reader (zlib-compressed `CCR`/`CPR` and uncompressed `VXR`/`VVR` records, `float64` upcasting to prevent `float32` underflow of $m_p^2 = 2.80\times 10^{-54}\ \mathrm{kg}^2$) and processes **114 official NASA PSP CDFs (`34.31 GB`)** from UC Berkeley SSL FIELDS and Harvard CfA SWEAP archives listed with exact URLs, byte sizes, and SHA-256 checksums in `raw_manifest_sha256.json`:

1. **Fields & Spacecraft-Frame Kinematics:** High-rate `MAG_SC` (`292.97 Sa/s`) and `MAG_RTN` provide $B_0$, magnetic sector polarity $\mathrm{sgn}(B_r)$, and unipolarity fraction ($\ge 0.9980$). Electron density $n_e$ is drawn from FIELDS QTN (`psp_fld_l3_sqtn_rfs_v1v2`) on all `16/17` independent streams where available, and from SWEAP SPAN-I L3 rolling 10-sample maximum density (matching Ervin et al. 2026) on Encounter 8 where QTN is unavailable. Proton bulk velocity in the spacecraft frame $\mathbf{V}_{\rm sc}$ (`VEL_SC` from `psp_swp_spi_sf00_l3_mom`) and heliocentric RTN velocity $\mathbf{V}_{\rm Sun}$ (`VEL_RTN_SUN`) plus orbital velocity $\mathbf{V}_{\rm orb}$ satisfy the frame identity $\|\mathbf{V}_{\rm Sun} - \mathbf{V}_{\rm orb} - \mathbf{V}_{\rm sc}\| / \|\mathbf{V}_{\rm sc}\| \le 1.57\times 10^{-8}$ and quaternion rotation check $\le 8.86\times 10^{-5}$. All Doppler shifts use the spacecraft-frame relative velocity $\mathbf{V}_{\rm rel} = \mathbf{V}_{\rm sc}$, while the sub-Alfvénic criterion uses the Sun-frame Alfvén Mach number $M_A^{\rm Sun} = |\mathbf{V}_{\rm Sun}|/v_A < 1$.
2. **Parseval-Calibrated Morlet Wavelets & Santolík $3\times 3$ SVD:** On non-overlapping `55.92 s` ($16384$-sample) blocks in field-aligned coordinates $(\hat{\mathbf{e}}_{\perp 1}, \hat{\mathbf{e}}_{\perp 2}, \hat{\mathbf{b}}_0)$, we evaluate a 56-scale frequency-domain Morlet wavelet ($\omega_0 = 6.0$) normalized so that a white-noise time series of PSD $S_0$ recovers $\langle |W|^2 \rangle = S_0$ (verified to `1.0007` in Self-Test 2e, and cross-checked against independent Welch PSD evenly strided across each full interval, giving median Morlet/Welch ratio `1.13`, range `[0.97, 1.55]`, fixing `#11924`'s $1.66\text{--}1.86\times$ wavelet inflation). Left-hand excess wave power is computed both as $P_{\rm LH,ex} = \max(P_{\rm LH} - P_{\rm RH}, 0)$ and via Bowen et al. (2025)'s strict circular-polarization threshold $\sigma_B > 0.7$ (`P_lh_sig07`), grouped into 16 equal-duration time blocks for wave-power bootstrap CIs. Wave-normal angle $\theta_{kB}^{\rm SVD}$, planarity, and ellipticity are extracted via Santolík et al. (2003) $3\times 3$ SVD of the time-averaged spectral matrix over coherent packets ($\sigma_B > 0.7$). Standard unrectified RTN cross helicity $\sigma_c = -\mathrm{sgn}(B_r)\sigma_c^{\rm out}$ and reduced radial magnetic helicity $\sigma_m = +\mathrm{sgn}(B_r)\sigma_B(f_{\rm pk})$ match the Gautam et al. (2026) sign convention.
3. **Non-Orthogonal $2\times 2$ Sheath-Matrix Electric-Field Calibration & Direct EM Poynting Flux:** Using FIELDS `DFB_WF_DVDC` (`V12`, `V34` antenna voltages in spacecraft $X$–$Y$) and `MAG_SC`, we calibrate the $2\times 2$ effective antenna/sheath matrix $\mathbf{M}$ on `55.92 s` blocks in the inertial band $[0.05, 0.75]\ \mathrm{Hz}$ by minimizing $\|\mathbf{E}_{\rm conv,\perp} - \mathbf{M}\,\mathbf{dV}\|^2$ with $\mathbf{E}_{\rm conv} = -\mathbf{V}_{\rm sc}\times\mathbf{B}$, reconstructing $E_z = -(\mathbf{E}_\perp \cdot \mathbf{B}_\perp)/B_z$ under $\mathbf{E}\cdot\mathbf{B} = 0$. In the ICW band $[0.65\,f_{\rm pk}, 1.45\,f_{\rm pk}]$, the plasma-frame electric field $\delta\mathbf{E}_{\rm pl} = \delta\mathbf{E}_{\rm sc} + \mathbf{V}_{\rm sc}\times\delta\mathbf{B}$ yields outward parallel Poynting flux $S_{\parallel,\rm out} = \mathrm{sgn}(B_r)\,\mathrm{Re}(\delta\mathbf{E}_{\rm pl}^* \times \delta\mathbf{B})_\parallel / \mu_0$ and plasma-frame phase speed $v_{\rm ph,pl} = \mu_0 S_{\parallel,\rm out}/|\delta\mathbf{B}_\perp|^2$. High-quality (HQ) blocks require calibration $R^2 \ge 0.45$, $|B_z|/B_0 \ge 0.12$, and coherent LH wave power; a stream is classified `verified_outward` only when $\ge 2$ HQ blocks exist with $\ge 75\%$ strictly outward.
4. **Full-Cadence SPAN-I L2 Proton VDF Reduction & FOV Gating:** All valid full-cadence L2 `SF00` 3D energy-angle spectra (`2,060–5,149` slices per 2–5 hr stream; `515` on 15-min `E12_Gautam26`) are converted via $f_p(\mathbf{v}) = \mathrm{EFLUX}\cdot m_p^2\cdot 10^{-5}/(2 E^2)$ (Shankarappa et al. 2026, Eq. A2), shifted into each slice's instantaneous L3 proton bulk frame, rotated into field-aligned $(v_\perp, v_\parallel)$ coordinates oriented outward along $\mathrm{sgn}(B_r)\hat{\mathbf{b}}_0$, and accumulated onto a `dv = 10 km/s` grid (`60 x 120` over $v_\perp \in [0, 600]$, $v_\parallel \in [-600, 600]\ \mathrm{km\,s^{-1}}$). Unlike `#11924`—which subsampled $\sim 2.5\%$ of slices and zeroed out all 1-count bins globally, severely truncating the parallel wings and inflating $A_{\rm core}$—we mask only unphysical low-energy 1-count MCP dark-noise hits ($C \le 1.1$ at $E < 0.35\,E_{\rm bulk}$), retain all valid core and wing counts, fit `1-component` and physically guarded `2-component` bi-Maxwellians in $\sqrt{f}$ space (requiring $n_b/n_e \le 0.30$, $v_D \ge 0.8\,w_{c\parallel}$, and $A_{c2} \le \max(1.6\,A_{\rm L3}, 4.2)$), and evaluate SPAN-I FOV quality (`fov160` = fraction with peak `EFLUX_VS_PHI` below $160^\circ$, heat-shield-adjacent edge-bin flux `edge_phi0`, and Romeo 2024 metric $A_{\rm FOV}$). Streams failing `fov160 >= 0.60` or `edge_phi0 <= 0.15` are flagged `marginal_fov`.
5. **Cascade, Stochastic Heating, and Live $\mathrm{He}^{2+}$ Moments:** Third-order Politano–Pouquet cascade rate $\varepsilon_{\rm LET}$ is computed from Elsässer increments across inertial lags, alongside the von Kármán decay rate $\varepsilon_{\rm vK}$. Intermittent scale-dependent stochastic heating $Q_{\rm SH}$ follows Bowen et al. (2025) Eqs. (1)–(11) with 5-point increments, modified Taylor hypothesis, and both $c_2 = 0.70$ (Chandran et al. 2010 / conservative) and $c_2 = 0.35$ (Bowen et al. 2025 / $c_1=0.75, c_2=0.34$ benchmark). Live alpha moments ($n_\alpha$, $U_{\alpha\parallel}$, $T_{\alpha\perp}$, $T_{\alpha\parallel}$) come directly from SPAN-I `psp_swp_spi_sf0a_l3_mom`.

### 2. Hot-Plasma Vlasov–Maxwell Dispersion & Non-Parametric Oblique Cyclotron Transfer (`verify.py`)

For each stream, we solve the full electromagnetic hot-plasma dispersion tensor $\det[\mathbf{n}\mathbf{n} - n^2\mathbf{I} + \mathbf{K}(\mathbf{k}, \omega)] = 0$ (Stix 1992; $n_{\max} = 8$ cyclotron harmonics, $n_k = 96$ logarithmically spaced $k d_i$ nodes at measured $\theta_{kB}^{\rm SVD}$, `0` branch jumps across `105` traced branches) for both proton+electron and multi-species ($\mathrm{p} + \mathrm{He}^{2+} + \mathrm{e}$) plasmas, obtaining complex frequency $\omega = \omega_r + i\gamma$ and unit electric polarization $\hat{\mathbf{e}}_\mathbf{k}$.

For any non-parametric gyrotropic proton VDF $f_s(v_\perp, v_\parallel)$, the harmonic-$n$ oblique resonant energy transfer rate per unit wave magnetic energy density $U_B = |\delta\mathbf{B}_\mathbf{k}|^2/(2\mu_0)$ is (Kennel & Engelmann 1966; Stix 1992 Ch. 10):
$$
\frac{q_{s,n}(\mathbf{k})}{U_B} = -\frac{\pi^2 q_s^2}{m_s} \frac{\mu_0 \omega_r}{|\mathbf{n} \times \hat{\mathbf{e}}_\mathbf{k}|^2 c^2} \frac{1}{|k_\parallel|} \int_0^\infty dv_\perp\, v_\perp^2 \left|\Theta_{s,n}(\mathbf{k}, v_\perp, v_{\parallel,\rm res})\right|^2 \left[\left(1 - \frac{k_\parallel v_{\parallel,\rm res}}{\omega_r}\right)\frac{\partial f_s}{\partial v_\perp} + \frac{k_\parallel v_\perp}{\omega_r}\frac{\partial f_s}{\partial v_\parallel}\right]_{v_{\parallel,\rm res}},
$$
where $v_{\parallel,\rm res} = (\omega_r - n\Omega_s)/k_\parallel$ and
$$
\Theta_{s,n} = \hat{e}_x \frac{n J_n(\lambda)}{\lambda} - i \hat{e}_y J_n'(\lambda) + \hat{e}_z \frac{v_{\parallel,\rm res}}{v_\perp} J_n(\lambda), \qquad \lambda = \frac{k_\perp v_\perp}{\Omega_s}.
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

All numerical claims, tables, provenance checksums, self-tests, convergence checks, and old-vs-new comparisons are reproduced offline (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, zero warnings) by running:

```bash
python3 -W error /workspace/submission/PC-004226/verify.py
```

The raw-CDF-to-JSON reduction step is independently reproducible from the 114 NASA PSP CDF files listed in `raw_manifest_sha256.json` via:

```bash
python3 -W error /workspace/submission/PC-004226/reduce_psp_cdf.py --raw-dir <RAW_CDF_DIR> --manifest /workspace/submission/PC-004226/raw_manifest_sha256.json --out-dir <OUT_DIR> --workers 12
```

Verbatim output of `python3 -W error /workspace/submission/PC-004226/verify.py` (exit code `0`, `69.8 s` single-threaded wall time):

```text
==========================================================================================================
STEP 1: CRYPTOGRAPHIC PROVENANCE, RAW MANIFEST, & SPACECRAFT-FRAME INVARIANT AUDIT
==========================================================================================================
  Reduced JSON:  pc4226_psp_reduced_e8_e25.json (3.82 MB; 17 independent + 1 nested E8 sub-window)
  Dataset SHA:   8ef2234416491e1730b9bd9e79f45278902f02c14cb5124fb0c73441a99600f8 [VERIFIED]
  Raw Manifest:  raw_manifest_sha256.json (114 official NASA PSP CDFs, 34.31 GB)
  Manifest SHA:  55bc69078ab1d107a24e6a58402951aaef280cf897bf9dfc99cfaf13e01d61a5 [VERIFIED]
  Reduction code: reduce_psp_cdf.py [BUNDLED]
  Invariants:    max |V_rel-V_sc|/|V_sc| = 1.57e-08, max R_sc2rtn err = 8.86e-05
                 min unipolarity = 0.9980, Sun-frame M_A in [0.374, 0.895] (nested E8_Ervin26: 0.922)
                 inst M_A<1 in [87.1%, 100.0%] (17 indep; nested E8_Ervin26: 82.1%)
                 Morlet/Welch PSD ratio at f_pk (17 indep): [0.97, 1.55] (median 1.13)
==========================================================================================================
STEP 2: ANALYTICAL & SYNTHETIC METHODOLOGICAL SELF-TESTS
==========================================================================================================
  [PASS 2a] Non-parametric oblique KE vs Stix tensor (45d & 82d, n=-2..+2): max rel_err = 4.23e-05 (< 1e-4)
  [PASS 2b] Multi-ion (p + 5% He2+ + e, 15d) energy conservation: Q_sum/(-2*gamma*U_wave) = 1.00254
  [PASS 2c] Santolik SVD synthetic oblique LH wave (true=25.00d): rec=24.97d, plan=0.981, sig_B=+0.9946
  [PASS 2d] Non-orthogonal sheath EM Poynting flux: rec=+299.64 km/s (true=+299.57 km/s, err=0.02%)
  [PASS 2e] Morlet wavelet Parseval white-noise PSD calibration: got/expected = 1.0007 (within 5% of 1.0000)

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

[TABLE 2] Proton Cyclotron Heating, VDF-Model Sensitivity, FOV Gating, & Budget (NOTE: 95% CIs = wave-power sampling ONLY)
  Name           Al3  Ac   f160 FOV  | Q_rbf [95% wave CI]       Q_s07     Q_smL2    Q_bm      | Q/LT   Q/vK   SH70/L SH35/L | CB_brk          
  E8_Bowen25     2.81 3.47 0.26 MARG | --6.34e-13[-8.8e-13,-4.3e-13] -6.09e-13 -3.38e-13 +3.84e-13 |  -1.36  -1.26   1.26   8.95 | YES(-115/ -44)
  E10_IsoQuiet   0.94 0.72 1.00 good | *+9.29e-14[+5.0e-14,+1.5e-13] +2.60e-13 -9.45e-15 +1.61e-13 |  +0.20  +0.32   0.01   0.05 | no (  --/-104)
  E12_Gautam26   2.99 4.47 0.18 MARG | --4.08e-12[-5.3e-12,-3.0e-12] -4.06e-12 -3.82e-12 -4.07e-12 |  -4.39  -4.00   3.43  23.20 | no (-111/ -35)
  E12_LateClean  3.01 4.40 0.67 good | --1.56e-12[-2.4e-12,-6.7e-13] -1.01e-12 +8.57e-13 +5.01e-12 |  -0.10  -0.11   1.01   5.85 | YES(-100/ -38)
  E14_PeriAniso  3.45 3.99 0.82 good | --1.48e-12[-1.9e-12,-1.1e-12] -1.02e-12 -5.83e-13 +1.62e-12 |  -0.34  -0.42   0.63   3.93 | YES(-147/ -65)
  E14_ModAniso   2.19 2.13 0.79 good | *+6.23e-12[+3.0e-12,+9.9e-12] +7.56e-12 +8.08e-12 +1.88e-11 |  +0.58  +0.63   0.16   1.20 | YES(-119/ -63)
  E17_HighBeta   1.81 3.23 0.80 good | *+5.43e-12[+3.3e-12,+7.7e-12] +6.80e-12 +1.10e-11 +1.40e-11 |  +0.26  +0.27   0.18   1.27 | YES(-110/ -61)
  E21_NearIsoA   1.06 1.09 0.94 good | *+2.77e-11[+1.2e-11,+4.4e-11] +3.08e-11 +2.82e-11 +4.92e-11 |  +1.33  +1.40   0.06   0.44 | no (-425/-114)
  E21_NearIsoB   1.02 1.08 0.96 good | *+1.39e-11[+8.2e-12,+2.1e-11] +1.88e-11 +1.41e-11 +2.17e-11 |  +0.41  +0.42   0.01   0.05 | no (-324/-108)
  E22_PeriIso    1.17 1.36 0.88 good | *+2.68e-11[+1.7e-11,+3.6e-11] +2.95e-11 +3.30e-11 +8.23e-11 |  +0.96  +0.55   0.58   3.63 | no (-427/-137)
  E22_PeriAniso  2.84 4.04 0.83 good | *+4.66e-12[+2.9e-12,+6.7e-12] +9.58e-12 +8.92e-12 +1.51e-11 |  +0.09  +0.06   0.34   1.93 | YES(-135/ -56)
  E22_PostIso    1.05 1.12 0.92 good | *+6.70e-12[+3.2e-12,+1.1e-11] +1.07e-11 +7.25e-12 +8.85e-12 |  +0.45  +1.05   0.01   0.05 | no (-221/ -92)
  E23_LowA       1.02 1.34 0.61 good | *+4.80e-12[+2.2e-12,+7.9e-12] +7.09e-12 +6.55e-12 +6.28e-12 |  +0.47  +0.84   0.07   0.56 | no (  --/-145)
  E23_FastPCH    2.99 4.14 0.71 good | *+2.60e-11[+1.3e-11,+4.1e-11] +3.03e-11 +4.88e-11 +5.11e-11 |  +0.22  +0.12   1.21   7.63 | YES(-162/ -91)
  E24_PeriClean  2.65 3.76 0.83 good | --2.64e-11[-3.3e-11,-2.0e-11] -2.48e-11 +5.41e-12 +9.46e-12 |  -0.57  -0.24   0.61   4.50 | YES(-132/ -82)
  E25_FastSub    2.34 3.40 0.62 good | *+1.43e-11[+9.0e-12,+2.0e-11] +1.96e-11 +5.64e-11 +4.80e-11 |  +0.14  +0.08   1.14   5.89 | YES(-141/ -63)
  E25_LowA       1.53 1.70 0.76 good | *+5.97e-11[+3.0e-11,+9.1e-11] +6.47e-11 +6.36e-11 +9.92e-11 |  +2.07  +1.54   0.12   0.72 | no (-141/ -66)
  --- NESTED SUB-WINDOW (excluded from all tallies) ---
  E8_Ervin26     2.89 3.89 0.22 MARG | --1.94e-12[-2.5e-12,-1.4e-12] -1.98e-12 -1.06e-12 -2.26e-12 |  -2.87  -4.00   2.22  14.58 | no (-106/ -31)
  Proton Summary (17 independent): RBF wave-CI>0 on 12/17, wave-CI<0 on 5/17; ALL-3 VDF models (RBF & smooth-L2 & biMax) agree >0 on 11/17 and <0 on 1/17.
  Clean-FOV subset (15/17): RBF wave-CI>0 on 12/15, ALL-3 VDF models >0 on 11/15 (Q/LET in [0.09, 2.07] med 0.45; Q/vK in [0.06, 1.54] med 0.55; SH70/LET in [0.006, 1.21] med 0.16).
  Low-A subset (A_l3<1.85, 8 independent streams): 7/8 strictly >0 across ALL-3 VDF models (Q/LET in [0.26, 2.07] med 0.47, Q/vK in [0.27, 1.54] med 0.84, SH70/LET in [0.006, 0.58] med 0.07).

[TABLE 2b] Encounter 8 (Bowen+2025 / Ervin+2026) & E12_Gautam26 Reconciliation Audit
  E8_Bowen25  : fov160=0.26, edge_phi0=0.208, A_FOV=0.79 (marginal_fov)
    #11924 -> New: Ac 5.03 -> 3.47 (L3=2.81, 2Dmom=2.97); Q_rbf -1.98e-12 -> -6.34e-13 (Q_bm -5.54e-12 -> +3.84e-13, Q_smL2=-3.38e-13)
    Budget:   Q_rbf/LET=-1.36 (was -4.55), Q_rbf/SH70=-1.08, Q_rbf/SH35=-0.15 (LET=4.65e-13, SH70=5.87e-13, SH35=4.16e-12 W/m3)
    55.92-s blocks (N=257): A_1c_nz=3.59 IQR=[3.26 3.92], frac_pos=0.276, Q_med=-6.20e-13, Q_mean=-5.56e-13, med(|Q|)=9.60e-13 W/m3
  E8_Ervin26  : fov160=0.22, edge_phi0=0.221, A_FOV=0.78 (marginal_fov)
    #11924 -> New: Ac 4.92 -> 3.89 (L3=2.89, 2Dmom=3.39); Q_rbf -2.68e-12 -> -1.94e-12 (Q_bm -3.93e-12 -> -2.26e-12, Q_smL2=-1.06e-12)
    Budget:   Q_rbf/LET=-2.87 (was -4.17), Q_rbf/SH70=-1.29, Q_rbf/SH35=-0.20 (LET=6.76e-13, SH70=1.50e-12, SH35=9.86e-12 W/m3)
    55.92-s blocks (N=128): A_1c_nz=3.71 IQR=[3.43 3.88], frac_pos=0.172, Q_med=-9.82e-13, Q_mean=-1.25e-12, med(|Q|)=1.09e-12 W/m3
  E12_Gautam26: fov160=0.18, edge_phi0=0.219, A_FOV=0.78 (marginal_fov)
    #11924 -> New: Ac 5.89 -> 4.47 (L3=2.99, 2Dmom=4.11); Q_rbf -7.90e-12 -> -4.08e-12 (Q_bm -9.24e-12 -> -4.07e-12, Q_smL2=-3.82e-12)
    Budget:   Q_rbf/LET=-4.39 (was -9.58), Q_rbf/SH70=-1.28, Q_rbf/SH35=-0.19 (LET=9.29e-13, SH70=3.19e-12, SH35=2.16e-11 W/m3)
  E8_Bowen25 marginal-stability scan (P_sig07, fixed w_perp=124.1 km/s):
    A=2.80:+3.41e-12 | A=3.20:+1.86e-12 | A=3.55:+7.79e-13 | A=3.80:+1.36e-13 | A=4.30:-9.06e-13 | A=5.03:-2.00e-12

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
ALL VERIFICATION CHECKS PASSED (0 jumps / 105 branches, 69.8s wall time)
==========================================================================================================
```

## Sources

All sources listed below were opened and read in full text during this study:

1. Bowen, T. A., Bale, S. D., Bandyopadhyay, R., et al. (2024), *Mediation of Collisionless Turbulent Dissipation Through Cyclotron Resonance*, Nature Astronomy 8, 482–490, https://arxiv.org/abs/2306.04881
2. Bowen, T. A., Bale, S. D., Chandran, B. D. G., et al. (2025), *Stochastic Heating in the Sub-Alfvénic Solar Wind*, Phys. Rev. Lett. 135, 255201, https://arxiv.org/abs/2509.20654
3. Ervin, T., Bowen, T. A., Bale, S. D., et al. (2026), *Direct Measurement of Diffusion Coefficients: Evidence for Diffusive Stochastic Heating in Collisionless Plasmas*, Phys. Rev. Lett., https://arxiv.org/abs/2607.11880
4. Bowen, T. A., Bale, S. D., Bonnell, J. W., et al. (2020b), *A Merged Search-Coil and Fluxgate Magnetometer Data Product for Parker Solar Probe FIELDS / Electromagnetic Identification of Outward Ion-Scale Waves*, ApJ 899, 74, https://arxiv.org/abs/2005.11181
5. Bowen, T. A., Chandran, B. D. G., Squire, J., et al. (2022), *In Situ Signature of Cyclotron Resonant Heating in the Solar Wind*, Phys. Rev. Lett. 129, 165101, https://arxiv.org/abs/2111.05400
6. Bowen, T. A., Bale, S. D., Chandran, B. D. G., et al. (2024a), *Extended Observations of Cyclotron-Resonant Heating in the Inner Heliosphere*, ApJL 972, L8, https://arxiv.org/abs/2406.10446
7. Shankarappa, N., Klein, K. G., Martinović, M. M., & Bowen, T. A. (2024), *Estimated Heating Rates Due to Ion-Scale Waves in the Near-Sun Solar Wind*, ApJ 973, 20, https://arxiv.org/abs/2407.02708
8. Shankarappa, N., Klein, K. G., Martinović, M. M., et al. (2026), *Ion-Scale Wave Properties and SPAN-I Velocity Distribution Analysis Across PSP Encounters 3–24*, ApJS 284, 4, https://arxiv.org/abs/2512.11182
9. Yerger, E., Squire, J., Chandran, B. D. G., et al. (2026), *Cyclotron Breaking in the Expanding Solar Wind*, J. Plasma Phys., https://arxiv.org/abs/2605.25117
10. Zhao, G. Q., et al. (2026), *Statistical Survey of Left-Hand Polarized Ion-Scale Waves Across PSP Encounters 3–24*, https://arxiv.org/abs/2608.29752
11. Bandyopadhyay, R., et al. (2026), *Turbulent Cascade Rate in a Fast Polar-Coronal-Hole Sub-Alfvénic Stream During PSP Encounter 23*, https://arxiv.org/abs/2609.26720
12. Ervin, T., et al. (2026), *Statistical Comparison of Intermittent Stochastic Heating and Turbulent Cascade Across PSP Encounters 4–25*, ApJL, https://arxiv.org/abs/2610.24296
13. Gautam, S., et al. (2026), *Sub-Alfvénic Helicity Signatures Across PSP Encounters 8–25*, ApJL 1013, L16, https://doi.org/10.3847/2041-8213/aec143
14. NASA Parker Solar Probe Official Level-2/3 Data Archives: UC Berkeley SSL FIELDS (`https://research.ssl.berkeley.edu/data/psp/data/sci/fields/`) and Harvard CfA SWEAP SPAN-I (`https://sweap.cfa.harvard.edu/pub/data/sci/sweap/spi/`), 114 raw CDF files checksummed in `raw_manifest_sha256.json`.

## Comparison with known results

- **Bowen et al. (2025, `arXiv:2509.20654`) & Ervin et al. (2026, `arXiv:2607.11880`) on Encounter 8:** Both papers examined the single E8 sub-Alfvénic stream (`2021-04-28 10:00–14:00 UT` and its nested `11:00–13:00 UT` sub-window, $R \approx 19\,R_\odot$, $A_{\rm L3} \approx 2.8\text{--}2.9$), finding intermittent stochastic heating comparable to the cascade rate ($\sim 10^{-12}\ \mathrm{W\,m^{-3}}$) and net parallel ICW transfer far smaller ($\sim 10^{-15}\text{--}10^{-14}\ \mathrm{W\,m^{-3}}$). Our corrected pipeline confirms that E8 is dominated by intermittent stochastic heating ($Q_{\rm SH}(c_2=0.35) = 4.16\times 10^{-12}$, $Q_{\rm SH}(c_2=0.70) = 5.87\times 10^{-13}$ vs. $\varepsilon_{\rm LET} = 4.65\times 10^{-13}\ \mathrm{W\,m^{-3}}$), has severe SPAN-I heat-shield truncation (`fov160 = 0.26`, `20.8%` edge-bin flux), and sits on a knife-edge cyclotron marginal-stability threshold ($A_{\rm crit} \approx 3.86$). However, our time-averaged L2 VDFs and 55.92-s block fits yield $|Q_{\rm ICW}| \approx 3.4\text{--}9.6\times 10^{-13}\ \mathrm{W\,m^{-3}}$ (not $10^{-15}\text{--}10^{-14}\ \mathrm{W\,m^{-3}}$), so we explicitly do not claim reproduction of Bowen et al. (2025)'s E8 ICW amplitude. Our new contribution goes beyond E8 by showing that across `15` clean-FOV sub-Alfvénic streams in E10–E25 (especially the `8` streams with $A_{\rm L3} < 1.85$), proton cyclotron heating is robustly positive across all three VDF models (`11/15` overall; `7/8` at $A_{\rm L3} < 1.85$) and supplies a substantial share of the local cascade budget (median $Q/\varepsilon_{\rm LET} = 0.45\text{--}0.47$, exceeding $Q_{\rm SH}(c_2=0.70)$ by $3\text{--}7\times$ in low-anisotropy streams).
- **Bowen et al. (2020b, 2022, 2024a) & Shankarappa et al. (2024, 2026) in super-Alfvénic wind:** Our E1 benchmark recovers Bowen et al. (2020b)'s outward EM phase speed (`21/21` HQ blocks, $v_{\rm ph}/v_A = +0.98$), and we extend direct EM outward-propagation verification into the sub-Alfvénic corona on `15/17` E8–E25 streams (`147/151 = 97.4%` HQ blocks outward, median $v_{\rm ph}/v_A = +0.80$). Our measured Santolík SVD angles ($\theta_{kB} = 5.0^\circ\text{--}10.1^\circ$, median $6.5^\circ$) match Shankarappa et al. (2024) and Zhao et al. (2026) ($88.4\%$ of LHWs at $\theta_{kB} < 10^\circ$), and our clean-FOV $Q_{\rm ICW}/\varepsilon_{\rm LET}$ range ($0.09\text{--}2.07$, median $0.45$) extends Bowen et al. (2022, 2024a)'s super-Alfvénic $0.1\text{--}1$ heating fractions into $M_A < 1$ plasma at $10.1\text{--}15.5\,R_\odot$.
- **Gautam et al. (2026, `DOI: 10.3847/2041-8213/aec143`), Bandyopadhyay et al. (2026), Yerger et al. (2026), and Ervin et al. (2026 ApJL):** Our deduplicated 17-interval helicity slope $\sigma_c/\sigma_m = -1.84 \pm 0.16$ ($R_0^2 = 0.894$) agrees qualitatively with Gautam et al. (2026)'s $-2.42 \pm 0.08$ ($R_0^2 = 0.69$), while directly evaluating the proton and $\mathrm{He}^{2+}$ VDF integrals that Gautam et al. (2026), Bandyopadhyay et al. (2026), and Ervin et al. (2026 ApJL) did not compute—and flagging that Gautam et al.'s Fig. 1 example (`E12_Gautam26`) fails their own `fov160 >= 0.60` filter (`fov160 = 0.18`). In `8/15` clean-FOV streams (mostly higher-anisotropy $A_{\rm L3} \ge 1.81$), velocity-space $dQ/dv_\parallel$ exhibits the bipolar cooling-fast / heating-slow structure predicted by Yerger et al. (2026) cyclotron breaking.
- **Earlier Physics Commons submissions `#10425` and `#11924`:** Compared with `#11924`, this revision bundles the complete raw-CDF reduction script (`reduce_psp_cdf.py`) and 114-file SHA-256 manifest (`raw_manifest_sha256.json`), fixes the $1.66\text{--}1.86\times$ wavelet PSD inflation and single-slice 1-count/core-masking VDF bugs (cutting biased $A_{\rm core}$ values from `5.03–10.08` down to `3.47–4.47`, restoring `E22_PeriIso`, `E23_FastPCH`, `E22_PeriAniso`, `E25_FastSub`, and `E17_HighBeta` to three-model-consistent positive heating, and reducing `E8_Bowen25` and `E12_Gautam26` emission by `3.3x` and `2.2x`), withdraws unsupported claims (E8 benchmark reproduction, E8 EM verification, `2%` smoothing bound, double-counting of `E8_Ervin26`), and cleanly separates wave-power sampling CIs from VDF-model and FOV uncertainty.
