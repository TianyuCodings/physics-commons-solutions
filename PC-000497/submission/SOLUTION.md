# PC-000497 (PC-497): Quantitative Spectroscopic, Statistical, and Thermodynamic Observability Bounds for Solid Atomic Metallic Hydrogen

## Result

Five offline-verified bounds constrain pressure scales, optical identifiability, and diamond-anvil observability for **PC-497**:

1. **Theorem 1 ($(E-E_g)^{7/3}$ Law & Spectral Audit)**: In Hilberer et al.'s (2026) Timoshenko-Goodier model, $w=u^3/(1+u^2)^{3/2}$ yields $A=\frac{9}{7\ln 10}Ca\Delta E_+^{7/3}\gamma_1^{-1/3}[1+\frac{7}{27}(\Delta E/\gamma_1)^{2/3}+O(\Delta E/\gamma_1)]$ (0.19-2.13% error, 80-550 GPa). Homogeneous $\sqrt{A}$ fits bias $E_g$ by $+0.0389..+0.1082$ eV (cut 3.0-7.9x by $A^{3/7}$). On Zenodo `Fig1b` (10 UV)+`Fig1d` (18 TOR, 54 settings), raw baselines bias toward $A^{3/7}$ (22-27 of 28); floor-subtracted unsmoothed give 15-18 of 28 (UV 8-10/10, free-$p$ 9/10, med. 2.531; TOR inconclusive: 5-15/18, free-$p$ 8/18, med. 1.911).

2. **Theorem 2 (Single-Geometry Curvature & Closure)**: Splitting by geometry/OD (`SuppFig11b` by `run`: `OD=1` $N=35$ slope $-2.364, p=0.510$; `OD=2` $N=23$ slope $-2.735, p=0.506$) shows concave-up curvature is non-universal: `UV OD=1` is concave-down ($p=0.0227$), `TOR OD=2`/BEV are flat, and only `Run 3 TOR OD=1` is concave-up ($F=31.49, p=3.9\times10^{-5}$; flat $p=0.234$ on 307-461 GPa). Toroidal Runs 3 & 4 differ by $+0.021..+0.604$ eV; pooled $F=87.5$-105.9 mixes steep `Run 1 UV` with flatter `Run 3 TOR`. BIC-competitive closures span **553.5-641.6 GPa** (`Runs 1-3`, $N=99$) and **550.7-655.8 GPa** (`Runs 1-4`, $N=155$; envelope 486.5-691.9 GPa; $\gtrsim\pm50$ vs. $\pm6$ GPa).

3. **Theorem 3 (Conditional IIas->IIac Passivity Quantification of Hilberer 2026, CRLB & Al2O3)**: Hilberer et al. (2026) concluded optical evidence near 500 GPa appears incompatible with diamond transparency. Quantifying this via passivity ($R_{\rm int}\le1$, **assuming stressed type-IIas absorbance transfers to Dias & Silvera's CVD type-IIac anvils**, `arXiv:1610.01634`, `1703.03064`) gives $R_{\max}\le3.83\times10^{-3}$ at 642.6 nm (499 GPa; $\le4.72\times10^{-3}$ at 660 nm+28/24, $\ge99.45\%$ stray light), $3.38\times10^{-4}$ at 532 nm, and beveled ceilings $\le332.2/277.8/236.4$ GPa (R/G/B); reopening 642.6 nm without stray light needs $\kappa={\rm OD}_{\rm IIac}/{\rm OD}_{\rm IIas}\le0.0277$-0.0287 ($\ge34.8$-36.1x lower). Transfer-independent: CRLB $\sigma(\omega_p)=31.61$ eV (25.7x, 4-pt), 62.12 eV (17.7x, 2-pt), IR $\sigma(n_e)/n_e=38.3$-64.6%; 50 nm Al2O3 flips $R(1.93)-R(0.80)$ from $-0.0136$ to $+0.0106..+0.0239$.

4. **Theorem 4 (Metallized Skin & IR Pinch-Off)**: Above $P_{\rm close}=555.18$ GPa ($a=12$ um), $z_{\rm met}=a\eta^{1/3}/\sqrt{1-\eta^{2/3}}=4.276$ um at 577 GPa. Abeles Drude+Pauli-blocked interband extinction (TE11 0.0603 eV) hits OD=2 at 573.82 (nominal, $\min{\rm OD}(577)=2.41$, closed), 585.73 (clean, 1.33, open), 589.03 GPa (weak, 0.95, open); **all three close by 600 GPa** (2.93-3.99), supporting Hilberer et al.'s $>600$ GPa X-ray outlook.

5. **Result 5 (Scales, QMC+SSCHA & Observability)**: Eremets (2023)/Hilberer (2026) scales agree to $\le2.45$ GPa (415-505 GPa; molecular metals 415.5-418.0 H2, 450.2-451.4 D2). Monacelli (2023): **[562, 626] GPa (H)**, **[626, 697] GPa (D)**. Visible/660 nm Raman are blinded in both regimes; IR at 577 GPa is parameter-dependent in Regime I (~555 GPa, blinded by 600 GPa) and open for H in Regime II (590-656 GPa), so $>15$ keV X-rays & guarded transport are essential.

## Claim

partial result

## Which open part

Physics Commons **PC-497** asks: *(1) At what static pressure does low-temperature solid molecular-to-atomic metallic hydrogen form?* and *(2) Can reproducible measurements establish both metallic response and atomic character?*

This work does not synthesize atomic metallic hydrogen; it addresses the quantitative **dispute-resolution and experimental-observability subproblem** between QMC+SSCHA dissociation bounds (562-626 GPa H, 626-697 GPa D) and the diamond-anvil transparency limit of Hilberer et al. (*Nat. Commun.* **17**, 2644, 2026):
- **Prior-claim audit**: Quantifies Hilberer et al.'s (2026) conclusion that Dias & Silvera's (2017) optical evidence near 500 GPa appears incompatible with diamond transparency via an optical passivity bound (explicitly assuming stressed type-IIas absorbance transfers to Dias & Silvera's CVD type-IIac anvils, with sensitivity bounds), paired with transfer-independent Cramér-Rao and 3-layer Al2O3 audits.
- **Diamond ceiling & IR observability**: Audits single-geometry vs. pooled curvature and run-to-run systematics (`Run 3` vs. `Run 4`) across Hilberer et al.'s 26-513 GPa data, and quantifies post-closure IR pinch-off (573.8-589.0 GPa; universal blinding by 600 GPa).
- **Verification criteria**: Unifies 2023/2026 Raman scales, IR Fisher-information stoichiometry bounds, and probe observability regimes.

## Derivation

### 1. Timoshenko–Goodier Stress-Gradient Absorption Scaling, Tauc Bias, and Reproducible Raw-Spectrum Audit (Theorem 1)

In Hilberer et al. (2026, Methods Eqs. 1–2), two symmetric diamond anvils of culet radius $a$ under axial tip stress $P_s$ carry the axisymmetric Timoshenko–Goodier axial stress profile along the loading axis ($u = z/a \ge 0$),
$$\sigma_z(u) = P_s\left[1 - \frac{u^3}{(1 + u^2)^{3/2}}\right],$$
and indirect-bandgap Macfarlane–Roberts absorption $\alpha(E, \sigma_z) = \min\bigl(C(E - E_g(\sigma_z))_+^2, \alpha_{\max}\bigr)$ with $C = 5000\text{ cm}^{-1}\text{eV}^{-2}$ and $\alpha_{\max} = 3500\text{ cm}^{-1}$, yielding two-anvil decadic absorbance
$$A(E, P_s, a) = \frac{2 a}{\ln 10}\int_0^{\infty} \alpha\!\left(E, \sigma_z(u)\right)\,du.$$

**Exact coordinate transformation.** Introducing the dimensionless stress-drop variable
$$w(u) = \frac{u^3}{(1 + u^2)^{3/2}} \in [0, 1) \iff u(w) = \frac{w^{1/3}}{\sqrt{1 - w^{2/3}}}, \qquad \frac{du}{dw} = \frac{1}{3}\,w^{-2/3}(1 - w^{2/3})^{-3/2},$$
absorption for $E \in (E_g(P_s), E_g(0))$ terminates at the unique root $w_* \in (0, 1)$ of $E_g(P_s(1 - w_*)) = E$. Substituting $w = w_* s^3$ ($s \in [0, 1]$, $\tfrac{1}{3} w^{-2/3} dw = w_*^{1/3} ds$) removes the $w^{-2/3}$ endpoint singularity identically:
$$A(E, P_s, a) = \frac{2 a}{\ln 10}\,w_*^{1/3}\int_0^1 \frac{\alpha\!\left(E, P_s(1 - w_* s^3)\right)}{\left(1 - w_*^{2/3} s^2\right)^{3/2}}\,ds.$$
48-point Gauss–Legendre quadrature matches direct `scipy.integrate.quad` over $z \in [0, z_{\max}]$ to relative error $2.84 \times 10^{-6}$ ($100\text{ GPa}$), $9.38 \times 10^{-7}$ ($300\text{ GPa}$), and $5.32 \times 10^{-7}$ ($495\text{ GPa}$).

**Closed-form two-term threshold asymptotic.** Near threshold ($\Delta E = E - E_g(P_s) > 0$, $\Delta E < \sqrt{\alpha_{\max}/C} = 0.837\text{ eV}$), expand $E_g(P_s(1-w)) = E_g(P_s) + \gamma_1 w + O(w^2)$ with $\gamma_1 = P_s |dE_g/dP_s|$ and $w_* = \Delta E/\gamma_1 + O((\Delta E/\gamma_1)^2)$. Expanding $(1 - w^{2/3})^{-3/2} = 1 + \frac{3}{2} w^{2/3} + O(w^{4/3})$ places the leading geometric correction at order $w_*^{2/3}$ (larger than the $O(w_*)$ band-curvature term):
$$\int_0^{w_*} \left(1 - \frac{w}{w_*}\right)^2 \frac{1}{3} w^{-2/3}\left(1 + \frac{3}{2} w^{2/3}\right)dw = \frac{1}{3} B\!\left(\frac{1}{3}, 3\right) w_*^{1/3} + \frac{1}{6}\,w_* = \frac{9}{14}\,w_*^{1/3} + \frac{1}{6}\,w_*.$$
Multiplying by $\frac{2 C a}{\ln 10} \Delta E^2$ gives the two-anvil prefactor $\tfrac{9}{7}$ and second-term ratio $\frac{1/6}{9/14} = \tfrac{7}{27}$:
$$A(E, P_s, a) = \frac{9}{7\ln 10}\,C\,a\,\frac{\Delta E^{7/3}}{\gamma_1^{1/3}}\left[1 + \frac{7}{27}\left(\frac{\Delta E}{\gamma_1}\right)^{2/3} + O\!\left(\frac{\Delta E}{\gamma_1}\right)\right].$$
Across $80\text{–}550\text{ GPa}$, this two-term formula agrees with the full integral to $0.19\%\text{–}2.13\%$ at $\Delta E = 0.30\text{ eV}$ ($0.37\%\text{–}3.97\%$ at $\Delta E = 0.45\text{ eV}$). Inverting at fixed optical density $A_0$ yields the culet-radius shift
$$E_{\mathrm{OD}=A_0}(P_s, a) - E_g(P_s) \simeq \left(\frac{7\ln 10}{9}\,\frac{A_0}{C a}\right)^{3/7} \gamma_1(P_s)^{1/7},$$
which shifts iso-OD energies systematically across Hilberer et al.'s three culet radii ($a = 35, 10, 12\,\mu\text{m}$).

**Model Tauc bias.** Because $A(E) \propto (E - E_g)^{7/3}$ in the model, $A(E)^{1/2} \propto (E - E_g)^{7/6}$ is strictly convex ($\frac{d^2}{dE^2}(E-E_g)^{7/6} = \frac{7}{36}(E-E_g)^{-5/6} > 0$), so any linear regression of $A^{1/2}$ on $E$ over a positive unsaturated window intersects the $E$-axis strictly above $E_g(P_s)$. Numerical evaluation of the integral gives biases of **$+0.0389$ to $+0.0751\text{ eV}$** on $A \in [0.10, 1.0]$ ($\alpha_{\max} = 3500\text{ cm}^{-1}$, $\Delta E_{\rm hi} \le 0.711\text{ eV} < 0.837\text{ eV}$) and **$+0.0579$ to $+0.1082\text{ eV}$** on unsaturated $A \in [0.25, 2.0]$, whereas $A^{3/7}$ cuts the bias $3.0\text{–}7.9\times$ (to $+0.0061\text{–}0.0220\text{ eV}$).

**Baseline-convexity confound (analytical proof).** When testing $A^{3/7}$ vs. $A^{1/2}$ on raw experimental absorbance spectra $A_{\rm raw}(E) = b + K(E - E_g)^2$ containing an unsubtracted positive baseline $b > 0$ (as present in `Fig1d`, where transparent-region baselines reach $A_{\rm bg} \approx 0.1\text{–}0.62$), even a pure homogeneous $p = 2$ edge yields a strictly convex square root:
$$\frac{d^2}{dE^2}\sqrt{b + K(E - E_g)^2} = \frac{b K}{\bigl(b + K(E - E_g)^2\bigr)^{3/2}} > 0.$$
Consequently, fitting $A_{\rm raw}^{3/7}$ vs. $A_{\rm raw}^{1/2}$ without subtracting $b$ systematically favors $A^{3/7}$ and inflates the apparent exponent $p$ even when the true exponent is $p = 2$ (verified numerically: for pure $p = 2$ with $b = 0.25$ on $A_{\rm raw} \in [0.30, 2.00]$, $R^2(A^{1/2}) = 0.996993 < R^2(A^{3/7}) = 0.998485$, $\Delta R^2 = +0.001492$).

**Reproducible raw-spectrum $R^2$ sensitivity audit (`hilberer2026_spectra.npz`).** We package the verbatim Zenodo `Fig1b` (17 UV spectra, $26\text{–}150\text{ GPa}$), `Fig1c` (16 VIS beveled spectra, $220\text{–}328\text{ GPa}$), and `Fig1d` (24 VIS toroidal spectra, $234\text{–}513\text{ GPa}$) spectra in `hilberer2026_spectra.npz` and compute every $R^2$ directly in `verify.py`. On the 28-spectrum high-pressure subset (`Fig1b` UV $88\text{–}150\text{ GPa}$, $N=10$; `Fig1d` TOR $307\text{–}513\text{ GPa}$, $N=18$), we select the contiguous rising edge between the transparent-region minimum ($E \ge 3.2\text{ eV}$ for UV, $E \ge 1.25\text{ eV}$ for VIS/NIR) and the first crossing of $A_{\rm hi}$ across 9 absorbance windows, 3 Savitzky–Golay order-2 smoothing widths (`0` [raw], `21`, `51` pts; UV capped at `11` because `Fig1b` has 512 wavelength samples vs. 5324 in `Fig1d`), and 2 baseline modes (`none` vs. `floor_med`, subtracting the median of $\pm 10$ UV / $\pm 15$ VIS samples around the transparent minimum):

| Baseline mode | Smooth (pts) | Window $[A_{\rm lo}, A_{\rm hi}]$ | UV wins ($/10$) | UV $\overline{\Delta R^2}$ | TOR wins ($/18$) | TOR $\overline{\Delta R^2}$ | Total (of 28) | Med. $p$ (UV / TOR) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `none` | 0 (raw) | $[0.15, 1.50]$ | 10/10 | $+0.004970$ | 13/18 | $+0.001809$ | **23** | 4.999 / 3.446 |
| `none` | 0 (raw) | $[0.20, 2.00]$ | 10/10 | $+0.003653$ | 17/18 | $+0.002205$ | **27** | 4.591 / 3.509 |
| `none` | 0 (raw) | $[0.25, 2.00]$ | 10/10 | $+0.002688$ | 15/18 | $+0.001736$ | **25** | 4.383 / 3.065 |
| `none` | 0 (raw) | $[0.30, 2.00]$ | 10/10 | $+0.002216$ | 15/18 | $+0.001560$ | **25** | 3.704 / 3.267 |
| `none` | 0 (raw) | $[0.50, 2.00]$ | 9/10 | $+0.000910$ | 14/18 | $+0.000725$ | **23** | 3.462 / 3.921 |
| `none` | 0 (raw) | $[0.50, 3.00]$ | 5/10 | $+0.000004$ | 17/18 | $+0.001232$ | **22** | 2.276 / 3.477 |
| `none` | 21 (UV 11) | $[0.25, 2.00]$ | 10/10 | $+0.002706$ | 16/18 | $+0.001889$ | **26** | 4.385 / 3.194 |
| `none` | 51 (UV 11) | $[0.20, 2.00]$ | 10/10 | $+0.003656$ | 18/18 | $+0.002615$ | **28** | 4.644 / 3.883 |
| `none` | 51 (UV 11) | $[0.25, 2.00]$ | 10/10 | $+0.002706$ | 18/18 | $+0.002237$ | **28** | 4.385 / 3.472 |
| `floor_med` | 0 (raw) | $[0.15, 1.50]$ | 10/10 | $+0.002148$ | 5/18 | $+0.000328$ | **15** | 3.128 / 1.853 |
| `floor_med` | 0 (raw) | $[0.20, 2.00]$ | 10/10 | $+0.001741$ | 8/18 | $+0.000615$ | **18** | 2.848 / 1.821 |
| `floor_med` | 0 (raw) | $[0.25, 2.00]$ | 10/10 | $+0.001441$ | 8/18 | $+0.000555$ | **18** | 2.862 / 1.976 |
| `floor_med` | 0 (raw) | $[0.30, 2.00]$ | 8/10 | $+0.001080$ | 10/18 | $+0.000434$ | **18** | 2.848 / 2.181 |
| `floor_med` | 0 (raw) | $[0.50, 2.50]$ | 5/10 | $-0.000146$ | 12/18 | $+0.000425$ | **17** | 2.182 / 3.020 |
| `floor_med` | 0 (raw) | $[0.50, 3.00]$ | 3/10 | $-0.000929$ | 15/18 | $+0.000797$ | **18** | 1.760 / 3.130 |
| `floor_med` | 51 (UV 11) | $[0.20, 1.50]$ | 10/10 | $+0.001630$ | 10/18 | $+0.000575$ | **20** | 3.039 / 2.306 |

Full 54-row grid output is printed by `verify.py`. Three conclusions follow unambiguously:
1. Without baseline subtraction and without smoothing (`bg=none, smooth=0`), counts span **22 to 27 of 28** and never reach all 28; all 28 spectra favor $A^{3/7}$ **only** under heavy `smooth=51` filtering without baseline subtraction at `[0.20, 2.00]`/`[0.25, 2.00]`, where unsubtracted baselines artificially push fitted exponents to $p_{\rm med} \approx 3.5\text{–}4.6$.
2. With baseline subtraction (`bg=floor_med`), total wins drop to **15 to 18 of 28** unsmoothed (**15 to 20 of 28** across all smoothing widths). Fitting a free-baseline power law $A(E) = b + K(E - E_g)_+^p$ directly on $A_{\rm sub} \in [0.05, 2.00]$ confirms the same split: $p = 7/3$ beats $p = 2$ on **9/10 UV ($88\text{–}150\text{ GPa}$)** spectra (median free-$p = 2.531$, IQR $[2.363, 3.156]$), but on only **8/18 toroidal ($307\text{–}513\text{ GPa}$)** spectra (median free-$p = 1.911$, IQR $[1.547, 4.384]$).
3. On the remaining Zenodo spectra outside the 28-spectrum subset, low-pressure `Fig1b` UV ($26\text{–}80\text{ GPa}$, $N=7$, where spectra roll over near $A \le 2$) gives `2/7` raw and `1/7` floor-subtracted at `[0.20, 2.00]`, while `Fig1c` beveled VIS ($284\text{–}328\text{ GPa}$, $N=8$) gives `6/8` raw and `6/8` floor-subtracted at `[0.25, 1.50]`.

Accordingly, the analytical $(E - E_g)^{7/3}$ scaling and Tauc-bias derivation stand as proved properties of Hilberer et al.'s Timoshenko–Goodier model, while empirical discrimination in raw spectra splits cleanly by regime: baseline-controlled UV spectra ($88\text{–}150\text{ GPa}$) exhibit super-quadratic edges ($p \gtrsim 7/3$), whereas high-pressure toroidal VIS spectra ($307\text{–}513\text{ GPa}$) do not reliably discriminate $p = 7/3$ from $p = 2$.

---

### 2. Per-Series vs. Pooled-Geometry Curvature Audit and Closure Envelope (Theorem 2)

Converting axial stress $P_s$ to mean pressure $P_m = P_s(1 + 2\delta)/3$ ($\delta = 0.6 \pm 0.05$) and diamond density $\rho(P_m)$ via Hilberer et al.'s Vinet equation of state ($V_0 = 3.4178\text{ cm}^3/\text{mol}$, $K_0 = 443.3\text{ GPa}$, $K_0' = 3.7$, $M_{\rm C} = 12.011\text{ g/mol}$, $\rho_0 = 3.51425\text{ g/cm}^3$):

**2a. $\delta$-invariance on Hilberer et al.'s $N=25$ beveled fit.** Anchoring $E_g(\rho) = 5.47 - s(\rho - \rho_0)$ on the $N = 25$ `Fig4a` points ($P_s \le 328\text{ GPa}$) gives $P_{\rm close}^{\rm dia} = 551.22, 553.86, 556.40, 558.85, 561.21\text{ GPa}$ across $\delta = 0.50, 0.55, 0.60, 0.65, 0.70$ (unconstrained: $547.34\text{–}552.18\text{ GPa}$; Hilberer's `Absorption_model_simulation.py` uses $\rho_0 = 3.517$ giving $555.18\text{ GPa}$). Thus $\delta$ uncertainty cancels to $\pm 5\text{ GPa}$.

**2b. Per-series single-geometry curvature audit (zero cross-geometry or OD pooling).** Hilberer et al. (SI Supplementary Table 1, p. 16) conducted four distinct optical runs using electronic-grade type-IIas synthetic diamond anvils: Run 1 ($70\,\mu\text{m}$ beveled, UV, $26\text{–}160\text{ GPa}$), Run 2 ($20\,\mu\text{m}$ beveled, VIS, $220\text{–}328\text{ GPa}$), Run 3 ($24\,\mu\text{m}$ toroidal, VIS, $234\text{–}513\text{ GPa}$, with the top four pressures $474\text{–}513\text{ GPa}$ linearly extrapolated from membrane pressure above the $460\text{ GPa}$ Raman-suppression limit and anchored by Re-XRD $523 \pm 13\text{ GPa}$; SI Fig. 9), and Run 4 (`SuppFig11b.xlsx`, identical $24\,\mu\text{m}$ toroidal geometry, reversing $265\text{–}446\text{–}268\text{ GPa}$, Raman-calibrated throughout). `SuppFig11b.xlsx` labels 35 rows as `OD1` (`20 compression + 15 decompression`) and 23 rows as `OD2` (`13 compression + 10 decompression`) in its `run` column; these must be fitted separately. Fitting every individual single-geometry, single-OD series separately ($E$ vs. $\rho$ at $\delta = 0.6$; note `Run 2 BEV OD=2` has only $N=1$ point at $327\text{ GPa}$):

| Single-Geometry Series | $N$ | Linear slope ($\text{eV}/(\text{g/cm}^3)$) | Quad. coeff. $c_2$ | $F(1, N-3)$ | $t$ | $p$-value | Shape |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `Run 1 Fig1e UV OD=1` ($a=35, 26\text{–}150$) | 17 | $-2.7897 \pm 0.0485$ | $-0.7377$ | 6.56 | $-2.56$ | $2.27 \times 10^{-2}$ | **Concave-down** |
| `Run 1 Fig3c UV OD=1` ($a=35, 26\text{–}160$) | 19 | $-2.9702 \pm 0.1003$ | $-1.8239$ | 13.47 | $-3.67$ | $2.07 \times 10^{-3}$ | **Concave-down** |
| `Run 1 Fig1e UV OD=2` ($a=35, 69\text{–}150$) | 12 | $-2.9407 \pm 0.0914$ | $+0.9885$ | 1.02 | $+1.01$ | $0.339$ | Flat |
| `Run 1 Fig4a UV Eg` ($a=35, 26\text{–}150$) | 17 | $-3.0234 \pm 0.0566$ | $-0.3765$ | 0.91 | $-0.95$ | $0.356$ | Flat |
| `Run 2 Fig1e BEV OD=1` ($a=10, 283\text{–}327$) | 8 | $-1.7439 \pm 0.2241$ | $-3.0763$ | 0.35 | $-0.59$ | $0.581$ | Flat |
| `Run 2 Fig4a BEV Eg` ($a=10, 284\text{–}328$) | 8 | $-1.2346 \pm 0.4922$ | $-2.6997$ | 0.05 | $-0.23$ | $0.830$ | Flat |
| `Run 3 Fig1e TOR OD=1` ($a=12, 286\text{–}513$) | 19 | $-1.8272 \pm 0.0736$ | $+1.4087$ | 31.49 | $+5.61$ | $3.90 \times 10^{-5}$ | **Concave-up** |
| — `TOR OD=1` ex-286 ($307\text{–}513$) | 18 | $-1.7142 \pm 0.0520$ | $+0.9322$ | 14.63 | $+3.83$ | $1.65 \times 10^{-3}$ | Concave-up |
| — `TOR OD=1` Raman-only ($286\text{–}461$) | 15 | $-2.0157 \pm 0.0916$ | $+1.6174$ | 11.02 | $+3.32$ | $6.12 \times 10^{-3}$ | Concave-up |
| — `TOR OD=1` Raman interior ($307\text{–}461$) | 14 | $-1.8628 \pm 0.0620$ | $+0.6226$ | 1.59 | $+1.26$ | $0.234$ | **Flat** |
| `Run 3 Fig1e TOR OD=2` ($a=12, 319\text{–}513$) | 17 | $-1.7725 \pm 0.0796$ | $-0.4548$ | 0.68 | $-0.83$ | $0.422$ | Flat |
| `Run 4 SuppFig11b OD=1` ($a=12, 265\text{–}446$) | 35 | $-2.3641 \pm 0.0286$ | $-0.1375$ | 0.44 | $-0.67$ | $0.510$ | Flat |
| — `SuppFig11b OD=1` dedup (unique $P$) | 34 | $-2.3743 \pm 0.0289$ | $-0.2400$ | 1.32 | $-1.15$ | $0.259$ | Flat |
| `Run 4 SuppFig11b OD=2` ($a=12, 333\text{–}446$) | 23 | $-2.7346 \pm 0.0874$ | $+0.7189$ | 0.46 | $+0.68$ | $0.506$ | Flat |
| — `SuppFig11b OD=2` dedup (unique $P$) | 22 | $-2.7560 \pm 0.0924$ | $+0.4994$ | 0.19 | $+0.44$ | $0.667$ | Flat |

Two critical findings emerge immediately:
1. **No universal single-geometry concave-up curvature**: Among all single-geometry series, `UV OD=1` is concave-down, `SuppFig11b OD=1` ($-2.364$) and `OD=2` ($-2.735$), `TOR OD=2` ($-1.773$), `UV OD=2`, `UV Eg`, `BEV OD=1`, and `BEV Eg` show no significant curvature, and **only `Run 3 TOR OD=1`** is clearly concave-up—driven by its $286\text{ GPa}$ entry point and its membrane-extrapolated $474\text{–}513\text{ GPa}$ tail (its Raman-calibrated interior $307\text{–}461\text{ GPa}$ is statistically flat, $p = 0.234$).
2. **Large run-to-run systematic between identical toroidal geometries**: Across overlapping pressures ($286\text{–}446\text{ GPa}$), `Run 4` (`SuppFig11b`) lies **$+0.021\text{ to }+0.256\text{ eV}$** (`OD=1`) and **$+0.124\text{ to }+0.604\text{ eV}$** (`OD=2`) above `Run 3` (`Fig1e TOR`), with much steeper slopes (`-2.364 / -2.735` vs. `-1.827 / -1.773`), even though both runs used nominally identical $24\,\mu\text{m}$ toroidal anvils and Ne medium (reflecting anvil-to-anvil stress-distribution, $\delta$, or sample-thickness / background variations).

**2c. Quantifying dependence on pooling different anvil geometries.** Comparing pooled subsets exposes how much of the apparent curvature comes from combining different runs/geometries:

| Pooled Dataset | $N$ | Linear slope | Quad. $c_2$ | RMSE $1 \to 2$ (eV) | $F(1, \mathrm{df}_2)$ | $t$ | $p$-value |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Beveled-only `UV+BEV Eg` ($P \le 328$) | 25 | $-2.9356$ | $+0.1636$ | $0.0578 \to 0.0550$ | $F(1,22) = 2.33$ | $+1.52$ | $0.142$ |
| Beveled-only `UV+BEV OD=1` ($P \le 327$) | 25 | $-2.7062$ | $+0.1201$ | $0.0387 \to 0.0364$ | $F(1,22) = 2.82$ | $+1.68$ | $0.107$ |
| `UV + Run 4 SF11b OD=1` (dedup, $P \le 446$) | 51 | $-2.5093$ | $+0.1938$ | $0.0444 \to 0.0325$ | $F(1,48) = 41.20$ | $+6.42$ | $5.72 \times 10^{-8}$ |
| `UV + Run 4 SF11b OD=2` (dedup, $P \le 446$) | 34 | $-2.2294$ | $+0.0141$ | $0.0701 \to 0.0701$ | $F(1,31) = 0.01$ | $+0.10$ | $0.920$ |
| Pooled `Fig3c OD=1` (Runs 1–3, $P \le 513$) | 46 | $-2.5285$ | $+0.5137$ | $0.1217 \to 0.0686$ | $F(1,43) = 92.35$ | $+9.61$ | $2.85 \times 10^{-12}$ |
| Pooled `Fig1e OD=1` (Runs 1–3, $P \le 513$) | 44 | $-2.5431$ | $+0.4742$ | $0.1092 \to 0.0577$ | $F(1,41) = 105.89$ | $+10.29$ | $6.29 \times 10^{-13}$ |
| Pooled `Fig1e OD=2` (Runs 1–3, $P \le 513$) | 30 | $-2.3690$ | $+0.5842$ | $0.0933 \to 0.0453$ | $F(1,27) = 87.46$ | $+9.35$ | $5.86 \times 10^{-10}$ |
| `Fig1e OD=1` + free per-geom intercepts | 44 | — | $+0.4604$ | $0.0889 \to 0.0400$ | $F(1,39) = 154.22$ | — | $3.96 \times 10^{-15}$ |
| `Fig1e OD=2` + free per-geom intercepts | 30 | — | $+0.5642$ | $0.0798 \to 0.0444$ | $F(1,25) = 55.93$ | — | $7.85 \times 10^{-8}$ |
| Culet-corrected `Fig1e Eg` (Runs 1–3) | 44 | — | — | — | $F(1,41) = 79.79$ | — | $3.62 \times 10^{-11}$ |

Allowing free additive per-geometry intercepts (or subtracting culet-radius shifts, or scanning $\delta \in [0.3, 1.0]$ where $F_{\min} = 70.64$) does **not** remove the pooled `Fig1e` curvature, proving it is not a mere constant vertical offset between runs. Rather, it reflects the **slope mismatch** between low-pressure beveled UV (`-2.79 / -2.94`) and high-pressure `Run 3` toroidal (`-1.83 / -1.77`)—whereas substituting `Run 4` (`SuppFig11b`) for `Run 3` weakens `OD=1` curvature by $2.5\times$ ($c_2 = +0.1938$) and **eliminates `OD=2` curvature completely** ($p = 0.920$).

**2d–2e. Exact Timoshenko–Goodier depth-integral inversions across pooled, subset, and single-geometry specifications.** Fitting anchored ($E_g(\rho_0) = 5.47\text{ eV}$) exact-integral models (`M1` linear $\rho$, `M2` Hencky $\ln(\rho/\rho_0)$, `M3` linear lattice strain $1 - (\rho_0/\rho)^{1/3}$, `M5` quadratic $\rho$) across four dataset combinations plus unanchored single-geometry linear inversions (`Run 3` alone, `Run 4` alone) gives the complete conditional closure envelope:

| Dataset & Scope | Model & Mode | RMSE (eV) | BIC | $C$ ($\text{cm}^{-1}\text{eV}^{-2}$) | $E_g(513)$ (eV) | $P_{\rm close}^{\rm dia}$ (GPa) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Runs 1–3 pooled ($N=99$)** | `M1` Linear $\rho$ (`FREE_C` / `FIXED_C5000`) | 0.1404 / 0.1424 | $-379.5$ / $-381.3$ | 3632 / 5000 | $+0.291$ / $+0.411$ | **553.5 / 572.0** |
| (`25 Fig4a Eg + 44 OD=1 + 30 OD=2`) | `M2` Hencky (`FREE_C` / `FIXED_C5000`) | 0.1355 / 0.1451 | $-386.5$ / $-377.6$ | 2723 / 5000 | $+0.429$ / $+0.662$ | **590.3 / 641.6** |
| | `M3` Linear strain (`FREE_C` / `FIXED_C5000`) | 0.1531 / 0.1630 | $-362.4$ / $-354.6$ | 2660 / 5000 | $+0.502$ / $+0.742$ | **613.3 / 674.5** |
| | `M5` Quadratic $\rho$ (`FREE_C` / `FIXED_C5000`) | **0.1233 / 0.1306** | **$-400.6$ / $-393.8$** | 2908 / 5000 | $+0.376$ / $+0.556$ | **576.0 / 608.4** |
| | `M1`–`M5` per-geometry $C$ (`GEOM_C`) | 0.1148 $\to$ 0.0664 | $-410.2 \to -513.9$ | 3 geom $C$'s | $+0.420 \to +0.820$ | **573.5 / 646.4 / 685.6 / no root** |
| **All 4 runs pooled ($N=155$)** | `M1` Linear $\rho$ (`FREE_C` / `FIXED_C5000`) | 0.1405 / 0.1441 | $-598.2$ / $-595.5$ | 2930 / 5000 | $+0.272$ / $+0.491$ | **550.7 / 585.0** |
| (`Runs 1–3 + SF11b dedup`) | `M2` Hencky (`FREE_C` / `FIXED_C5000`) | 0.1240 / 0.1400 | $-637.0$ / $-604.5$ | 2166 / 5000 | $+0.366$ / $+0.721$ | **577.6 / 655.8** |
| | `M3` Linear strain (`FREE_C` / `FIXED_C5000`) | 0.1347 / 0.1514 | $-611.3$ / $-580.3$ | 2139 / 5000 | $+0.437$ / $+0.793$ | **598.3 / 688.9** |
| | `M5` Quadratic $\rho$ (`FREE_C` / `FIXED_C5000`) | **0.1187 / 0.1328** | **$-645.5$ / $-615.8$** | 2198 / 5000 | $+0.345$ / $+0.648$ | **573.3 / 630.8** |
| **Beveled-only Runs 1–2 ($N=63$)** | `M1` / `M5` (`FREE_C`) | 0.0861 / 0.0777 | $-300.7$ / $-309.4$ | 2983 / 3472 | $+0.060$ / $-0.106$ | **521.0 / 500.7** (concave-down) |
| ($P_s \le 328\text{ GPa}$) | `M1` / `M5` (`FIXED_C5000`) | 0.0995 / 0.0842 | $-286.6$ / $-303.6$ | 5000 / 5000 | $+0.254$ / $-0.035$ | **548.1 / 508.9** (concave-down) |
| **UV + Run 4 SF11b ($N=102$)** | `M1` / `M2` / `M5` (`FREE_C`) | 0.0871 / 0.0893 / 0.0704 | $-488.6$ / $-483.5$ / $-527.5$ | 1887 / 1634 / 1702 | $+0.095$ / $+0.289$ / $+0.188$ | **525.7 / 562.8 / 541.8** |
| ($P_s \le 446\text{ GPa}$) | `M1` / `M2` / `M5` (`FIXED_C5000`) | 0.1040 / 0.1205 / 0.1002 | $-457.2$ / $-427.1$ / $-460.1$ | 5000 | $+0.566$ / $+0.823$ / $+0.651$ | **597.7 / 681.8 / 620.8** |
| **Unanchored single-geom linear** | `Run 3 TOR` alone ($N=36$, $C=5000$ / free) | 0.0726 / 0.0530 | — | 5000 / 1795 | — | **691.9 / 599.7** |
| (ZERO UV/beveled pooling) | `Run 4 SF11b` alone ($N=56$, $C=5000$ / free) | 0.1073 / 0.0390 | — | 5000 / 814 | — | **635.7 / 486.5** |

Thus the existing $26\text{–}513\text{ GPa}$ optical datasets **do not uniquely prove either linear closure at $555 \pm 6\text{ GPa}$ or universal intrinsic concave-up bending**; instead, they establish that the true systematic uncertainty on $P_{\rm close}^{\rm dia}$ from functional-form and run-to-run variations is **$\gtrsim \pm 50\text{ GPa}$** (an order of magnitude larger than $\pm 6\text{ GPa}$), spanning both Regime I ($\sim 555\text{ GPa}$) and Regime II ($\sim 590\text{–}656\text{ GPa}$).

---

### 3. Conditional IIas$\to$IIac Passivity Quantification of Hilberer et al. (2026), Cramér–Rao Bound, and 3-Layer $\mathrm{Al}_2\mathrm{O}_3$ Audit (Theorem 3)

**3a. Passivity quantification of Hilberer et al.'s transparency conclusion (explicit IIas $\to$ IIac transfer premise and sensitivity).** Hilberer et al. (*Nat. Commun.* **17**, 2644, 2026, Results & Discussion) already concluded that Dias & Silvera's (2017) reported visual observation and visible-band reflectance near $500\text{ GPa}$ fall deep within the opaque diamond-anvil regime and appear incompatible with diamond anvil transparency. Here we formalize Hilberer et al.'s conclusion into a quantitative optical passivity bound and audit its exact physical premise.

In a double-pass reflection measurement through one stressed diamond anvil (light enters through one anvil and returns back out through the same anvil, accumulating round-trip decadic absorbance $\mathrm{OD}_{\rm 2pass} = 2\,\mathrm{OD}_{\rm single\text{-}anvil}$, which for symmetric anvils equals the single-pass two-anvil transmission absorbance $\mathrm{OD}_{\rm two\text{-}anvil} = 2\,\mathrm{OD}_{\rm single\text{-}anvil}$ measured by Hilberer et al., 2026 — explicitly noted in Hilberer et al. Results: *"This evolution of transparency with pressure applies similarly to measurements in reflection, due to the dual light path through one anvil in this configuration"*, giving an exact path-length factor of $1$ between Hilberer's two-anvil $\mathrm{OD}_{\rm IIas}$ and Dias & Silvera's double-pass reflection attenuation), any passive sample behind the anvil satisfies $R_{\rm intrinsic}(\lambda) \le 1$, so
$$R_{\rm raw}(\lambda) = 10^{-\mathrm{OD}_{\rm 2pass}(\lambda, P_s)}\,R_{\rm intrinsic}(\lambda) + R_{\rm stray}(\lambda) \implies R_{\rm raw}^{\max}(\lambda)\big|_{R_{\rm stray}=0} = 10^{-\mathrm{OD}_{\rm 2pass}(\lambda, P_s)}.$$

**Explicit anvil-type premise (IIas $\to$ IIac transfer assumption).** Primary-source inspection establishes an essential distinction between the two diamond anvil types:
- Dias & Silvera report **CVD (chemical vapor deposition)-grown type-IIac** conic synthetic diamonds supplied by Almax easyLab with $28\text{–}30\,\mu\text{m}$ flat culets (`arXiv:1610.01634`, p. 3: *"type IIac conic synthetic diamonds (supplied by Almax Easy-Lab)"*; `arXiv:1703.03064`, Sec. III, p. 9: *"CVD (chemical vapor deposition) grown type IIac diamonds (supplied by Almax-Easylab)"*), additionally reactive-ion-etched by $\sim 5\,\mu\text{m}$ and vacuum-annealed.
- Hilberer et al. (2026, Results & Methods) measured **only electronic-grade Boehler–Almax type-IIas** synthetic diamond anvils from Almax easyLab (chosen specifically to minimize nitrogen/impurity absorption, and shown in `SuppFig11` to exhibit symmetric, reversible absorption on compression and decompression, pointing to intrinsic stressed-diamond indirect-bandgap closure rather than irreversible defect formation).

Because direct transmission spectra of stressed CVD type-IIac anvils up to $500\text{ GPa}$ have not been measured, applying Hilberer et al.'s type-IIas optical densities to Dias & Silvera's experiment **explicitly assumes that the stressed absorbance measured in electronic-grade type-IIas anvils carries over to CVD-grown type-IIac anvils** (up to geometric culet-radius scaling and a conservative cryogenic shift). While both grades are low-nitrogen synthetic type-IIa diamonds sharing the same intrinsic diamond lattice bandgap under $[100]$ tetragonal distortion, differences in growth method (CVD vs. HPHT/electronic-grade IIas), residual defect/dislocation densities, and flat vs. toroidal stress profiles mean the transfer assumption must be stated explicitly and tested for sensitivity.

Under this IIas $\to$ IIac transfer assumption, cross-checking directly against the verbatim raw `Fig1d` $499\text{ GPa}$ type-IIas spectrum in `hilberer2026_spectra.npz` (median $\pm 2\text{ nm}$: $2.896$ at $642.6\text{ nm}$, $2.464$ at $660.0\text{ nm}$, matching `direct_OD_TOR_a12` within $<0.01$; flat baseline $A_{\rm bg} = 0.483$ subtracted conservatively):
- At $642.6\text{ nm}$ (red): $\mathrm{OD}_{\rm raw} = 2.900$, $\mathrm{OD}_{\rm sub} = 2.416 \implies R_{\rm raw}^{\max} = 3.8337 \times 10^{-3}$ (**$224\times$ below** Dias & Silvera's $R_{\rm raw} = 0.8573 \pm 0.0347$, requiring parasitic stray light $R_{\rm stray}/R_{\rm raw} \ge 99.55\%$).
- Allowing a conservative $-0.05\text{ eV}$ cryogenic $300\text{ K} \to 5.5\text{ K}$ bandgap widening ($642.6 \to 660.0\text{ nm}$) and culet-radius path scaling $28/24$: $\mathrm{OD}_{\rm sub}(660\text{ nm}) \times \frac{28}{24} = 2.326 \implies R_{\rm raw}^{\max} = 4.7201 \times 10^{-3}$ (**$182\times$ below** $0.8573$, requiring $\ge 99.45\%$ stray light). Under the IIas $\to$ IIac transfer assumption, this quantitatively rules out even Silvera & Dias's (`arXiv:1703.03064`) 2-point red+IR fallback claiming $642.6\text{ nm}$ was unaffected by diamond absorption.
- At $532.0\text{ nm}$ (green): $\mathrm{OD}_{\rm raw} = 3.954$, $\mathrm{OD}_{\rm sub} = 3.471 \implies R_{\rm raw}^{\max} = 3.3832 \times 10^{-4}$ (**$1{,}980\times$ below** $0.6700$).
- Inverting $\mathrm{OD}_{\rm sub}(\lambda, P_s) \cdot \frac{28}{20} \le -\log_{10} R_{\rm DS}(\lambda)$ on Hilberer et al.'s beveled $20\,\mu\text{m}$ type-IIas spectra (adding $+10\text{ GPa}$ for $300\text{ K} \to 5.5\text{ K}$) yields transfer-conditional upper pressure ceilings of **$P_s \le 332.2\text{ GPa}$** (red, $322.2\text{ GPa}$ at $300\text{ K}$), **$\le 277.8\text{ GPa}$** (green, $267.8\text{ GPa}$ at $300\text{ K}$), and **$\le 236.4\text{ GPa}$** (blue, $226.4\text{ GPa}$ at $300\text{ K}$).

**Sensitivity to violating the IIas $\to$ IIac transfer assumption.** Parameterizing any hypothetical lower absorbance in CVD type-IIac relative to electronic-grade type-IIas by $\kappa \equiv \mathrm{OD}_{\rm IIac} / \mathrm{OD}_{\rm IIas}$, reopening Dias & Silvera's raw reflectance at $499\text{ GPa}$ with $R_{\rm stray} = 0$ and $R_{\rm intrinsic} \le 1$ requires $\kappa \le \kappa_{\max} = (-\log_{10} R_{\rm DS}) / \mathrm{OD}_{\rm IIas}$:

| Channel (at $P = 499\text{ GPa}$) | $\mathrm{OD}_{\rm IIas}$ | $\mathrm{OD}_{\rm req} = -\log_{10} R_{\rm DS}$ | $\kappa_{\max}$ (nominal $R_{\rm DS}$) | Suppression factor ($1/\kappa_{\max}$) | $\kappa_{\max}$ ($R_{\rm DS} - 1\sigma$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| $642.6\text{ nm}$ (red, $24\,\mu\text{m}$) | $2.416$ | $0.0669$ | **$0.0277$** | **$36.1\times$ lower** | $0.0351$ ($28.5\times$) |
| $660.0\text{ nm}$ ($-0.05\text{ eV}$ cryo, $24\,\mu\text{m}$) | $1.994$ | $0.0669$ | **$0.0335$** | **$29.8\times$ lower** | $0.0425$ ($23.5\times$) |
| $660.0\text{ nm}$ (cryo $+ 28/24$ culet) | $2.326$ | $0.0669$ | **$0.0287$** | **$34.8\times$ lower** | $0.0365$ ($27.4\times$) |
| $532.0\text{ nm}$ (green, $24\,\mu\text{m}$) | $3.471$ | $0.1739$ | **$0.0501$** | **$20.0\times$ lower** | $0.0564$ ($17.7\times$) |

Even if CVD type-IIac had $2\times$ ($\kappa = 0.50$), $4\times$ ($\kappa = 0.25$), or $10\times$ ($\kappa = 0.10$) lower stressed absorbance than electronic-grade type-IIas across pressure, the scaled $660\text{ nm}$ toroidal curve still crosses $\mathrm{OD}_{\rm req} = 0.0669$ at $P_s = 273.2$, $328.4$, and $388.6\text{ GPa}$, respectively (still $>100\text{ GPa}$ below $495\text{ GPa}$). Reopening the $642.6\text{ nm}$ channel at $499\text{ GPa}$ without stray light would thus require suppressing intrinsic stressed-diamond absorption in CVD type-IIac by **more than $34.8\text{–}36.1\times$** relative to electronic-grade type-IIas.

**3b. Exact weighted Cramér–Rao lower bound (CRLB — independent of IIas $\to$ IIac transfer).** For two-layer diamond/Drude-metal reflectance $R(\omega; \theta) = \bigl|\frac{n_{\rm dia} - \sqrt{\varepsilon(\omega)}}{n_{\rm dia} + \sqrt{\varepsilon(\omega)}}\bigr|^2$ with $\varepsilon(\omega) = 1 - \omega_p^2 / [\omega(\omega + i\gamma)]$, $\theta = (\omega_p, \gamma)$, and measurement covariance $\Sigma$, any locally unbiased estimator satisfies $\mathrm{Cov}(\hat\theta) \succeq \mathcal{I}(\theta)^{-1}$ where $\mathcal{I} = J^T \Sigma^{-1} J$ ($J_{ij} = \partial R(\omega_i)/\partial\theta_j$). Because $\omega \ll \omega_p$, $1 - R(\omega)$ depends almost exclusively on $\gamma/\omega_p$, rendering $\mathcal{I}$ nearly singular:
- **4-point fit** (`arXiv:1610.01634`, $E = \{0.7958, 1.9254, 2.3240, 3.0643\}\text{ eV}$, $\sigma_R = \{0.0278, 0.0347, 0.0330, 0.0260\}$, $\omega_p = 30.10\text{ eV}$, $\gamma = \hbar/\tau = 1.101\text{ eV}$): $\sigma_{\rm CRLB}(\omega_p) = 31.61\text{ eV}$ ($105.0\%$, **$25.7\times$ larger** than the claimed $\pm 1.23\text{ eV}$), $r(\hat\omega_p,\hat\gamma) = 0.99416$, $\kappa(\mathcal{I}) = 5.96 \times 10^4$, while the fixed-$\gamma$ conditional error is $\mathcal{I}_{00}^{-1/2} = 3.41\text{ eV}$.
- **2-point red+IR fit** (`arXiv:1703.03064`, $\omega_p = 33.20\text{ eV}$, $\gamma = 1.116\text{ eV}$): $\sigma_{\rm CRLB}(\omega_p) = 62.12\text{ eV}$ ($187.1\%$, **$17.7\times$ larger** than the claimed $\pm 3.50\text{ eV}$), $r = 0.99555$, $\kappa(\mathcal{I}) = 7.53 \times 10^4$, fixed-$\gamma$ $\mathcal{I}_{00}^{-1/2} = 5.86\text{ eV}$.
- **Future broadband IR FTIR limit**: For $N = 50$ points across $[0.10, E_{\max}]\text{ eV}$ with $1\%$ uncorrelated noise plus $1\%$ correlated reflectance-calibration systematic ($\Sigma = 10^{-4} I + 10^{-4} \mathbf{1}\mathbf{1}^T$) evaluated at Borinaga et al.'s (2018) *ab initio* atomic-H intraband parameters ($\omega_p^{\rm intra} = 22.6\text{ eV}$, $\gamma = 1.0\text{ eV}$), free-electron density ($n_e \propto \omega_p^2$) obeys $\sigma_{\rm CRLB}(n_e)/n_e = 2\,\sigma_{\rm CRLB}(\omega_p)/\omega_p = 64.6\%$ ($E_{\max}=0.4\text{ eV}$, $\sigma(\omega_p)=7.30\text{ eV}$), $46.3\%$ ($0.6\text{ eV}$, $5.24\text{ eV}$), and $38.3\%$ ($0.8\text{ eV}$, $4.32\text{ eV}$). Thus IR Drude reflectance alone cannot verify one-electron-per-atom atomic stoichiometry.

**3c. 3-layer $\mathrm{Al}_2\mathrm{O}_3$ transfer matrix (independent of IIas $\to$ IIac transfer).** Dias & Silvera coated their anvils with $d_1 = 50\text{ nm}$ amorphous $\mathrm{Al}_2\mathrm{O}_3$ yet fitted a 2-layer diamond/metal formula. Evaluating the exact 3-layer Fresnel interference amplitude $r_{\rm tot} = (r_{01} + r_{12} e^{2i\beta})/(1 + r_{01} r_{12} e^{2i\beta})$ ($\beta = 2\pi n_1 d_1 / \lambda$, $n_0 = 2.41$) reverses the sign of $R(1.93\text{ eV}) - R(0.80\text{ eV})$ from $-0.0136$ (2-layer) to $+0.0239$ ($n_1=1.77, d_1=50\text{ nm}$), $+0.0183$ ($1.90, 50\text{ nm}$), $+0.0106$ ($2.05, 50\text{ nm}$), and $+0.0151$ ($1.90, 42\text{ nm}$).

---

### 4. Post-Closure Cubic-Plateau Metallized-Diamond Skin and Parameter-Dependent Optical Pinch-Off (Theorem 4)

**Exact metallized skin thickness.** Whenever $P_s > P_{\rm close}^{\rm dia}$, diamond closes its indirect gap ($\sigma_z(z) \ge P_{\rm close}^{\rm dia}$) throughout $z \in [0, z_{\rm met}]$ where $w(z_{\rm met}/a) = 1 - P_{\rm close}^{\rm dia}/P_s \equiv \eta$, yielding
$$z_{\rm met}(P_s, a) = a\,\frac{\eta^{1/3}}{\sqrt{1 - \eta^{2/3}}}.$$
Because $w(u) = u^3 + O(u^5)$ has a cubic plateau at $z = 0$, $z_{\rm met}$ grows rapidly as $(P_s - P_{\rm close}^{\rm dia})^{1/3}$: for $P_{\rm close}^{\rm dia} = 555.18\text{ GPa}$ and $a = 12\,\mu\text{m}$, $z_{\rm met} = 1.377\,\mu\text{m}$ ($556\text{ GPa}$), $2.513\,\mu\text{m}$ ($560\text{ GPa}$), $3.219\,\mu\text{m}$ ($565\text{ GPa}$), **$4.276\,\mu\text{m}$ at $577\text{ GPa}$** ($\Delta_0 = 0.1529\text{ eV}$), $5.572\,\mu\text{m}$ ($600\text{ GPa}$, $\Delta_0 = 0.3116\text{ eV}$), and $7.112\,\mu\text{m}$ ($640\text{ GPa}$, $\Delta_0 = 0.5820\text{ eV}$).

**Exact Pauli-blocked indirect interband absorption in the semimetallic skin.** In the metallized layer ($E_g(\sigma_z) = -\Delta(z) < 0$), computing the $T \to 0$ phonon-assisted indirect joint density of states for overlapping parabolic bands ($\Delta_e = \Delta_h = \Delta/2$) between filled valence states $[-E, 0]$ and empty conduction states $[0, E]$, normalized identically to $C E^2$ at $\Delta = 0$, yields the exact closed form
$$\alpha_{\rm ind}^{\rm Pauli}(E, \Delta) = \min\!\left\{C\,\frac{2}{\pi}(E + \Delta)^2\left[\arcsin\!\left(\frac{E}{E + \Delta}\right) + \frac{E\sqrt{\Delta(2E+\Delta)}}{(E + \Delta)^2}\right],\,\alpha_{\max}\right\},$$
verified to $2.57 \times 10^{-14}$ relative error against numerical quadrature. It joins $C(E - E_g)^2$ continuously at $\Delta = 0$ and vanishes linearly as $E \to 0$.

**Graded Abeles Drude skin and parameter-dependent pinch-off.** Inside $z \in [0, z_{\rm met}]$, the local band overlap $\Delta(z) = -E_g(\rho(\sigma_z(z))) > 0$ creates compensated 3D electron–hole pockets of density $n_e(z) = n_h(z) = \frac{1}{3\pi^2}(2 m_{\rm red}\Delta(z)/\hbar^2)^{3/2}$ and local plasma frequency $\omega_p^2(z) = n_e(z) e^2/(\varepsilon_0 m_{\rm opt})$ with $\varepsilon(z, E) = n_{\rm dia}^2 - \omega_p^2(z)/[E(E + i\gamma)]$. Solving Maxwell's equations through the graded skin via an 80-layer $2 \times 2$ Abeles transfer matrix gives the two-pass free-carrier optical density $\mathrm{OD}_{\rm free}(E, P_s)$ (rising at low $E$) and skin-mediated reflectance contrast $\Delta R_{\rm skin} = R_{\rm MH} - R_{\rm diel}$ (atomic-H $\omega_p = 22.6\text{ eV}, \gamma = 1.0\text{ eV}$ vs. dielectric $n = 1.6$), as well as the full interband-attenuated contrast $\Delta R_{\rm tot} = \Delta R_{\rm skin} \cdot 10^{-\mathrm{OD}_{\rm inter}}$.

Combined with $\mathrm{OD}_{\rm inter}(E, P_s)$ (rising at high $E$), the total two-pass optical density $\mathrm{OD}_{\rm tot}(E, P_s) = \mathrm{OD}_{\rm free} + \mathrm{OD}_{\rm inter}$ pinches off the toroidal-DAC diffraction-accessible band $E \in [0.05, 1.80]\text{ eV}$ (bounded below by the $d_{\rm hole} = 5\,\mu\text{m}$ circular-waveguide $\mathrm{TE}_{11}$ cutoff $E_{\rm cut} = 1.8412\,\hbar c / (\pi n_{\rm dia} d_{\rm hole}) = 0.0603\text{ eV}$, $\lambda_c = 20.6\,\mu\text{m}$). Defining blinding threshold $\mathrm{OD} = 2.0$ (two-pass transmittance $< 1\%$) under Hilberer's $P_{\rm close}^{\rm dia} = 555.18\text{ GPa}$ ($a = 12\,\mu\text{m}$):

| Semimetal Skin Parameter Set | $P(\mathrm{OD}=1)$ (GPa) | $P_{\rm pinch}(\mathrm{OD}=2)$ (GPa) | $\min_E \mathrm{OD}_{\rm tot}(577\text{ GPa})$ | Status at 577 GPa | $\min_E \mathrm{OD}_{\rm tot}(600\text{ GPa})$ | Status at 600 GPa |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Nominal** ($m_{\rm red}=0.45, m_{\rm opt}=0.25, \gamma=0.20\text{ eV}$) | 565.49 | **573.82** ($+18.64$) | **2.41** at $0.63\text{ eV}$ | **CLOSED ($\ge 2$)** | **3.99** at $1.37\text{ eV}$ | **CLOSED ($\ge 2$)** |
| **Clean** ($m_{\rm red}=0.45, m_{\rm opt}=0.25, \gamma=0.05\text{ eV}$) | 572.38 | **585.73** ($+30.56$) | **1.33** at $0.48\text{ eV}$ | **OPEN ($<2$)** | **2.93** at $0.90\text{ eV}$ | **CLOSED ($\ge 2$)** |
| **Weak-metal** ($m_{\rm red}=0.25, m_{\rm opt}=0.50, \gamma=0.50\text{ eV}$) | 577.71 | **589.03** ($+33.86$) | **0.95** at $0.05\text{ eV}$ | **OPEN ($<2$)** | **3.04** at $0.49\text{ eV}$ | **CLOSED ($\ge 2$)** |

Reflectance contrast at three benchmark IR energies—Borinaga et al.'s superconducting gap $2\Delta_0 = 0.122\text{ eV}$, mid-IR $0.30\text{ eV}$, and near-IR $0.653\text{ eV}$ ($1.9\,\mu\text{m}$)—confirms this parameter-dependent distinction at $577\text{ GPa}$ and universal blinding by $600\text{ GPa}$:

| Skin Set | $P_s$ (GPa) | $0.122\text{ eV}$ ($2\Delta_0$): $\mathrm{OD}$ / $\Delta R_{\rm skin}$ / $\Delta R_{\rm tot}$ | $0.30\text{ eV}$: $\mathrm{OD}$ / $\Delta R_{\rm skin}$ / $\Delta R_{\rm tot}$ | $0.653\text{ eV}$ ($1.9\,\mu\text{m}$): $\mathrm{OD}$ / $\Delta R_{\rm skin}$ / $\Delta R_{\rm tot}$ |
| :--- | :---: | :---: | :---: | :---: |
| Nominal | 577.0 | $9.04$ / $0.000$ / $0.000$ | $5.22$ / $+0.000$ / $+0.000$ | $2.42$ / $+0.065$ / $+0.003$ |
| Clean | 577.0 | $14.76$ / $0.000$ / $0.000$ | $2.89$ / $+0.002$ / $+0.001$ | $1.63$ / $+0.413$ / $+0.020$ |
| Weak | 577.0 | $1.01$ / $+0.091$ / $+0.078$ | $1.03$ / $+0.152$ / $+0.077$ | $1.69$ / $+0.343$ / $+0.016$ |
| Nominal | 600.0 | $24.35$ / $+0.000$ / $+0.000$ | $23.95$ / $0.000$ / $0.000$ | $6.74$ / $+0.000$ / $+0.000$ |
| Clean | 600.0 | $37.93$ / $0.000$ / $0.000$ | $26.93$ / $0.000$ / $0.000$ | $3.22$ / $+0.035$ / $+0.001$ |
| Weak | 600.0 | $3.64$ / $+0.001$ / $+0.001$ | $3.33$ / $+0.001$ / $+0.000$ | $3.20$ / $+0.032$ / $+0.001$ |

Thus, under $P_{\rm close}^{\rm dia} = 555.18\text{ GPa}$, viability of an IR window at $577\text{ GPa}$ is **parameter-dependent**: **only the nominal skin** closes the $\mathrm{OD} = 2$ window before $577\text{ GPa}$ ($573.82\text{ GPa}$), whereas clean ($\min\mathrm{OD}=1.33$, two-pass transmittance $\approx 4.7\%$) and weak-metal ($\min\mathrm{OD}=0.95$, $\approx 11.3\%$) leave an attenuated mid/near-IR window open at $577\text{ GPa}$ (with clean still blinding $2\Delta_0 = 0.122\text{ eV}$ at $\mathrm{OD} = 14.76$), and **all three parameter sets exceed $\mathrm{OD} = 2$ everywhere by $600\text{ GPa}$** ($\Delta R_{\rm tot} \le +0.001$). Across curved bandgap models (nominal skin, $a = 12\,\mu\text{m}$), the pinch-off overshoot persists: `M2` Hencky (`FREE_C`: $590.3 \to 620.3\text{ GPa}$, $+30.0\text{ GPa}$) and `M5` quadratic (`FIXED_C5000`: $608.4 \to 631.2\text{ GPa}$, $+22.7\text{ GPa}$).

---

### 5. Unified Pressure-Scale Cross-Calibration, QMC+SSCHA Transition Bounds, and Observability Bifurcation (Result 5)

Comparing Akahama & Kawamura (2006; `AK06`: $P = 547 x(1 + 1.375 x)$, $\nu_0 = 1334\text{ cm}^{-1}$) against the two independent Au-XRD-calibrated scales of Eremets et al. (2023: $P = 517 x + 764 x^2$, $\omega_0 = 1332.5\text{ cm}^{-1}$) and Hilberer et al. (2026: $P = 575 x + 661.25 x^2$, $\nu_0 = 1334\text{ cm}^{-1}$) shows agreement to $\le 2.45\text{ GPa}$ across $415\text{–}505\text{ GPa}$ ($\le 4.53\text{ GPa}$ across $350\text{–}505\text{ GPa}$):

| Experimental Landmark | $\nu_{\rm edge}$ ($\text{cm}^{-1}$) | AK06 (GPa) | Eremets 2023 (GPa) | Hilberer 2026 (GPa) |
| :--- | :---: | :---: | :---: | :---: |
| Eremets 2019 $\mathrm{H}_2$ semimetal | 1891.5 | 360.0 | 351.4 | 355.8 |
| Loubeyre 2020 $\mathrm{H}_2$ IR gap collapse | 1962.9 | 425.0 | 415.5 | 418.0 |
| Eremets 2019 $\mathrm{H}_2$ max transport | 1978.7 | 440.0 | 430.4 | 432.3 |
| Loubeyre 2022 $\mathrm{D}_2$ IR gap collapse | 1999.4 | 460.0 | 450.2 | 451.4 |
| Dias–Silvera 2017 (Eremets step lower / upper) | 1885.0 / 1910.0 | 354.3 / 376.4 | 345.7 / 367.6 | 350.3 / 371.6 |
| Dias–Silvera 2017 claimed edge (`1610.01634`) | 2034.0 | 494.1 | 483.9 | 483.8 |
| Dias–Silvera 2017 (Eremets mid-step) | 2054.0 | 514.3 | 503.9 | 503.0 |

Directly interpolating Monacelli et al.'s (2023) raw LRDMC+SSCHA `.dat` free-energy grids yields `Cs-IV` ($I4_1/amd$) vs. $C2/c$ crossings at $579.1\text{ GPa}$ (slope $-0.1923\text{ meV/H/GPa}$) for H and $635.1\text{ GPa}$ ($-0.1919\text{ meV/D/GPa}$) for D. Combining their published Phase VI ($Cmca$-12) $\to$ atomic $I4_1/amd$ central estimates ($577 \pm 10\text{ GPa}$, also stated $577 \pm 15\text{ GPa}$ in main text, for H; $640 \pm 14\text{ GPa}$ for D) with their D-centroid $c/a$ systematic upper bounds ($616\text{ GPa}$ H, $683\text{ GPa}$ D; $+1\sigma \implies 626\text{ GPa}$ H, $697\text{ GPa}$ D) and $+20\text{ GPa}$ ($+3\text{ meV/H}$) VMC nodal-optimization shift yields audited intervals **$P_{\rm mol\to atom}^{\rm H} \in [562, 626]\text{ GPa}$** and **$P_{\rm mol\to atom}^{\rm D} \in [626, 697]\text{ GPa}$**. Loubeyre et al.'s (2022) persistence of molecular $\mathrm{D}_2$ up to $451.4\text{ GPa}$ (Hilberer 2026 scale) rules out earlier harmonic-DMC dissociation predictions (Azadi et al. 2014: $374/390\text{ GPa}$) by $>60\text{ GPa}$.

Combining Theorems 2, 3, and 4 with Result 5 yields the **Observability Bifurcation Matrix**:

| Probe | Regime I ($P_{\rm close}^{\rm dia} \approx 555\text{ GPa}$; $P_{\rm pinch} = 573.8\text{–}589.0\text{ GPa}$) | Regime II ($P_{\rm close}^{\rm dia} \in [590, 656]\text{ GPa}$; $P_{\rm pinch} \ge 620\text{ GPa}$) |
| :--- | :--- | :--- |
| Visible reflectance ($405\text{–}660\text{ nm}$) | **Blinded** at atomic H & D ($\mathrm{OD} > 4$) | **Blinded** at atomic H & D ($\mathrm{OD} > 3$) |
| $660\text{ nm}$ Raman (vibron/edge) | **Blinded** ($\mathrm{OD} > 4$) | **Blinded** ($\mathrm{OD} > 3$) |
| Near/Mid-IR FTIR ($0.10\text{–}0.80\text{ eV}$) | **Parameter-dependent at H ($577\text{ GPa}$)**: closed for nominal skin ($\mathrm{OD} \ge 2.41$), attenuated-open for clean ($\min\mathrm{OD}=1.33$) & weak-metal ($\min\mathrm{OD}=0.95$); **blinded across all three sets by $600\text{ GPa}$** ($\mathrm{OD} \ge 2.93$) and throughout atomic D | **Open across atomic H** ($577\text{ GPa}$, incl. $2\Delta_0 = 0.122\text{ eV}$ & $1.9\,\mu\text{m}$ jump; CRLB $\sigma(n_e)/n_e \ge 38.3\%$); **blinded/pinched across atomic D** ($640\text{–}683\text{ GPa}$) |
| Hard synchrotron XRD / XRS ($>15\text{ keV}$) | **Open** (unblinded by diamond bandgap; detects $I4_1/amd$ lattice directly) | **Open** |
| Opposite-anvil 4-probe transport | **Open** (requires guarding against diamond-surface shunting once $P_s > P_{\rm close}^{\rm dia}$) | **Open** (unshunted below $P_{\rm close}^{\rm dia}$) |

## Verification

All numerical claims, analytical identities, raw-spectrum sensitivity grids, per-series and pooled statistical tests, exact depth-integral inversions, transfer-sensitivity checks, transfer-matrix evaluations, and pressure-scale tables are reproduced offline by `verify.py` using only Python 3 standard library, `numpy`, and `scipy` (single-threaded BLAS environment variables set before `import numpy`; zero network calls). It loads two local SHA-256-verified data files relative to `os.path.dirname(os.path.abspath(__file__))`:
- `data_tables.json` (18,019 bytes; canonical sorted-JSON SHA-256 `257a660f4c5c0b84aeb5337f977278848fe22d554cdb7a08217830ecf0210555`): primary experimental and QMC tables with `SuppFig11b` properly split by its `run` column (`OD1_compression`, `OD1_decompression`, `OD2_compression`, `OD2_decompression`) and zero hand-typed $R^2$ arrays.
- `hilberer2026_spectra.npz` (804,195 bytes; SHA-256 `aaad6bec02f84f39053545265380d7a37025f35bc51b8ca4faa5d6b3dc9c0a88`): verbatim Zenodo raw absorbance spectra (`Fig1b` 17 UV, `Fig1c` 16 VIS beveled, `Fig1d` 24 VIS toroidal) stored in compressed `float32` (max $|\Delta R^2|$ vs. `float64` is $1.49 \times 10^{-8}$).

Isolated execution (`python3 -B -W error verify.py`) passes **all 5 suites with exit code `0` and zero warnings in `~58.6 s`**:
- **Suite 1 (Theorem 1)**: Verifies $s$-substituted Gauss–Legendre quadrature vs. `scipy.integrate.quad` ($\le 2.84 \times 10^{-6}$ relative error), exact prefactors $\tfrac{9}{7}$ and $\tfrac{7}{27}$ ($< 10^{-14}$), 2-term asymptotic accuracy ($0.19\%\text{–}2.13\%$ at $\Delta E = 0.30\text{ eV}$), Tauc bias ($+0.0389\text{ to }+0.1082\text{ eV}$, cut $3.0\text{–}7.9\times$ by $A^{3/7}$), analytical baseline-convexity confound ($R^2(A^{1/2})=0.996993 < R^2(A^{3/7})=0.998485$ for pure $p=2, b=0.25$), full 54-row raw-spectrum sensitivity grid (`bg=none, smooth=0`: 22–27 of 28; `bg=floor_med, smooth=0`: 15–18 of 28), free-baseline nonlinear fits (`9/10` UV median $p=2.531$, `8/18` TOR median $p=1.911$), and low-P UV + `Fig1c` BEV checks.
- **Suite 2 (Theorem 2)**: Verifies $\delta$-invariance on `Fig4a` ($551.22\text{–}561.21\text{ GPa}$), all 15 single-geometry per-series fits (confirming separated `SuppFig11b` slopes $-2.3641$ / $-2.7346$ with $p > 0.50$, `UV OD=1` concave-down $p = 0.0227$, `TOR OD=1` concave-up $p = 3.90 \times 10^{-5}$ overall but flat $p = 0.234$ on Raman interior $307\text{–}461\text{ GPa}$, `TOR OD=2` flat $p = 0.422$), Run 3 vs. Run 4 offset spread (`+0.021` to `+0.604 eV`), all pooled-geometry comparisons, and exact-integral inversions across `N=99`, `N=155`, `N=63` (beveled-only), `N=102` (`UV+Run 4`), and unanchored `Run 3` (`N=36`) / `Run 4` (`N=56`).
- **Suite 3 (Theorem 3)**: Cross-checks raw `Fig1d` $499\text{ GPa}$ type-IIas spectra directly from `hilberer2026_spectra.npz` ($2.896$ at $642.6\text{ nm}$, $2.464$ at $660.0\text{ nm}$), verifies conditional IIas $\to$ IIac passivity ceilings ($3.8337 \times 10^{-3}$ at $642.6\text{ nm}$, $4.7201 \times 10^{-3}$ at $660\text{ nm}$ with $28/24$ scaling, $3.3832 \times 10^{-4}$ at $532\text{ nm}$), beveled pressure ceilings ($332.2 / 277.8 / 236.4\text{ GPa}$), IIas $\to$ IIac transfer-sensitivity ceilings ($\kappa_{\max} = 0.0277$ red, $0.0287$ cryo+$28/24$, $0.0501$ green; toroidal $660\text{ nm}$ crossings $251.4 / 273.2 / 328.4 / 388.6\text{ GPa}$ at $\kappa = 1.0 / 0.5 / 0.25 / 0.1$), and transfer-independent weighted CRLB violations ($25.7\times$ 4-pt, $17.7\times$ 2-pt; future IR FTIR $\sigma(n_e)/n_e = 38.3\%\text{–}64.6\%$) and 3-layer $\mathrm{Al}_2\mathrm{O}_3$ slope reversal ($-0.0136 \to +0.0106\text{ to }+0.0239$).
- **Suite 4 (Theorem 4)**: Verifies exact Pauli-blocked indirect JDOS ($2.57 \times 10^{-14}$ vs. `quad`), $\mathrm{TE}_{11}$ cutoff ($0.0603\text{ eV}$), cubic-plateau $z_{\rm met}$ ($4.276\,\mu\text{m}$ at $577\text{ GPa}$, $5.572\,\mu\text{m}$ at $600\text{ GPa}$), parameter-dependent $577\text{ GPa}$ status (`2.41` closed nominal vs. `1.33` open clean & `0.95` open weak-metal), universal $600\text{ GPa}$ blinding (`3.99 / 2.93 / 3.04`), reflectance contrasts (`dR_skin` & `dR_tot`), and curved-model overshoots (`+30.0` / `+22.7 GPa`).
- **Suite 5 (Result 5)**: Verifies Eremets 2023 vs. Hilberer 2026 scale agreement ($\le 2.45\text{ GPa}$ across $415\text{–}505\text{ GPa}$), all 8 cross-calibrated landmarks, Monacelli 2023 raw `.dat` crossings ($579.1\text{ GPa}$ H, $635.1\text{ GPa}$ D), and audited intervals $[562, 626]\text{ GPa}$ (H) and $[626, 697]\text{ GPa}$ (D).

## Sources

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

## Comparison with known results

**Prior Physics Commons submissions**: GitHub audit confirms **Issue #11573** is the sole PC-497 submission; this Round 2 revision aligns all fields, removes withdrawn Round-0/1 phrasing, prevents Result truncation, corrects Theorem 3's IIas->IIac premise, and credits Hilberer et al. (2026) (see `CHANGES.md`).

**Comparison with published literature**:
- **Versus Hilberer et al. (*Nat. Commun.* 17, 2644, 2026)**: Hilberer et al. measured electronic-grade type-IIas anvils to 520 GPa, projected linear-in-$\rho$ closure at $555\pm 6$ GPa ($N=25, P_s\le 328$ GPa), concluded Dias & Silvera's optical evidence near 500 GPa appears incompatible with diamond transparency, and forecast IR reflectance at 560-577 GPa vs. X-ray-only probes above 600 GPa. **New here**: (i) exact $(E-E_g)^{7/3}$ law ($\tfrac{9}{7}, \tfrac{7}{27}$), $+0.039$-0.108 eV Tauc bias, and 54-setting baseline-controlled raw-spectrum audit (UV super-quadratic; TOR inconclusive); (ii) per-series vs. pooled audit across all four runs (`SuppFig11b` split by `run`, Run 3 vs. Run 4 offsets) showing $\gtrsim\pm 50$ GPa closure systematics; (iii) cubic-plateau skin $z_{\rm met}$ + Abeles pinch-off showing parameter-dependent 577 GPa IR viability and universal 600 GPa blinding; and (iv) passivity quantification of Hilberer et al.'s transparency conclusion under explicit IIas->IIac transfer.
- **Versus Dias & Silvera (2017; `1610.01634`, `1703.03064`) & 2017-2018 Rebuttals**: Earlier critiques questioned Vohra extrapolations and pressure calibration, leading Silvera & Dias (`1703.03064`) to a 2-point red+IR fit on CVD type-IIac anvils. **New here**: (i) passivity quantification of Hilberer et al.'s transparency conclusion under explicit IIas->IIac transfer ($R_{\max}\le 4.72\times 10^{-3}$ at 660 nm+28/24; reopening 642.6 nm requires $\ge 34.8$-36.1x lower IIac absorbance); (ii) transfer-independent CRLB violations (25.7x 4-pt, 17.7x 2-pt; future IR $\sigma(n_e)/n_e\ge 38.3\%$); and (iii) 3-layer Al2O3 slope reversal.
- **Versus Monacelli et al. (2023), Eremets et al. (2023), Loubeyre et al. (2020/2022), Ji et al. (2025)**: Unifies 2023/2026 Raman scales ($\le 2.45$ GPa) with audited QMC+SSCHA intervals ([562, 626] GPa H, [626, 697] GPa D); visible reflectance and 660 nm Raman are blinded in both regimes while H XRD (Ji 2025) remains near 250 GPa.
