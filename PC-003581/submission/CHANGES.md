# Revision Summary for PC-003581 (Issue #11915, Comment 2)

This revision addresses all three reviewer requests from Issue #11915 Comment 2 (`2026-12-29T02:56:28Z`), plus an additional audit correction to the Forgan et al. (2015) Debye-Waller factor convention and strict source-list pruning. Every updated number is independently reproduced by `verify.py` (`python3 -W error verify.py`, exit code `0`, ~4.6 s, standard library + `numpy` + `scipy` only, zero external files or network calls).

---

## Request 1: Provenance, Extraction, Uncertainties, and Updated Bounds/Fit-Bias for Blackburn et al. (`arXiv:2310.18302`)

**Reviewer request:** Show where the Blackburn et al. inputs (`0.045`, `0.07`, `0.0024`, `0.012`, `0.055 r.l.u.`) come from—with figures, data, and uncertainties—since they do not appear in the text of `arXiv:2310.18302`, or remove dependent bounds, fit biases, and exclusion statements.

**What we changed:**
- We audited `papers/2310.18302/main.tex` and confirmed that none of those five numbers are stated numerically in the text; Sec. V only states the fitting protocol (fixed-center Gaussian on a sloping background with width capped $20\%$ above the observed CDW peaks).
- We replaced all five unverified inputs with **direct, reproducible pixel-level digitizations** from the arXiv source figures of `arXiv:2310.18302`, embedded verbatim in `verify.py` (`BLACKBURN_FIG3_CDW_L1`, `BLACKBURN_FIG4_KPDW_L1`, `BLACKBURN_FIG4_HCDW_L05`, `BLACKBURN_FIG6_H04_DIFF`, lines 59–121) and processed in `verify_block3` (lines 614–751) with full statistical, $\pm 0.5\text{ px}$ digitization, and peak-normalization error propagation:
  1. **Fig. 3 (`0KL_linecuts_191017.png`, bottom panel $\mathbf{Q}=(0,K,1)$, $16\text{ T}$, $n=16$ points with explicit error bars):** Linear tick calibration to $<0.0002\text{ r.l.u.}$ ($163.50\text{ px}/0.1\text{ r.l.u.}$) and $0.000\text{ cts/s}$ ($151.00\text{ px}/5\text{ cts/s}$). Weighted Gaussian + linear-background fit gives $A_{2P}^{3D} = 14.99 \pm 0.43\text{ cts/s}$, $K_0 = 1.68575 \pm 0.00007\text{ r.l.u.}$, $\sigma_{\rm meas}^{3D} = 0.00238 \pm 0.00007\text{ r.l.u.}$, and $+20\%$ width limit **$\sigma_{\rm fit}^{3D} = 0.00286 \pm 0.00009\text{ r.l.u.}$** (vs Chang et al. 2016 Table 1 deconvolved $+20\% = 0.00239\text{ r.l.u.}$).
  2. **Fig. 4 (`8panel_data_figure_cropped.png`, `K-PDW` $L=1$, $16\text{ T}$, $n=24$ unoccluded points):** Exact 5-tick calibration ($40.0\text{ px}/0.02\text{ r.l.u.} = 2000.0\text{ px/r.l.u.}$; also identifying the `"1.62"` label typo for `1.64` on the left CDW axis). The PDW panel frame spans $[1.7925, 1.8925] \pm 0.0005\text{ r.l.u.}$, establishing scan half-width **$W = 0.0500 \pm 0.0005\text{ r.l.u.}$** (replacing `0.055`). Linear-background empirical scatter is $0.247\text{ cts}$ (matching Fig. 3's explicit $0.232\text{ cts/s}$ within $6\%$), plus $\pm 0.5\text{ px} = \pm 0.094\text{ cts}$ digitization error.
  3. **Fig. 6 (`H0L_spike_check_diff_only.png`, $\mathbf{Q}=(h,0,0.4)$, $16\text{ T}-0\text{ T}$ difference, $n=60$ points with explicit error bars):** Linear tick calibration to $0.00018\text{ r.l.u.}$ and $0.0057\text{ cts}$ ($\pm 0.5\text{ px} = 0.0072\text{ cts}$ vs $0.258\text{ cts}$ median stat error). Fit to the $16\text{ T}-0\text{ T}$ 2D $a$-CDW peak ($h \le 1.760$) gives $\Delta A_{2P}^{2D,a} = 6.09 \pm 0.25\text{ cts/1000 mon}$, $h_0 = 1.69578$, $\sigma_{\rm meas}^{2D,a} = 0.00807 \pm 0.00032\text{ r.l.u.}$ ($\xi_a = 75.3 \pm 3.0\text{ \AA}$, $\chi^2_{\rm red}=1.59$), and $+20\%$ width limit **$\sigma_{\rm fit}^{2D,a} = 0.00968 \pm 0.00038\text{ r.l.u.}$** (replacing `0.012`). Cross-check with Fig. 4 top-right total $16\text{ T}$ peak ($9.04 \pm 0.57\text{ cts}$) directly verifies $\eta_{2P}(16\text{ T}) = 0.67 \pm 0.05$ (and Fig. 6 is already $16\text{ T}-0\text{ T}$ subtracted). Excluding the single-point misaligned-twin spike at $h=1.890$ yields 95% CL upper bounds on $I_{1P,\max}/\Delta I_{2P,\max}^{2D,a}$ for both zero-background and sloping linear-background fits.

| Quantity (Blackburn et al.) | Old Value (Unverified) | New Verified Value (Embedded Digitization) | Where Updated |
|---|---|---|---|
| 3D fit-width upper limit $\sigma_{\rm fit}^{3D}$ | `0.0024 r.l.u.` | **`0.00286 ± 0.00009 r.l.u.`** (Fig. 3 $+20\%$; Chang Table 1 $+20\% = 0.00239$) | `SOLUTION.md` Result §3, Deriv. §5; `verify.py` L620–631 |
| 2D $a$-CDW fit-width upper limit $\sigma_{\rm fit}^{2D,a}$ | `0.012 r.l.u.` | **`0.00968 ± 0.00038 r.l.u.`** (Fig. 6 $+20\%$; $\sigma_{\rm meas}=0.00807 \pm 0.00032$) | `SOLUTION.md` Result §3, Deriv. §5; `verify.py` L667–692 |
| Scan window half-width $W$ | `0.055 r.l.u.` | **`0.0500 ± 0.0005 r.l.u.`** (Fig. 4 frame `[1.7925, 1.8925]`) | `SOLUTION.md` Result §3, Deriv. §5; `verify.py` L634–639, L723 |
| 3D $16\text{ T}$ 95% CL UB $I_{1P}/I_{2P}^{3D}$ | `< 0.045` | **`< 0.0386 ± 0.0011`** (`<0.039`, Fig. 3 $+20\%$; `<0.0440 ± 0.0013` Chang; `<0.0245 ± 0.0007` 2D) | `SOLUTION.md` Result §3–4, Deriv. §5, §7.1; `verify.py` L640–664, L959 |
| 2D $a$-axis 95% CL UB $I_{1P}/\Delta I_{2P}^{2D,a}$ | `≲ 0.07` (assumed $\eta=0.65$) | **`< 0.0687 ± 0.0028`** (zero-bg) / **`< 0.1175 ± 0.0048`** (lin-bg) at $\sigma=0.00968$ (already $16\text{ T}-0\text{ T}$; verified $\eta_{2P}=0.67\pm 0.05$) | `SOLUTION.md` Result §3–4, Deriv. §5, §7.2; `verify.py` L680–720, L980 |
| Single-Gaussian fit bias ($A_{\rm fit}$ vs $+1.000$ ring) | 3D: `-0.875` to `-0.540`; 2D: `-0.458` to `-0.012` | On verified $W=\pm 0.050$ ($\xi_v=21\text{--}31\text{ \AA}$): **3D Fig. 3:** `-0.866` to `-0.541` (Chang `-0.874` to `-0.577`); **2D Fig. 6:** `-0.530`, `-0.250`, `-0.065` ($28\text{ \AA}$), `+0.094` ($31\text{ \AA}$) | `SOLUTION.md` Result §3, Deriv. §5; `verify.py` L722–743 |
| $G_v(16\text{ T})/\sigma_{\rm meas}^{3D}$ | `18.3` | **`15.4`** ($\sigma_{\rm meas}^{3D}=0.00238\text{ r.l.u.}$) | `SOLUTION.md` Result §2, Deriv. §5; `verify.py` L631 |

---

## Request 2: Reconciling the Dipolar Halo Model with Edkins et al. (`arXiv:1802.04673`) Fig. 5 Calibration

**Reviewer request:** Reconcile the dipolar halo model (which vanishes at $\mathbf{P}$) with its calibration from Edkins et al. Fig. 5 using the non-dipolar width; either fit the model's own line shape directly to Edkins Fig. 5 and update $B_{\max}$, $B_{\rm opt}$, and Bi-2212 predictions, or show why the old calibration is valid.

**What we changed:**
- **Proved the previous mixed calibration was invalid (`verify.py` L351–369):** Computing the exact 2D-Gaussian momentum-resolution merge threshold of the dipolar meron ring gives $w_{\rm crit} = \sigma_{\rm res}\xi_v = 0.56$ ($0.77\,q^*$), at which point the merged amplitude HWHM is **$2.100/\xi_v$ — $2.84\times$ wider** than the non-dipolar $m=0$ HWHM ($0.740/\xi_v$). Thus $\xi_v$ for a dipolar halo cannot be taken from the $m=0$ width formula.
- **Exact vector extraction of Edkins Fig. 5A–D (`verify.py` `EDKINS_FIG5_DATA`, L123–167):** Extracted all $4 \times 30 = 120$ exact square STM markers directly from `Fig5_web.pdf` (stream 0, $\Delta q = 0.00966\text{ r.l.u.}$) minus the plotted gray background curve (RMS residual $\le 4.4/1600$). Unconstrained 2-Gaussian fits reproduce Edkins' parameters ($\text{RMS}=81.90$, mean $|A_{1P}/A_{2P}|=0.930 \pm 0.111$, $\sigma_{2P}/\sigma_{1P}=1.87 \pm 0.15$, 2D-int $0.270 \pm 0.069$). An independent $2Q_P$-only non-dipolar anchor yields $\xi_v = 21.94 \pm 1.97\text{ \AA} \implies B_{\max} = 40.3\text{ T}$.
- **Self-consistent finite-field Wigner-Seitz fits of BOTH $m=1$ (dipolar) and $m=0$ (non-dipolar) line shapes (`verify.py` L406–582; `SOLUTION.md` Result §2, Deriv. §4.2, §8):**

| Parameter / Prediction | Old Mixed Calibration | New **Model A1–A3** (Self-Consistent Dipolar $m=1$: $W=0$ / FOV $0.0059$ / strip $0.015$) | New **Model B** (Self-Consistent Non-Dipolar $m=0$, $W=0$) |
|---|---|---|---|
| Vortex core radius $\xi_v$ | `19.15 A` | **`28.00 / 28.50 / 27.50 ± 1.0 A`** | **`21.00 ± 1.0 A`** (matches $2Q_P$-only `21.94 ± 1.97 A`) |
| Reduced field at $8.25\text{ T}$, $b(8.25\text{ T})$ | `0.156` | **`0.333 / 0.345 / 0.321`** | **`0.187`** |
| Critical field $B_{\max}^{\rm meron}$ | `52.96 T` | **`24.77 ± 1.8 / 23.90 ± 1.7 / 25.67 ± 1.9 T`** | **`44.03 ± 4.2 T`** |
| Optimal incoherent field $B_{\rm opt}$ | `38.1 T` ($b=0.72$, $5.50\times$) | **`17.83 / 17.21 / 18.49 T`** ($b=0.72$, $2.03\text{--}2.22\times$) | **`30.82 T`** ($b=0.70$, $3.25\times$) |
| Coherent Abrikosov lattice optimum | `b=0.75` ($13.36\times$) | **`b=0.75`** (`18.6 / 17.9 / 19.3 T`, $2.89\text{--}3.29\times$) | **`b=0.78`** (`34.3 T`, $12.91\times$) |
| Coupling ratio $C_\gamma = |2\gamma_1/\gamma_2|^2$ | `0.359` (dip) / `0.180` ($m=0$) | **`1.125 ± 0.224 / 1.068 ± 0.228 / 0.931 ± 0.195`** | **`0.173 ± 0.043`** |
| Fit quality (17 params, $n=120$) | Not fitted to Fig. 5 | RMS `99.98 / 93.90 / 92.76` (**$\Delta\text{AIC} = +36.7 / +21.7 / +18.7$** vs $m=0$) | **RMS `85.80`** (strongly preferred on Fig. 5) |
| Bi-2212 RSXS bulk $I_{1P}^{\max}/I_{2P}^{\rm tot}$ at $8.25\text{ T}$ | `0.028–0.075` | **`0.069–0.218`** ($\delta q^*=0.0187\text{--}0.0194\text{ r.l.u.}$) | **`0.138–0.367`** |
| Bi-2212 RSXS bulk $I_{1P}^{\max}/I_{2P}^{\rm tot}$ at $15\text{ T}$ | Not listed | **`0.069–0.159`** ($\delta q^*=0.0230\text{--}0.0233\text{ r.l.u.}$) | **`0.217–0.434`** |
| Bi-2212 RSXS bulk $I_{1P}^{\max}/I_{2P}^{\rm tot}$ at $25\text{ T}$ | `0.058–0.097` ($3.96\times$) | **A1/A2: `0` ($b>1$, $d$-SC extinguished)**; **A3 ($b=0.974$): `0.004–0.007`** ($0.50\times$) | **`0.163–0.271`** ($2.97\times$) |
| Correlation-length inversion contrast | `20.25x` vs `19.38x` | Updated from exact 120-pt vector markers: **`21.93x` vs `21.52x`** (RMS ratio `0.519` Bi-2212 vs `0.465–0.533` Sr-LBCO) | Same (Block 4, `verify.py` L781–796) |

---

## Request 3: Composite PDW-Induced CDW vs Independent CDW Scope Qualification & Bound Changes

**Reviewer request:** State in the headline results that the intrabilayer quadrature rule and the YBCO/Bi-2212 conclusions built on it hold only if the observed CDW is the composite order induced by the PDW rather than an independent order (Blackburn et al. Sec. VI), and quantify how the bounds change otherwise.

**What we changed:**
- Added an explicit **Headline Scope Qualification** at the very top of `SOLUTION.md` (`## Result`), expanded `## Derivation` (§1, §2, §3, §7.1, §7.2, §8), and implemented full independent-CDW comparisons in `verify.py` (`verify_block1` L220–228 and `verify_block5` L950–995):
  1. **Unrelated independent CDW (Blackburn Sec. VI):** If $\mathbf{Q}_{\rm CDW} \neq 2\mathbf{P}$, scans at $\mathbf{Q}_{\rm CDW}/2$ place no bound on a PDW elsewhere in reciprocal space.
  2. **Independent $2P$ CDW coupled at $\mathbf{Q}_{\rm CDW}=2\mathbf{P}$ without quadrature — In-phase bilayer $1P$ ($100\%$ $B_3$):**
     - Allowed at $L=0$ ($|F_{\rm bi}(0)|^2 = 4$, $2\times$ quadrature), but suppressed at YBCO $L=\pm 1$ ($|F_{B_3}/F_{B_1}|^2 = 0.112$ at Vinograd $L=-1$ and $0.163$ at Blackburn $L=+1$ due to Ba $\cos^2(2\pi z_{\rm Ba})=0.149$ vs $\sin^2=0.851$).
     - **Relaxes 3D in-phase bounds** relative to Composite Scenario A by **$2.12\times$** in Vinograd ($<0.38/0.69/0.89$ vs $0.18/0.33/0.42$) and **$1.75\times$** in Blackburn ($<0.41/0.76/0.98$ vs $0.24/0.43/0.56$), leaving $|\rho_{1P}|/|\rho_{2P}^{3D}| \sim 0.50$ unexcluded in flat and Kohn regimes.
     - In Bi-2212, produces an extinction node at **$L_{\rm node}=4.61$** ($|F|^2=0.0057$ at $L=4.5$, at the Cu-$L_3$ limit $L_{\max}=4.54$).
  3. **Independent $2P$ CDW without quadrature — Antiphase bilayer $1P$ ($100\%$ $B_1$):**
     - Strictly forbidden at $L=0$ (eliminating the $L=0$ $2P$-free channel!), while doubling $B_1$ intensity at $L=\pm 1$.
     - **Tightens 3D in-phase bounds** relative to Composite Scenario A by **$\sqrt{2}=1.414\times$** to $<0.13/0.23/0.30$ (Vinograd) and $<0.17/0.31/0.39$ (Blackburn), and by **$\sqrt{2 R_L} = 6.01\times$** (Vinograd) and **$4.49\times$** (Blackburn) relative to Composite Scenario B if $1P$ also avoids $\mathbb{Z}_2$ $c$-axis decoherence.
     - In Blackburn Fig. 6 2D $a$-axis ($16\text{ T}-0\text{ T}$), removing quadrature doubles predicted $I_{1P}/\Delta I_{2P}^{2D,a}$ (`geom/L` $0.374 \to 0.747$), and matching $\xi_L=8\text{ \AA}$ increases it **$3.43\times$** (`geom/L` $1.284$), pushing flat-optical predictions ($0.109\text{--}0.388$) above the verified $0.069$ zero-bg bound unless $1P$ is dipolar-split or Kohn-suppressed.
     - In Bi-2212, peaks at $L=4.5$ ($|F|^2=3.9943$) instead of vanishing there, making the $L\approx 2.3$ vs $4.5$ Cu-$L_3$ comparison a direct discriminator.

---

## Additional Verification Corrections Found During Audit

1. **Forgan et al. (2015) Table 1 Debye-Waller factor convention (`verify.py` L825–874):** Corrected the amplitude Debye-Waller factor to $\sqrt{\text{DW}} = \exp[-\frac{1}{2}(\alpha(Q_x^2+Q_y^2)+\beta Q_z^2)]$ (since Forgan Table 1 defines $\exp[-\alpha(Q_x^2+Q_y^2)-\beta Q_z^2]$ as multiplying *intensities*). Updated $|F(\mathbf{Q}_{1P})/F(\mathbf{Q}_{2P})|^2$: Vinograd `1.1570 -> 1.1369`, Blackburn 3D `1.2331 -> 1.2418`, Blackburn 2D `1.2364 -> 1.2843`; updated high-$L$ enhancements vs Vinograd `(0, 4.1635, -1)`: `(0, 0.1575, 6.5)` **`4.15x -> 3.47x`**, `(0, 0.1575, 7.0)` **`2.90x -> 2.44x`**; all Vinograd/Blackburn bound tables updated accordingly.
2. **Pruned `## Sources` (`SOLUTION.md`):** Restricted strictly to the 14 sources directly downloaded, opened, and audited in `/workspace/work/PC-003581/literature.md`, with complete arXiv IDs, DOIs, and URLs.
3. **Wigner-Seitz grid coverage near $B_{\max}$ (`verify.py` L505, L572):** Extended `b_grid` from `[0.04, 0.96]` to `[0.04, 0.99]` and set the extinction threshold strictly at `b >= 1.0` so Model A3 at $25\text{ T}$ ($b=0.974 < 1$) evaluates directly (`boost=0.50x`, bulk ratio `0.004–0.007`) rather than triggering the `b >= 1` branch.
