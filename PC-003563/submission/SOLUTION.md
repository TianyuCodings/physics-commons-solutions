# PC-003563: Does smaller-cation doping raise $T_c$ in $\mathrm{SmNiO}_2$ through superconducting dimensionality?

## Result

**Inconclusive.** Published thin-film data do **not** establish that smaller-cation doping raises $T_c$ in infinite-layer $\mathrm{SmNiO}_2$ through a crossover in superconducting dimensionality—the principal experimental claim for a 2D $\to$ 3D crossover (`arXiv:2503.18346`'s 9 T angular fit weight $\beta'$) is simultaneously confounded by hole doping, residual resistivity, mixed-valent A-site ionic-radius variance, unequal reduced measurement temperatures, and $\mathrm{Eu}^{2+}$ Jaccarino-Peter magnetism—**however**, existing cross-film datasets also lack the statistical power, matched controls, and direct orbital anisotropy measurements required to rule out an intrinsic dimensionality or interlayer-coupling contribution. Five quantitative audits on a rebuilt, strictly single-source dataset (39 single-film entries from 17 primary papers, with zero cross-paper splicing) establish what can and cannot be concluded from the published record:

1. **Common-criterion harmonization identifies three simultaneous confounders in `arXiv:2503.18346` (LSAT series):** Comparing $\mathrm{Sm}_{0.80}\mathrm{Sr}_{0.20}\mathrm{NiO}_2$ (`SSNO`) with $\mathrm{Sm}_{0.75}\mathrm{Ca}_{0.05}\mathrm{Eu}_{0.20}\mathrm{NiO}_2$ (`SCE0.2`) under harmonized criteria ($T_{c,50\%}$: $9.78 \to 22.47\text{ K}$, $+129.8\%$; $T_{c,0}$: $5.8 \to 20.2\text{ K}$; $T_{c,\rm onset}$: $16.0 \to 32.5\text{ K}$, $+103.1\%$) shows that the films are not matched in effective doping, disorder, or A-site variance:
   - `SSNO` ($p_{\rm eff}=0.200$, $R_H$ sign reversal at $T_{\rm cross} \approx 45\text{ K}$) and `SCSE0.06` ($p_{\rm eff}=0.236$, $T_{\rm cross} \approx 62\text{ K}$; noting a legend swap between `SSNO` and `SCSE0.06` in Figs. 4b and S9 vs. Fig. 4a of `arXiv:2503.18346`) are **overdoped**, whereas `SCE0.2` ($p_{\rm eff} = 0.170$ at $f_{\rm Eu^{2+}}=0.60$, or $0.184$ at XAS $f_{\rm Eu^{2+}}=0.67$ from `arXiv:2508.16290`; $R_H < 0$ everywhere) sits at optimal doping (consistent with `arXiv:2508.14666`, where $R_H$ reverses sign only for $x > 0.24$).
   - Residual resistivity drops $3.9\times$ from `SSNO` ($\rho_0 = 0.310\text{ m}\Omega\cdot\text{cm}$) to `SCE0.2` ($\rho_0 = 0.080\text{ m}\Omega\cdot\text{cm}$).
   - Mixed-valent VIII-coordinated Shannon ionic-radius variance $\sigma^2(r_A)$ falls by **$-40.0\%$** from `SSNO` ($5.242 \times 10^{-3}\text{ Å}^2$) to `SCE0.2` ($3.143 \times 10^{-3}\text{ Å}^2$ at $f_{\rm Eu^{2+}}=0.60$; **$-34.5\%$** at $f_{\rm Eu^{2+}}=0.67$; **$-32.0\%$** at matched $p_{\rm eff}=0.17$ vs. $\mathrm{Sm}_{0.83}\mathrm{Sr}_{0.17}\mathrm{NiO}_2$'s $4.623 \times 10^{-3}\text{ Å}^2$).

2. **Yang et al.'s $\beta'(9\text{ T})$ is compromised as an orbital dimensionality metric, while non-circular Lawrence-Doniach inversion shows that anisotropy changes remain unmeasured:**
   - **Anisotropy inversion (no fixed-$\gamma$ assumption):** Rather than assuming a common orbital anisotropy across all four films in `arXiv:2503.18346`, inverting $r_{\rm LD} = 2[\xi_{ab}(0)/(\gamma_{\rm orb}\,c)]^2 = 1$ yields the 2D-decoupling threshold $\gamma_{\rm LD} = \sqrt{2}\,\xi_{ab}(0)/c$: $14.11$ (`SSNO`), $12.01$ (`SCSE0.06`), $9.11$ (`SCSE0.12`), and $7.35$ (`SCE0.2`). Only `SSNO` has directly measured low-$T$ anisotropy in `arXiv:2503.18346` ($\gamma(1.8\text{ K}) = 1.31 \implies r_{\rm LD} = 116.1$; $\gamma(5\text{ K}) = 2.14 \implies r_{\rm LD} = 43.5$, both far below $\gamma_{\rm LD} = 14.11$). Because $\xi_{ab}(0)/c$ drops by $1.92\times$ from `SSNO` to `SCE0.2`, achieving $r_{\rm LD}(\text{SCE0.2}) \ge r_{\rm LD}(\text{SSNO})$ requires $\gamma_{\rm orb}$ to drop by at least **$1.92\times$** (to $\gamma_{\rm orb} \le 1.11$ relative to `SSNO`'s $2.14$, or $\le 0.68$ relative to $1.31$). Because $\gamma_{\rm orb}$ is not independently measured on `SCSE0.06`, `SCSE0.12`, or `SCE0.2`, an anisotropy shift cannot be detected or ruled out from $r_{\rm LD}$ alone.
   - **Unequal reduced temperature & non-circular thin-film criterion:** At fixed $H_0 = 9\text{ T}$ and $d = 9.0\text{ nm}$, Saint-James–de Gennes slab theory ($\xi_c(t) = d/1.84$) places `SSNO` ($t_{9\text{ T}} = 0.624$) in the 3D slab regime for any $\gamma_{\rm orb} > 1.10$ (satisfied by its measured $1.31\text{–}2.14$) and `SCSE0.06` ($t_{9\text{ T}} = 0.954$) in the 2D slab regime for any $\gamma_{\rm orb} < 2.68$, accounting for `SCSE0.06`'s drop to $\beta' = 0.014$ without requiring a jump in intrinsic layer coupling. No cross-lab thickness ladder is used here: in `arXiv:2410.00144`, $c \approx 3.29\text{ Å}$ and STEM thickness were measured on $\mathrm{Sm}_{0.74}\mathrm{Eu}_{0.06}\mathrm{Ca}_{0.01}\mathrm{Sr}_{0.19}\mathrm{NiO}_2$ rather than the Fig. 3 $\mathrm{Sm}_{0.79}\mathrm{Eu}_{0.12}\mathrm{Ca}_{0.04}\mathrm{Sr}_{0.05}\mathrm{NiO}_2$ film ($\rho_0 \approx 0.155\text{ m}\Omega\cdot\text{cm}$), and within the single-paper `arXiv:2508.16290` series, thicker S3 ($6.5\text{ nm}, T_{c,50\%}=16.8\text{ K}$) exceeds thinner S2 ($4.5\text{ nm}, T_{c,50\%}=11.7\text{ K}$) at identical composition.
   - **Algebraic breakdown and Jaccarino-Peter fitting bias in Eq. (2):** In `SCE0.2`, field-enhanced superconductivity gives $T_c(9\text{ T}, 90^\circ) \approx 23.2\text{ K} > T_{c0} = 22.47\text{ K}$, unattainable by Yang et al.'s Eq. (2) at fixed $T_{c0}$ for any $\beta' > 0$. Solving the dirty-limit Fisher-WHH-JP equation (`arXiv:2508.14666` Methods) for a **purely 2D Tinkham orbital film** with isotropic $\mathrm{Eu}^{2+}$ exchange ($H_{J,\rm sat} = -30$ to $-40\text{ T}$, $\alpha = 3.0\text{–}3.5$, $\lambda_{\rm so} = 1.1\text{–}1.5$) inflates fixed-$T_{c0}$ fitted $\beta'$ from $0.198$ (WHH digamma curvature) to **$0.338\text{–}0.498$** and drives floated-$T_{c0}$ $\beta'$ to **$1.000$** at $H_{J,\rm sat} = -40\text{ T}$. Independently, a $\sigma_\theta = 3^\circ\text{–}5^\circ$ Gaussian polar angular spread on a pure 2D Tinkham curve yields $\beta' = \mathbf{0.513\text{–}0.747}$ ($\text{RMS} < 0.01\text{ K}$).

3. **Pure BKT phase-coherence bounds vs. calibrated $d$-wave disorder pair-breaking:** Measured BKT-to-mean-field ratios in La- and Nd-nickelates ($T_{\rm BKT}/T_{\rm MF} = 0.952$ in `arXiv:2204.13264`; $0.85\text{–}0.93$ in `arXiv:2603.05606`) cap pure 2D vortex-fluctuation suppression at $\le +5.0\text{–}17.6\%$, far below `SSNO` $\to$ `SCE0.2`'s $+103.1\%$ onset jump, $+129.8\%$ midpoint jump, and $3.77\times$ jump in $H_{c2,c}^{\rm GL}(0)$ ($30.2 \to 113.9\text{ T}$). However, `SCE0.2`/LSAT itself retains noticeable phase fluctuations ($T_{\rm BKT}/T_{\rm onset} \approx 0.58\text{–}0.75$ in `arXiv:2611.40196`, ceiling $+33\text{–}74\%$), and interlayer coupling could in principle modify electronic pairing beyond pure BKT phase stiffness. Meanwhile, the calibrated $d$-wave Abrikosov-Gor'kov law of Ranna et al. (`arXiv:2506.09543`, $C = 3\text{–}10\text{ K}/(\text{m}\Omega\cdot\text{cm})$) suppresses `SCE0.2` by $-3.56$ to $-14.00\text{ K}$ at `SSNO`'s $\rho_0 = 0.310$, brackets `SCSE0.12` ($18.51\text{–}6.30\text{ K}$ vs. observed $14.30\text{ K}$), and drives Ca-free $\mathrm{Sm}_{0.80}\mathrm{Eu}_{0.20}\mathrm{NiO}_2$ ($\rho_0 = 1.20$) to $0\text{ K}$.

4. **Single-source regressions, leverage/leave-family-out diagnostics, and statistical power bounds:**
   - **Direct dimensionality tests ($N = 4\text{--}8$) are severely underpowered:** Across strictly unspliced films, low-$T$ $\beta_{\rm 3D}$ ($N=4$: $r = +0.222, p = 0.7783$, 95% CI $[-0.94, +0.98]$), low-$T$ $\gamma_{\rm obs}$ ($N=8$: $r = +0.108, p = 0.7983$, CI $[-0.65, +0.76]$), Yang's 4 films ($\beta'$ bivariate $r=+0.724, p=0.2757$; partial $|\,\sigma^2$: $r=+0.173, p=0.8894$, df=1), and combined fitted $\beta_{\rm 3D}/\beta'$ ($N=7$: partial $|\,c,\sigma^2$: $r=+0.294, p=0.6312$, df=3) are all non-significant—**but** achieving 80% statistical power at $\alpha=0.05$ requires true population correlations $|\rho| \ge 0.825\text{–}0.975$ (and $|\rho| \approx 1.00$ for df=1). These null $p$-values therefore **cannot** exclude moderate or even large dimensionality effects.
   - **$c$-axis spacing is not a direct measurement of superconducting dimensionality, and the cleaned measured-$c$ regression is fragile:** Removing all cross-paper spliced rows (splitting the former chimeric `SECS-S5/OP` into single-source `SECNO-S5` of `arXiv:2508.16290` with $c=\text{None}, \rho_0=0.041$ and `SECS-OP` of `arXiv:2507.18373` with $T_{c,\rm on}\approx 35\text{ K}, \rho_0=0.190, c=\text{None}$, and dropping `arXiv:2509.08386`'s order-of-magnitude text estimate) leaves **$N = 20$** measured-$c$ films for $T_{c,50\%}$ ($R^2 = 0.451$, $\text{RMSE} = 4.23\text{ K}$, $\text{df} = 14$, 80%-power MDE $|\rho| \ge 0.635$). In this model, **no single predictor reaches $p < 0.05$**: $a$ gives $r = -0.444$ ($p = 0.0850$, rising to $p = 0.2174$ without the 4 `Nd-Eu` films), $c$ gives $r = -0.079$ ($p = 0.7703$, 95% CI $[-0.55, +0.43]$), $\sigma^2$ gives $-0.195$ ($p = 0.4697$), $|p_{\rm eff}-0.17|$ gives $-0.396$ ($p = 0.1284$, rising to $p = 0.9307$ without `Zeng22`), and $\log_{10}\rho_0$ gives $-0.134$ ($p = 0.6220$).
   - **Expanded $c$-free single-source regression ($N = 32$, $\text{df} = 27$, $R^2 = 0.630$, $\text{LOO-}R^2 = 0.402$, $\text{RMSE} = 4.51\text{ K}$):** Dropping $c$ allows all single-source films without measured XRD $c$ (`Rubi26` S1–S5, `YangNat26` SCE0.30–0.40, `Chow24`, `Yan25`, `Wang21`) to enter without imputing $c$. Here **in-plane $a$** is strongly negative ($r = -0.611, p = 0.0004$, perm-$p = 0.0012$, worst LOO $p = 0.0012$) and survives excluding all 4 `Nd-Eu` films ($r = -0.584, p = 0.0022$), `Rubi26` ($p = 0.0019$), or `YangNat26` ($p = 0.0012$). Doping distance $|p_{\rm eff}-0.17|$ is negative ($r = -0.531, p = 0.0031$) but leverage-sensitive to `La0.77Ca0.23` (`Zeng22`; LOO $p = 0.1084$). Cross-family $\log_{10}\rho_0$ remains non-significant ($r = -0.212, p = 0.2688$), reflecting inter-family confounding that masks within-film disorder suppression. On matched-substrate LSAT ($N=16$ $c$-free), $\sigma^2(r_A)$ shows a strong bivariate correlation ($r = -0.810, p = 0.0001$) that attenuates in the 3-predictor partial regression ($r = -0.509, p = 0.0632$, LOO $p = 0.5324$ without `SSNO`).

5. **Large unexplained Eu-associated residual:** Counterfactual decomposition relative to `SSNO` ($T_{c,50\%} = 9.78\text{ K}$) leaves substantial positive residuals in both the $N=32$ $c$-free model (`SCE0.2`: $+3.69\text{ K}$ of $+12.69\text{ K}$; `SECNO-S5`: $+12.38\text{ K}$ of $+21.92\text{ K}$; `SECS-OP`: $+14.47\text{ K}$ of $+21.72\text{ K}$; `Nd0.70Eu0.30`: $+12.45\text{ K}$ of $+18.22\text{ K}$) and the $N=20$ measured-$c$ model (`SCE0.2`: $+6.91\text{ K}$; `Nd0.70Eu0.30`: $+14.83\text{ K}$). Distinguishing intrinsic orbital anisotropy/interlayer coupling from A-site variance, topotactic defect chemistry, and Eu-specific electronic effects requires matched-thickness, matched-doping, non-magnetic Ca-only vs. Sr-only vs. Eu-doped experiments with direct orbital $\gamma_{\rm orb}$ measurements at matched reduced temperature $t$.

---

## Claim

**`partial result`**

This revision establishes three concrete negative/methodological findings on the published record: (i) the key LSAT comparison (`SSNO` vs. `SCE0.2` in `arXiv:2503.18346`) is simultaneously confounded in hole doping, $\rho_0$, and mixed-valent $\sigma^2(r_A)$; (ii) the fixed-field 9 T angular fit weight $\beta'$ in `arXiv:2503.18346` cannot be interpreted as a clean orbital dimensionality measure due to unequal reduced temperature $t(9\text{ T})$, algebraic breakdown under field-enhanced superconductivity, and $\mathrm{Eu}^{2+}$ Jaccarino-Peter fitting bias; and (iii) across a strictly single-source, unspliced 32-film dataset ($c$-free), in-plane $a$ is the only cross-family predictor that survives leave-one-out and leave-family-out tests ($p = 0.0004$, $p = 0.0022$ excluding `Nd-Eu`). It is explicitly a **partial result** with an **inconclusive** verdict on the headline dimensionality question because (a) direct dimensionality datasets ($N = 4\text{--}8$) have 80%-power minimum detectable correlations $|\rho| \ge 0.83\text{–}1.00$, (b) $c$-axis spacing does not measure superconducting anisotropy $\gamma_{\rm orb}$, (c) orbital $\gamma_{\rm orb}$ has not been measured in Eu-doped Sm-nickelates independently of Pauli/Jaccarino-Peter magnetism, and (d) large $+3.7$ to $+14.8\text{ K}$ residuals remain across Eu-bearing films.

---

## Which open part

PC-003563 derives from three primary sources that left the mechanism of high-$T_c$ smaller-cation-doped $\mathrm{SmNiO}_2$ open:

- **Chow, Luo & Ariando (`arXiv:2410.00144` p. 10):** Reported $T_{c,\rm onset} \approx 37\text{ K}$ and $T_{c,0} = 27.1\text{ K}$ in $\mathrm{Sm}_{0.79}\mathrm{Eu}_{0.12}\mathrm{Ca}_{0.04}\mathrm{Sr}_{0.05}\mathrm{NiO}_2$/NGO and $c \approx 3.29\text{ Å}$ on a representative $\mathrm{Sm}_{0.74}\mathrm{Eu}_{0.06}\mathrm{Ca}_{0.01}\mathrm{Sr}_{0.19}\mathrm{NiO}_2$/NGO film, speculating that smaller $\mathrm{Ca}^{2+}/\mathrm{Eu}^{2+/3+}$ dopants might tune superconducting dimensionality and thereby modulate $T_c$.
- **Yang et al. (`arXiv:2503.18346` p. 9):** Grown on LSAT ($a = 3.868\text{ Å}$), reported an onset increase from $15\text{–}16\text{ K}$ (`SSNO`) to $32.5\text{ K}$ (`SCE0.2`) alongside 9 T angular fit weights $\beta' = 0.604 \to 0.014 \to 0.624 \to 0.897$, proposing a link between $c$-axis contraction, mixed-dimensional/3D superconductivity, and higher $T_c$, while noting that disentangling doping, disorder, variance, and dimensionality remained open.
- **Wang et al. (`arXiv:2509.08386`, Sec. II(b)):** Restated as open why co-doped $\mathrm{Sm}_{1-x}\mathrm{Sr}_x\mathrm{NiO}_2$ variants incorporating Eu and Ca approach $40\text{ K}$ with low resistivity (order of $0.01\text{ m}\Omega\cdot\text{cm}$) and small $c$-axis spacing.

We examine all four analytical components of PC-003563: (1) harmonized transport, doping, strain, disorder, and mixed-valent $\sigma^2(r_A)$ auditing across strictly single-source films; (2) non-circular anisotropy-inversion and Fisher-WHH-JP bias analysis of $\beta'(9\text{ T})$; (3) BKT phase-coherence bounds and calibrated $d$-wave disorder budgets; and (4) single-source multivariable regressions with leave-one-out, leave-family-out, and statistical-power diagnostics.

---

## Derivation

### 1. Single-Source Harmonized Transport Audit & Mixed-Valent A-Site Variance

In the $P4/mmm$ infinite-layer structure ($R\mathrm{NiO}_2$), the A-site cation occupies 8-fold cubic coordination between adjacent $\mathrm{NiO}_2$ planes. Using Shannon VIII-coordinated effective ionic radii ($r_{\mathrm{La}^{3+}}=1.160$, $r_{\mathrm{Pr}^{3+}}=1.126$, $r_{\mathrm{Nd}^{3+}}=1.109$, $r_{\mathrm{Sm}^{3+}}=1.079$, $r_{\mathrm{Eu}^{3+}}=1.066$, $r_{\mathrm{Ca}^{2+}}=1.120$, $r_{\mathrm{Eu}^{2+}}=1.250$, $r_{\mathrm{Sr}^{2+}}=1.260\text{ Å}$), with Eu split into divalent fraction $f_{\rm Eu^{2+}}$ and trivalent fraction $(1 - f_{\rm Eu^{2+}})$, the A-site mean radius, variance, and effective hole doping are:

$$\langle r_A \rangle = \sum_{\alpha} x_\alpha r_\alpha, \qquad \sigma^2(r_A) = \sum_{\alpha} x_\alpha (r_\alpha - \langle r_A \rangle)^2, \qquad p_{\rm eff} = x_{\rm Sr} + x_{\rm Ca} + f_{\rm Eu^{2+}}\, x_{\rm Eu}.$$

Eu $M_5$-edge XAS on reduced SECNO (`arXiv:2508.16290` Extended Data Fig. 7) measures $f_{\rm Eu^{2+}} = 0.67$, close to the $f_{\rm Eu^{2+}} = 0.60$ baseline of `arXiv:2503.18346`. We enforce a strict **single-paper, single-film provenance rule**: every numeric entry comes from a single sample in a single paper, and unmeasured quantities are left blank (`—` / `None`). In particular:
- **`arXiv:2410.00144`:** $c \approx 3.29\text{ Å}$ (Fig. S3) and STEM thickness (~2 nm infinite-layer phase above ~4 u.c. interfacial layer, Fig. 1b / Figs. S4–S5) were measured on $\mathrm{Sm}_{0.74}\mathrm{Eu}_{0.06}\mathrm{Ca}_{0.01}\mathrm{Sr}_{0.19}\mathrm{NiO}_2$, **not** on the Fig. 3 $\mathrm{Sm}_{0.79}\mathrm{Eu}_{0.12}\mathrm{Ca}_{0.04}\mathrm{Sr}_{0.05}\mathrm{NiO}_2$ film. Accordingly, `SECS-Fig3 (Chow24)` carries $c = \text{None}$, $d = \text{None}$, and $\rho_0 = 0.155\text{ m}\Omega\cdot\text{cm}$ read directly from Fig. 3 just above $T_c$ (replacing the erroneous $0.050\text{ m}\Omega\cdot\text{cm}$ estimate in our earlier draft).
- **`arXiv:2508.16290` vs. `arXiv:2507.18373` vs. `arXiv:2509.08386`:** The former chimeric `SECS-S5/OP` row is split into separate single-source rows: `SECNO-S5 (Rubi26)` ($T_{c,50\%}=31.7\text{ K}$, $d=4.5\text{ nm}$, $\rho_0 \approx 0.041\text{ m}\Omega\cdot\text{cm}$, $c=\text{None}$ because XRD was reported only on S3) and `SECS-OP (Yan25)` ($T_{c,\rm on} \approx 35.0\text{ K}$, $T_{c,50\%}\approx 31.5\text{ K}$, $T_{c,0}\approx 30.0\text{ K}$, $d=6.0\text{ nm}$, $\rho_0 \approx 0.190\text{ m}\Omega\cdot\text{cm}$, $c=\text{None}$ because $c=3.27\text{ Å}$ in `2507.18373` is cited from Chow et al. for reciprocal-lattice indexing rather than measured by XRD on that film; we also test restoring cited $c=3.27\text{ Å}$ as a sensitivity check). The review `arXiv:2509.08386` is not used as a numeric resistivity source for any film.

| Sample (`arXiv`) | Sub. | $c$ (Å) | $d$ (nm) | $T_{c,\rm on}$ (K) | $T_{c,50\%}$ (K) | $T_{c,0}$ (K) | $\rho_0$ (m$\Omega\cdot$cm) | $p_{\rm eff}$ ($f=0.60$) | $\sigma^2(r_A)$ ($10^{-3}\text{ Å}^2$) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `SSNO` (`2503.18346`) | LSAT | 3.307 | 9.0 | 16.0 | 9.78 | 5.8 | 0.3100 | 0.200 | 5.242 |
| `SCSE0.06` (`2503.18346`) | LSAT | 3.296 | 9.0 | 15.0 | 10.27 | 8.7 | 0.0315 | 0.236 | 5.646 |
| `SCSE0.12` (`2503.18346`) | LSAT | 3.260 | 9.0 | 24.0 | 14.30 | 5.9 | 0.3350 | 0.162 | 3.318 |
| `SCE0.2` (`2503.18346`) | LSAT | 3.273 | 9.0 | 32.5 | 22.47 | 20.2 | 0.0800 | 0.170 | 3.143 |
| $\mathrm{Sm}_{0.80}\mathrm{Eu}_{0.20}$ (`2503.18346` S3) | LSAT | 3.297 | 9.0 | 7.8 | — | 0.0 | 1.2000 | 0.120 | 3.143 |
| $\mathrm{Sm}_{0.78}\mathrm{Ca}_{0.02}\mathrm{Eu}_{0.20}$ (`2503.18346` S3) | LSAT | 3.287 | 9.0 | 28.5 | — | 17.0 | 0.4500 | 0.140 | 3.144 |
| $\mathrm{Sm}_{0.70}\mathrm{Ca}_{0.10}\mathrm{Eu}_{0.20}$ (`2503.18346` S3) | LSAT | 3.291 | 9.0 | 21.1 | — | 13.0 | 0.2700 | 0.220 | 3.135 |
| `SECS-Fig3` (`2410.00144`) | NGO | — | — | 37.0 | 29.80 | 27.1 | 0.1550 | 0.162 | 3.318 |
| `SECS-OP` (`2507.18373`) | NGO | — | 6.0 | 35.0 | 31.50 | 30.0 | 0.1900 | 0.190 | 3.141 |
| `SECNO-S1` (`2508.16290`) | NGO | — | 6.5 | 15.0 | 9.60 | 4.5 | 0.0730 | 0.280 | 4.916 |
| `SECNO-S2` (`2508.16290`) | NGO | — | 4.5 | 14.0 | 11.70 | 9.5 | 0.0340 | 0.310 | 5.413 |
| `SECNO-S3` (`2508.16290`) | NGO | 3.270 | 6.5 | 22.0 | 16.80 | 9.5 | 0.2200 | 0.310 | 5.413 |
| `SECNO-S4` (`2508.16290`) | NGO | — | 4.5 | 28.0 | 22.10 | 16.5 | 0.2400 | 0.162 | 3.318 |
| `SECNO-S5` (`2508.16290`) | NGO | — | 4.5 | 35.0 | 31.70 | 30.0 | 0.0410 | 0.190 | 3.141 |
| `SCE0.30` (`2508.14666`) | LSAT | — | 7.2 | — | 18.90 | — | 0.0550 | 0.230 | 4.390 |

Three audited points emerge directly from the single-source Sm-nickelate records:
1. **Hall-doping confounder:** In `arXiv:2503.18346` Fig. 4a, `SSNO` crosses $R_H = 0$ near $45\text{ K}$ and `SCSE0.06` near $62\text{ K}$ (Figs. 4b and S9 swap those two legend labels while plotting the same points); both are overdoped ($R_H > 0$ at low $T$), whereas `SCSE0.12` and `SCE0.2` retain $R_H < 0$ everywhere. `arXiv:2508.14666` Fig. 1 confirms that $R_H$ reverses sign in $\mathrm{Sm}_{0.95-x}\mathrm{Ca}_{0.05}\mathrm{Eu}_x\mathrm{NiO}_2$/LSAT only for $x > 0.24$, placing `SCE0.2` ($x=0.20, p_{\rm eff}=0.170\text{–}0.184$) at optimal doping.
2. **Non-monotonic $c$ and disorder:** Within `arXiv:2503.18346`, `SCSE0.12` has the smallest $c = 3.260\text{ Å}$ (below `SCE0.2`'s $3.273\text{ Å}$), yet much lower $T_{c,50\%} = 14.30\text{ K}$ and $T_{c,0} = 5.9\text{ K}$, accompanied by $4.2\times$ higher $\rho_0 = 0.335\text{ m}\Omega\cdot\text{cm}$ and an $18.1\text{ K}$ transition width.
3. **Mixed-valent variance reduction:** Replacing 20% $\mathrm{Sr}^{2+}$ (`SSNO`) with 5% $\mathrm{Ca}^{2+}$ + 20% mixed-valent Eu (`SCE0.2`) lowers $\sigma^2(r_A)$ by **$-40.0\%$** ($5.242 \to 3.143 \times 10^{-3}\text{ Å}^2$ at $f_{\rm Eu^{2+}}=0.60$; **$-34.5\%$** at $f_{\rm Eu^{2+}}=0.67$), and by **$-32.0\%$** at matched $p_{\rm eff}=0.17$ vs. $\mathrm{Sm}_{0.83}\mathrm{Sr}_{0.17}\mathrm{NiO}_2$ ($4.623 \times 10^{-3}\text{ Å}^2$; Ca-only $\mathrm{Sm}_{0.83}\mathrm{Ca}_{0.17}\mathrm{NiO}_2$ would reach $0.237 \times 10^{-3}\text{ Å}^2$, $-94.9\%$).

---

### 2. Non-Circular Superconducting Dimensionality Audit

#### 2A. Lawrence-Doniach Anisotropy Inversion & Non-Circular Thin-Film Bounds

In the Lawrence-Doniach (LD) model of Josephson-coupled planes separated by $c$, the dimensionless interlayer coupling parameter is

$$r_{\rm LD} = 2\left(\frac{\xi_c(0)}{c}\right)^2 = 2\left(\frac{\xi_{ab}(0)}{\gamma_{\rm orb}\,c}\right)^2, \qquad H_{c2,c}^{\rm GL}(0) = \frac{\Phi_0}{2\pi \xi_{ab}(0)^2}.$$

Assuming a single fixed orbital anisotropy $\gamma_{\rm orb}$ (such as $2$ or $4$) across all four films in `arXiv:2503.18346` would prejudge whether $\gamma_{\rm orb}$ changes with doping. Instead, we **invert** both the LD decoupling threshold ($r_{\rm LD} = 1$) and the Saint-James–de Gennes thin-film slab crossover ($\xi_c(t) = d/1.84$) to express the exact orbital anisotropy bounds implied by each film's measured $\xi_{ab}(0)$, $c$, $d = 9.0\text{ nm}$, and 9 T reduced temperature $t_{9\text{ T}} = T_c(9\text{ T}, 90^\circ)/T_{c,50\%}$:

$$\gamma_{\rm LD} \equiv \frac{\sqrt{2}\,\xi_{ab}(0)}{c}, \qquad \gamma_{\rm film}(t_{9\text{ T}}) \equiv \frac{1.84\,\xi_{ab}(0)}{d\sqrt{1 - t_{9\text{ T}}}}.$$

| Sample | $\xi_{ab}(0)$ (nm) | $H_{c2,c}^{\rm GL}(0)$ (T) | $c$ (nm) | $\gamma_{\rm LD}$ ($r_{\rm LD}=1$) | $t_{9\text{ T}}$ | $\gamma_{\rm film}(9\text{ T})$ (2D slab if $\gamma_{\rm orb} < \gamma_{\rm film}$) | Reported $\beta'(9\text{ T})$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| `SSNO` | 3.30 | 30.2 | 0.3307 | **14.11** | 0.624 | **1.10** | 0.604 |
| `SCSE0.06` | 2.80 | 42.0 | 0.3296 | **12.01** | 0.954 | **2.68** | 0.014 |
| `SCSE0.12` | 2.10 | 74.6 | 0.3260 | **9.11** | 0.930 | **1.62** | 0.624 |
| `SCE0.2` | 1.70 | 113.9 | 0.3273 | **7.35** | 1.032 | FES ($t > 1$) | 0.897 |

Three non-circular conclusions follow:
1. **Unmeasured anisotropy prevents an LD verdict:** In `arXiv:2503.18346`, low-$T$ anisotropy is directly measured only on `SSNO`: $\gamma(1.8\text{ K}) = 1.31$ ($r_{\rm LD} = 116.1$) and $\gamma(5\text{ K}) = 2.14$ ($r_{\rm LD} = 43.5$), placing `SSNO` well below $\gamma_{\rm LD} = 14.11$ (already 3D in the LD sense). For `SCE0.2` to achieve a larger $r_{\rm LD}$ than `SSNO`, its orbital anisotropy must satisfy

   $$\frac{\gamma_{\rm orb}(\text{SSNO})}{\gamma_{\rm orb}(\text{SCE0.2})} \ge \frac{\xi_{ab}(\text{SSNO})/c(\text{SSNO})}{\xi_{ab}(\text{SCE0.2})/c(\text{SCE0.2})} = 1.92.$$

   Relative to `SSNO`'s $\gamma(5\text{ K}) = 2.14$, that requires $\gamma_{\rm orb}(\text{SCE0.2}) \le 1.11$ (nearly isotropic); relative to $\gamma(1.8\text{ K}) = 1.31$, it requires $\gamma_{\rm orb}(\text{SCE0.2}) \le 0.68$. Because orbital $\gamma_{\rm orb}$ is not independently measured on `SCSE0.06`, `SCSE0.12`, or `SCE0.2` (where Pauli limiting and $\mathrm{Eu}^{2+}$ exchange dominate $H_{c2}$), LD analysis alone cannot detect whether $\gamma_{\rm orb}$ dropped by $\sim 2\times$ or increased.
2. **Non-circular finite-thickness explanation of `SCSE0.06`:** At fixed $H_0 = 9\text{ T}$, `SSNO` ($t_{9\text{ T}} = 0.624$) sits in the 3D slab regime for any $\gamma_{\rm orb} > 1.10$—consistent with its measured $\gamma = 1.31\text{–}2.14$—whereas `SCSE0.06` ($t_{9\text{ T}} = 0.954$, owing to its steeper $H_{c2}(T)$ slope) sits in the 2D slab regime for any $\gamma_{\rm orb} < 2.68$. Thus `SCSE0.06`'s drop to $\beta' = 0.014$ arises naturally from probing close to $T_{c0}$ at fixed field without any change in intrinsic anisotropy.
3. **Why thickness comparisons across films are uninformative:** Our previous draft constructed a cross-lab "thickness ladder" (`SCSE0.12` $9\text{ nm}$/LSAT $\to$ `SECNO-S4` $4.5\text{ nm}$/NGO $\to$ `2410.00144` $1.5\text{ nm}$/NGO) that is withdrawn here because it mixed substrates, laboratories, disorder levels, and $T_c$ criteria, and misassigned `2410.00144`'s STEM thickness (measured on $\mathrm{Sm}_{0.74}\mathrm{Eu}_{0.06}\mathrm{Ca}_{0.01}\mathrm{Sr}_{0.19}\mathrm{NiO}_2$) to $\mathrm{Sm}_{0.79}\mathrm{Eu}_{0.12}\mathrm{Ca}_{0.04}\mathrm{Sr}_{0.05}\mathrm{NiO}_2$. Indeed, within the single-paper NGO series of `arXiv:2508.16290` at matched composition $\mathrm{Sm}_{0.53}\mathrm{Eu}_{0.40}\mathrm{Ca}_{0.07}\mathrm{NiO}_2$, the thicker film S3 ($d=6.5\text{ nm}, \rho_0=0.220\text{ m}\Omega\cdot\text{cm}$) has a *higher* $T_{c,50\%} = 16.8\text{ K}$ than thinner S2 ($d=4.5\text{ nm}, \rho_0=0.034\text{ m}\Omega\cdot\text{cm}, T_{c,50\%}=11.7\text{ K}$), reinforcing that uncontrolled thickness pairs cannot isolate 2D vs. 3D physics.

#### 2B. Algebraic Breakdown & $\mathrm{Eu}^{2+}$ Jaccarino-Peter Bias in Yang et al.'s Eq. (2)

Yang et al. (`arXiv:2503.18346`, Eq. 2) fit fixed-field $T_c(\theta)$ at $H_0 = 9\text{ T}$ using an orbital linear interpolation:

$$T_c(\theta) = T_{c0} + \beta' (T_{c,\perp} - T_{c0})\sqrt{\cos^2\theta + \Gamma^2 \sin^2\theta} + (1 - \beta')\bigl[(T_{c,\perp} - T_{c0})|\cos\theta| + (T_{c,\parallel} - T_{c0})\sin^2\theta\bigr],$$

with $\Gamma = (T_{c,\parallel} - T_{c0})/(T_{c,\perp} - T_{c0})$. In `SCE0.2`, field-enhanced superconductivity gives $T_c(9\text{ T}, 90^\circ) \approx 23.2\text{ K} > T_{c0} = 22.47\text{ K}$ (from isotropic $\mathrm{Eu}^{2+}$ Jaccarino-Peter exchange $H_J = -26.4$ to $-44.1\text{ T}$ in `arXiv:2508.14666` and $-43$ to $-70.7\text{ T}$ in `arXiv:2508.16290`). Whenever $T_{c,\parallel} > T_{c0} > T_{c,\perp}$, the 3D GL term $(T_{c,\perp} - T_{c0})\sqrt{\cos^2\theta + \Gamma^2\sin^2\theta}$ is strictly non-positive for all $\theta$, so Eq. (2) cannot attain $T_{c,\parallel} > T_{c0}$ at the zero-field $T_{c0}$ for any $\beta' > 0$.

Solving the dirty-limit Fisher-WHH-JP implicit equation (`arXiv:2508.14666` Methods) for a **strictly 2D Tinkham orbital film** ($h_{\rm orb}(H,\theta) = \frac{4}{\pi^2}\bigl[\frac{H|\cos\theta|}{H_{c2,c}^{\rm GL}} + (\frac{H\sin\theta}{H_{c2,ab}^{\rm GL}})^2\bigr]$, $T_{c0}=22.47\text{ K}$, $H_{c2,c}^{\rm GL}=113.9\text{ T}$, $H_{c2,ab}^{\rm GL}=250\text{ T}$, $H_0=9\text{ T}$) coupled to an isotropic $J=7/2$ $\mathrm{Eu}^{2+}$ Brillouin exchange field $H_J(H,T)$ shows systematic upward bias in fitted $\beta'$:
- Pure 2D WHH orbital, no magnetism: floated-$T_{c0}$ recovers $\beta' = 0.000$; fixed-$T_{c0}$ already gives $\beta' = 0.198$ ($\text{RMS} = 0.0015\text{ K}$) from digamma curvature.
- Pure 2D orbital + Pauli ($\alpha = 3.0, \lambda_{\rm so} = 1.5, H_J = 0$): fixed-$T_{c0}$ $\beta' = 0.318$ ($\text{RMS} = 0.0091\text{ K}$).
- Pure 2D orbital + $\mathrm{Eu}^{2+}$ JP ($\alpha = 3.0, \lambda_{\rm so} = 1.5, H_{J,\rm sat} = -30\text{ T}$): fixed-$T_{c0}$ $\beta' = 0.338$ ($\text{RMS} = 0.0106\text{ K}$).
- Stronger $\mathrm{Eu}^{2+}$ JP ($\alpha = 3.5, \lambda_{\rm so} = 1.1, H_{J,\rm sat} = -40\text{ T}$, inside the measured range of `2508.14666` and `2508.16290`): fixed-$T_{c0}$ $\beta' = \mathbf{0.498}$ ($\text{RMS} = 0.0201\text{ K}$) and floated-$T_{c0}$ $\beta' = \mathbf{1.000}$.
- Independently, Gaussian polar angular broadening ($\sigma_\theta = 3^\circ, 5^\circ, 8^\circ$) on a pure 2D Tinkham curve inflates floated-$T_{c0}$ $\beta'$ to **$0.513, 0.747, 1.000$** ($\text{RMS} \le 0.0101\text{ K}$).

Thus $\beta'(9\text{ T})$ in Eu-bearing films cannot distinguish an intrinsic 2D $\to$ 3D orbital transition from a purely 2D orbital film modified by Pauli/JP exchange or mosaic spread.

---

### 3. BKT Phase-Coherence Bounds & Calibrated $d$-Wave Disorder Budget

For pure phase-fluctuation suppression of 2D vortex unbinding up to the in-plane mean-field scale $T_{\rm MF}$, $\Delta T_c^{\rm BKT}/T_{\rm BKT} \le T_{\rm MF}/T_{\rm BKT} - 1$:
- MBE $\mathrm{La}_{0.8}\mathrm{Sr}_{0.2}\mathrm{NiO}_2$/STO (`arXiv:2204.13264`): $T_{\rm BKT}/T_{\rm MF} = 17.9/18.8 = 0.952 \implies \text{ceiling} \le +5.0\%$.
- $\mathrm{Nd}_{1-x}\mathrm{Sr}_x\mathrm{NiO}_2$/LSAT (`arXiv:2603.05606`): $T_{\rm BKT}/T_{\rm MF} = 0.85\text{–}0.93 \implies \text{ceiling} \le +7.5\text{–}17.6\%$.
- `SCE0.2`/LSAT (`arXiv:2611.40196`): $T_{\rm BKT} = 11.5\text{–}15.0\text{ K}$ vs. $T_{c,\rm onset} \approx 20\text{ K}$ ($T_{\rm BKT}/T_{\rm MF} \approx 0.575\text{–}0.750 \implies \text{ceiling} +33.3\text{–}73.9\%$), indicating that strong phase fluctuations still persist in `SCE0.2` itself.

While pure BKT stiffness cannot reproduce `SSNO` $\to$ `SCE0.2`'s $+103.1\%$ onset jump or $3.77\times$ increase in $H_{c2,c}^{\rm GL}(0)$ ($30.2 \to 113.9\text{ T}$), this bound applies strictly to phase stiffness and does not by itself exclude interlayer effects on the pairing interaction or electronic structure.

On the disorder side, electron irradiation of $\mathrm{Nd}_{0.825}\mathrm{Sr}_{0.175}\mathrm{NiO}_2$/LSAT (Ranna et al., `arXiv:2506.09543` Eq. 2) calibrates $d$-wave Abrikosov-Gor'kov pair-breaking, $\ln(T_{c0}/T_c) = \Psi(\frac{1}{2} + C\rho_0/T_c) - \Psi(\frac{1}{2})$, with $C \in [3, 40]\text{ K}/(\text{m}\Omega\cdot\text{cm})$, and THz spectroscopy supports clean $d$-wave pairing in `SCE0.2` (`arXiv:2512.20928`). Anchoring to `SCE0.2` ($22.47\text{ K}, \rho_0=0.080$), $C = 3\text{–}10\text{ K}/(\text{m}\Omega\cdot\text{cm})$ lowers $T_{c,50\%}$ by $-3.56$ to $-14.00\text{ K}$ at `SSNO`'s $\rho_0 = 0.310$, brackets `SCSE0.12` ($18.51\text{–}6.30\text{ K}$ vs. $14.30\text{ K}$), and drives Ca-free $\mathrm{Sm}_{0.80}\mathrm{Eu}_{0.20}\mathrm{NiO}_2$ ($\rho_0 = 1.20$) to $0\text{ K}$ (matching observed $T_{c,0}=0\text{ K}$).

---

### 4. Single-Source Multivariable Regressions, Leverage Audits & Statistical Power

#### 4A. Fragility of the Earlier Spliced Dataset & Rebuilt Single-Source Models

In our earlier draft ($N=23$ spliced $T_{c,50\%}$ table), both in-plane $a$ ($p=0.0357$) and $\log_{10}\rho_0$ ($p=0.0381$) appeared significant at $\alpha=0.05$, **but** leave-family-out and leave-one-out checks expose severe leverage fragility: removing the 4 `Nd-Eu` films (`2607.10332`) raised $p(a)$ from $0.0357$ to **$0.3016$**, and removing the single chimeric `SECS-S5/OP` row ($\rho_0 = 0.015$) raised $p(\log_{10}\rho_0)$ from $0.0381$ to **$0.2499$**.

Rebuilding the dataset under strict single-source provenance (splitting `SECS-S5/OP`, un-splicing `Sun23`/`Wei23`, `Osada20`/`Wang23`, `Zeng22`/`Chow23`, and `Osada21`/`Chow23`, and setting all unmeasured $c$ values to `None`) yields two complementary models:
- **Model A1 (Strictly measured-$c$ complete-case, $T_{c,50\%}$, $N = 20$, $\text{df} = 14$, $R^2 = 0.451$, $\text{adj-}R^2 = 0.255$, $\text{LOO-}R^2 = -0.531$, $\text{RMSE} = 4.23\text{ K}$):**

| Predictor | Partial $r$ | $t$-test $p$ | Perm-$p$ ($10^4$) | 95% CI | LOO $r$ Range | Worst LOO $p$ (dropped film) | Excl. 4 `Nd-Eu` ($N=16$) $r$ ($p$) |
|---|---:|---:|---:|---:|---:|---:|---:|
| $a$ (Å) | $-0.444$ | 0.0850 | 0.0811 | $[-0.77, +0.07]$ | $[-0.488, -0.389]$ | 0.1517 (`Nd0.85Sr0.15/NGO`) | $-0.384$ (0.2174) |
| $c$ (Å) | $-0.079$ | 0.7703 | 0.7741 | $[-0.55, +0.43]$ | $[-0.324, +0.042]$ | 0.9763 (`SSNO`) | $-0.098$ (0.7621) |
| $\sigma^2(r_A)$ | $-0.195$ | 0.4697 | 0.4735 | $[-0.63, +0.33]$ | $[-0.505, +0.071]$ | 0.8004 (`SSNO`) | $-0.279$ (0.3792) |
| $|p_{\rm eff}-0.17|$ | $-0.396$ | 0.1284 | 0.1359 | $[-0.75, +0.12]$ | $[-0.566, -0.025]$ | 0.9307 (`La0.77Ca0.23`) | $-0.227$ (0.4773) |
| $\log_{10}\rho_0$ | $-0.134$ | 0.6220 | 0.6155 | $[-0.59, +0.39]$ | $[-0.311, +0.076]$ | 0.9460 (`SCSE0.12`) | $-0.350$ (0.2651) |

In Model A1, **no predictor reaches $p < 0.05$** (restoring `Yan25`'s cited $c=3.27\text{ Å}$ gives $N=21$, $p(a)=0.0680$, $p(c)=0.4823$, $p(\log_{10}\rho_0)=0.6939$; on $T_{c,\rm onset}$ at $N=23$ strictly measured $c$, $R^2=0.563$, all predictors likewise give $p \ge 0.066$). Moreover, $c$ is a lattice constant, not a measure of superconducting dimensionality, and with $\text{df}=14$ the 80%-power MDE is $|\rho| \ge 0.635$, with 95% CI $[-0.55, +0.43]$.

- **Model B1 (Expanded single-source $c$-free model, $T_{c,50\%}$, $N = 32$, $\text{df} = 27$, $R^2 = 0.630$, $\text{adj-}R^2 = 0.575$, $\text{LOO-}R^2 = 0.402$, $\text{RMSE} = 4.51\text{ K}$):** Dropping $c$ brings in all 12 additional single-source films (`Rubi26` S1/S2/S4/S5, `YangNat26` SCE0.30–0.40, `Chow24`, `Yan25`, `Wang21`) without fabricating $c$:

| Predictor | Partial $r$ | $t$-test $p$ | Perm-$p$ ($10^4$) | 95% CI | Worst LOO $p$ (dropped film) | Excl. 4 `Nd-Eu` ($N=28$) $r$ ($p$) | Excl. `Rubi26` ($N=27$) $p$ | Excl. `YangNat26` ($N=27$) $p$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| $a$ (Å) | **$-0.611$** | **0.0004** | **0.0012** | $[-0.80, -0.32]$ | **0.0012** (`Pr0.80Sr0.20`) | **$-0.584$ (0.0022)** | **0.0019** | **0.0012** |
| $\sigma^2(r_A)$ | $-0.307$ | 0.1052 | 0.1043 | $[-0.61, +0.07]$ | 0.4161 (`SSNO`) | $-0.348$ (0.0882) | 0.2152 | 0.1636 |
| $|p_{\rm eff}-0.17|$ | **$-0.531$** | **0.0031** | **0.0033** | $[-0.75, -0.20]$ | 0.1084 (`La0.77Ca0.23`) | **$-0.506$ (0.0099)** | **0.0010** | **0.0154** |
| $\log_{10}\rho_0$ | $-0.212$ | 0.2688 | 0.2641 | $[-0.54, +0.17]$ | 0.6004 (`SSNO`) | $-0.295$ (0.1529) | 0.3589 | 0.2948 |

In Model B1, **in-plane $a$ is the sole predictor that remains statistically significant across every leave-one-out, leave-family-out, and parameter-sensitivity test** ($f_{\rm Eu^{2+}} \in \{0.50, 0.60, 0.67\}$, $p_{\rm opt} \in \{0.17, 0.18\}$, and Chow radii all yield $r(a) \in [-0.653, -0.592]$, $p \le 0.0007$). Doping distance $|p_{\rm eff}-0.17|$ is significant overall ($p=0.0031$) and without `Nd-Eu` ($p=0.0099$), but sensitive to the single `La0.77Ca0.23` (`Zeng22`) point (LOO $p = 0.1084$). Cross-family $\log_{10}\rho_0$ is non-significant ($p = 0.2688$) because inter-family variations (e.g., high-$\rho_0$, high-$T_c$ `Nd0.70Eu0.30` at $0.27\text{ m}\Omega\cdot\text{cm}, 28.0\text{ K}$ vs. low-$\rho_0$, overdoped `SCSE0.06` at $0.0315\text{ m}\Omega\cdot\text{cm}, 10.27\text{ K}$ and `SECNO-S2` at $0.034\text{ m}\Omega\cdot\text{cm}, 11.7\text{ K}$) obscure within-composition disorder suppression.

On matched-substrate **LSAT** ($a = 3.868\text{ Å}$ fixed):
- Measured-$c$ subset ($N=11$, $\text{df}=6$, $R^2=0.621$): bivariate $r(\sigma^2) = -0.771$ ($p=0.0055$), $r(|p-0.17|) = -0.664$ ($p=0.0259$), while all 4 partial correlations are non-significant ($r(c)=+0.126, p=0.7666$; $r(\sigma^2)=-0.529, p=0.1776$).
- $c$-free LSAT subset ($N=16$, $\text{df}=12$, $R^2=0.693$, $\text{LOO-}R^2=0.497$): bivariate $r(\sigma^2) = -0.810$ ($p=0.0001$) and $r(|p-0.17|) = -0.764$ ($p=0.0006$), while partial $r(\sigma^2) = -0.509$ ($p=0.0632$, LOO $p=0.5324$ without `SSNO`).

#### 4B. Direct Dimensionality Benchmarks & Statistical Power / MDE Analysis

To evaluate whether non-significant correlations on direct dimensionality observables can rule out a true dimensionality effect, we compute exact two-sided critical thresholds $r_{\rm crit}(\alpha=0.05)$ and 80%-power minimum detectable population correlations $|\rho|_{80\%}$ (via 25,000 bivariate-normal draws at $\text{df} = n - 2 - k$):

| Direct Dimensionality / Regression Test | $N$ | $\text{df}$ | Observed $r$ | Two-sided $p$ | 95% CI on $r$ | $r_{\rm crit}(\alpha=0.05)$ | 80%-Power MDE $\|\rho\|_{80\%}$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Strictly fitted low-$T$ $\beta_{\rm 3D}$ | 4 | 2 | $+0.222$ | 0.7783 | $[-0.94, +0.98]$ | 0.950 | **0.975** |
| Low-$T$ $\beta_{\rm 3D}$ + `Wei23` 2 K GL=1.0 | 5 | 3 | $+0.619$ | 0.2657 | $[-0.58, +0.97]$ | 0.878 | **0.940** |
| Low-$T$ anisotropy $\gamma_{\rm obs}$ (unspliced) | 8 | 6 | $+0.108$ | 0.7983 | $[-0.65, +0.76]$ | 0.707 | **0.825** |
| `Yang26` 4-film bivariate $\beta'$ | 4 | 2 | $+0.724$ | 0.2757 | $[-0.78, +0.99]$ | 0.950 | **0.975** |
| `Yang26` 4-film partial $\beta' \mid \sigma^2$ | 4 | 1 | $+0.173$ | 0.8894 | $[-1.00, +1.00]$ | 0.997 | **1.000** |
| Combined fitted $\beta_{\rm 3D}/\beta'$ (bivariate) | 7 | 5 | $+0.544$ | 0.2069 | $[-0.35, +0.92]$ | 0.754 | **0.855** |
| Combined fitted $\beta_{\rm 3D}/\beta' \mid c, \sigma^2$ | 7 | 3 | $+0.294$ | 0.6312 | $[-0.79, +0.93]$ | 0.878 | **0.940** |
| Structural measured-$c$ model (Model A1) | 20 | 14 | $-0.079$ ($c$) | 0.7703 | $[-0.55, +0.43]$ | 0.497 | **0.635** |
| Structural $c$-free model (Model B1) | 32 | 27 | $-0.611$ ($a$) | 0.0004 | $[-0.80, -0.32]$ | 0.367 | **0.495** |

Every direct dimensionality subset ($N = 4\text{--}8$) has 95% confidence intervals spanning nearly the entire $[-1, +1]$ range and requires $|\rho| \ge 0.825\text{–}1.000$ for 80% detection power. Consequently, absence of significance in these tests is **statistically uninformative** and requires an **inconclusive** verdict on the headline question.

#### 4C. Counterfactual Decomposition & Unexplained Eu-Associated Residual

Evaluating $\Delta \hat{T}_{c,50\%} = \sum_j \hat{\beta}_j \Delta x_j$ relative to `SSNO` ($T_{c,50\%} = 9.78\text{ K}$) in the $N=32$ $c$-free model (Model B1) and the $N=20$ measured-$c$ model (Model A1):

| Transition (Model) | Obs. $\Delta T_{c,50\%}$ | Model $\Delta \hat{T}_{c,50\%}$ | $\Delta a$ | $\Delta c$ | $\Delta \sigma^2(r_A)$ | $\Delta |p-0.17|$ | $\Delta \log_{10}\rho_0$ | Residual |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `SSNO` $\to$ `SCE0.2` (B1, $N=32$) | $+12.69\text{ K}$ | $+9.00\text{ K}$ | $0.00$ | — | $+4.22$ | $+2.76$ | $+2.02$ | $+3.69\text{ K}$ |
| `SSNO` $\to$ `SECNO-S5` (B1, $N=32$) | $+21.92\text{ K}$ | $+9.54\text{ K}$ | $+1.38$ | — | $+4.23$ | $+0.92$ | $+3.02$ | $+12.38\text{ K}$ |
| `SSNO` $\to$ `SECS-OP` (B1, $N=32$) | $+21.72\text{ K}$ | $+7.25\text{ K}$ | $+1.38$ | — | $+4.23$ | $+0.92$ | $+0.73$ | $+14.47\text{ K}$ |
| `SSNO` $\to$ `Nd0.70Eu0.30` (B1, $N=32$) | $+18.22\text{ K}$ | $+5.77\text{ K}$ | $0.00$ | — | $+3.72$ | $+1.84$ | $+0.21$ | $+12.45\text{ K}$ |
| `SSNO` $\to$ `SCE0.2` (A1, $N=20$) | $+12.69\text{ K}$ | $+5.78\text{ K}$ | $0.00$ | $+0.35$ | $+2.36$ | $+1.82$ | $+1.26$ | $+6.91\text{ K}$ |
| `SSNO` $\to$ `Nd0.70Eu0.30` (A1, $N=20$) | $+18.22\text{ K}$ | $+3.39\text{ K}$ | $0.00$ | $-0.03$ | $+2.08$ | $+1.21$ | $+0.13$ | $+14.83\text{ K}$ |

#### 4D. Consistency with Electronic-Structure Studies & Decisive Experimental Test

Independent theory and spectroscopy provide context for the empirical trends without closing the dimensionality question:
- Wannier projections (`arXiv:2002.12300` Table 1) report nearly flat Ni-$3d_{x^2-y^2}$ $c$-axis hopping ($|t_{[0,0,1]}^{\rm Ni}| = 43, 38, 33, 44\text{ meV}$ for La, Pr, Nd, Eu) alongside strongly growing $R$-$5d$ hopping ($22 \to 214\text{ meV}$).
- 10-band DFT+DMFT and 2D D$\Gamma$A (`arXiv:2512.20529` Table 1) find $<0.5\%$ change in Ni-$3d_{x^2-y^2}$ hoppings under $>5\%$ $c$ contraction at fixed $a$, whereas shrinking $a$ to $3.87\text{ Å}$ raises $|t|$ ($379 \to 393\text{ meV}$) and yields $T_c^{\rm max} \approx 40\text{ K}$ in a 2D model—qualitatively matching our $N=32$ in-plane $a$ correlation ($r=-0.611, p=0.0004$).
- Freestanding release of $\mathrm{Nd}_{0.85}\mathrm{Sr}_{0.15}\mathrm{NiO}_2$/NGO (`arXiv:2402.05104`) contracts $c$ ($3.323 \to 3.298\text{ Å}$) while lowering $T_{c,50\%}$ ($23.2 \to 15.0\text{ K}$) as $a$ expands ($3.863 \to 3.900\text{ Å}$); Ni $L$-edge RIXS (`arXiv:2507.18373`) observes smaller $J_1 = 46.6 \pm 4.9\text{ meV}$ in OP SECS than in PSNO ($57.3 \pm 7.1\text{ meV}$), and quantum-chemical calculations (`arXiv:2611.25907`) find decreasing $|J_{\rm out}|$ from La to Eu.
- **Experimental test capable of separating the alternatives:** Synthesize thickness-matched ($d \ge 15\text{ nm}$ to remain in the 3D slab limit, paired with matched thin controls), optimally doped ($p_{\rm eff}=0.17$), single-substrate (LSAT or NGO) **Ca-only** $\mathrm{Sm}_{0.83}\mathrm{Ca}_{0.17}\mathrm{NiO}_2$ ($\sigma^2 = 0.237 \times 10^{-3}\text{ Å}^2$, zero $\mathrm{Eu}^{2+}$ magnetism) alongside **Sr-only** $\mathrm{Sm}_{0.83}\mathrm{Sr}_{0.17}\mathrm{NiO}_2$ ($\sigma^2 = 4.623 \times 10^{-3}\text{ Å}^2$) and `SCE0.2`, measuring orbital slopes $(dH_{c2}^{\parallel}/dT)_{T_c}$ and $(dH_{c2}^{\perp}/dT)_{T_c}$ close to $T_c$ (where Pauli/JP exchange vanishes linearly relative to orbital fields) and $H_{c2}(\theta)$ at matched reduced temperatures $t = T/T_{c0}$.

---

## Verification

All dataset integrity assertions (single-source provenance `"+" not in src`, stoichiometry $\sum_i x_i = 1$, and $T_{c,0} \le T_{c,50\%} \le T_{c,\rm onset}$ on every row), Shannon VIII-fold variance calculations, non-circular Lawrence-Doniach and thin-film anisotropy inversions, Fisher-WHH-JP and polar-angular-spread simulations of Yang et al.'s Eq. (2), BKT ceilings, Ranna et al. Abrikosov-Gor'kov budgets, previous-table fragility reproductions, single-source OLS and partial-correlation models ($N=20, 21, 23, 32$ and LSAT $N=11, 16$), 10,000-permutation Freedman-Lane tests, LOO and leave-family-out diagnostics, statistical power/MDE simulations, and counterfactual decompositions are verified by [`verify.py`](file:///workspace/submission/PC-003563/verify.py).

- **Environment:** Python 3 standard library + `numpy` + `scipy` only; zero network calls and zero external file reads.
- **Command run:** `python3 -W error /workspace/submission/PC-003563/verify.py`
- **Outcome:** Exit code `0`, zero warnings, all assertions passed in **~4.2 s**, matching every numerical value reported in this document and in [`CHANGES.md`](file:///workspace/submission/PC-003563/CHANGES.md).

---

## Sources

Every source cited in this analysis was downloaded into `/workspace/work/PC-003563/papers/` and audited directly:

1. S. L. E. Chow, Z. Luo & A. Ariando, *High-temperature Superconducting Oxide without Copper at Ambient Pressure*, `arXiv:2410.00144` (<https://arxiv.org/abs/2410.00144>); published in *Nature* **642**, 58–63 (2025).
2. M. Yang et al., *Enhanced Superconductivity and Mixed-dimensional Behaviour in Infinite-layer Samarium Nickelate Thin Films*, `arXiv:2503.18346` (<https://arxiv.org/abs/2503.18346>); *Nat. Commun.* **17**, 2761 (2026).
3. M. Wang, K. Jiang, T. Ying, T. Wu, J. Cheng, J. Hu & X. Chen, *Recent progress in nickelate superconductors*, `arXiv:2509.08386` (<https://arxiv.org/abs/2509.08386>); *Natl. Sci. Rev.* **nwaf373** (2025).
4. M. Yang, J. Tang, X. Wu et al., *Field re-entrant superconductivity in Eu-doped infinite-layer nickelates*, `arXiv:2508.14666` (<https://arxiv.org/abs/2508.14666>).
5. K. Rubi, K. Y. Yip, E. Krenkel, ..., S. L. E. Chow, ..., A. Ariando & N. Harrison, *High-field-stabilized reentrant superconductivity in infinite-layer nickelate thin films*, `arXiv:2508.16290` (<https://arxiv.org/abs/2508.16290>).
6. Y. Yan, Y. Chan, X. Hong, S. L. E. Chow, ..., A. Ariando & J. Wang, *Persistent paramagnons in high-temperature infinite-layer nickelate superconductors*, `arXiv:2507.18373` (<https://arxiv.org/abs/2507.18373>).
7. V. Christiansson & K. Held, *Substrate and cation engineering for optimizing superconductivity in infinite-layer nickelates*, `arXiv:2512.20529` (<https://arxiv.org/abs/2512.20529>).
8. H. Huang, Z. Fu, X. Wu, D. Li, L. Qiao & M. Yang, *Evidence for Clean $d$-Wave Superconductivity in Samarium Nickelates*, `arXiv:2512.20928` (<https://arxiv.org/abs/2512.20928>).
9. T. C. Wang, S. P. Harvey, ..., H. Y. Hwang, *Evolution of the Superfluid Density in Infinite-Layer Nickelates*, `arXiv:2603.05606` (<https://arxiv.org/abs/2603.05606>).
10. P. Yang, J. Zhao, Z. Fu, ..., J. Cheng, *Superconducting dome and field-enhanced superconductivity of PLD synthesized $\mathrm{Nd}_{1-x}\mathrm{Eu}_x\mathrm{NiO}_2$ thin films*, `arXiv:2607.10332` (<https://arxiv.org/abs/2607.10332>).
11. K. Murugesan, Q. Deng & M.-B. Lepetit, *In-plane and out-of-plane exchange interactions in infinite-layer nickelates $R\mathrm{NiO}_2$ ($R = \mathrm{La}$–$\mathrm{Lu}$)*, `arXiv:2611.25907` (<https://arxiv.org/abs/2611.25907>).
12. W. Xu, Z. Fu, ..., Y. Zhang & L. Qiao, *Decoupled symmetries of phase coherence and pairing in Eu-doped infinite-layer nickelates*, `arXiv:2611.40196` (<https://arxiv.org/abs/2611.40196>).
13. G. Ranna, R. Grasset, ..., H. Y. Hwang, A. P. Mackenzie & B. H. Goodge, *Disorder-induced suppression of superconductivity in infinite-layer nickelates*, `arXiv:2506.09543` (<https://arxiv.org/abs/2506.09543>); *Phys. Rev. Lett.* **135**, 126501 (2025).
14. Y. Lee, X. Wei, ..., H. Y. Hwang, *Millimeter-scale freestanding superconducting infinite-layer nickelate membranes*, `arXiv:2402.05104` (<https://arxiv.org/abs/2402.05104>); *Nat. Synth.* (2025).
15. S. L. E. Chow, K. Rubi, ..., A. Ariando, *Dimensionality control and rotational symmetry breaking superconductivity in square-planar layered nickelates*, `arXiv:2301.07606` (<https://arxiv.org/abs/2301.07606>).
16. W. Wei, W. Sun, ..., Y. Nie & Z. Shi, *Large upper critical fields and dimensionality crossover of superconductivity in the infinite-layer nickelate $\mathrm{La}_{0.8}\mathrm{Sr}_{0.2}\mathrm{NiO}_2$*, `arXiv:2304.14196` (<https://arxiv.org/abs/2304.14196>); *Phys. Rev. B* **107**, L220503 (2023).
17. W. Sun, Y. Li, ..., Y. Nie, *Evidence for Anisotropic Superconductivity Beyond Pauli Limit in Infinite-Layer Lanthanum Nickelates*, `arXiv:2204.13264` (<https://arxiv.org/abs/2204.13264>); *Adv. Mater.* **35**, 2303400 (2023).
18. K. Lee, B. Y. Wang, ..., H. Y. Hwang, *Linear-in-temperature resistivity for optimally superconducting $(\mathrm{Nd,Sr})\mathrm{NiO}_2$*, `arXiv:2203.02580` (<https://arxiv.org/abs/2203.02580>); *Nature* **619**, 288–292 (2023).
19. N. N. Wang, M. W. Yang, ..., J.-G. Cheng, *Pressure-induced monotonic enhancement of $T_c$ to over 30 K in superconducting $\mathrm{Pr}_{0.82}\mathrm{Sr}_{0.18}\mathrm{NiO}_2$ thin films*, `arXiv:2109.12811` (<https://arxiv.org/abs/2109.12811>); *Nat. Commun.* **13**, 4367 (2022).
20. S. Zeng, C. Li, L. E. Chow, ..., A. Ariando, *Superconductivity in infinite-layer nickelate $\mathrm{La}_{1-x}\mathrm{Ca}_x\mathrm{NiO}_2$ thin films*, `arXiv:2105.13492` (<https://arxiv.org/abs/2105.13492>); *Sci. Adv.* **8**, eabl9927 (2022).
21. M. Osada, B. Y. Wang, ..., H. Y. Hwang, *Nickelate Superconductivity without Rare-Earth Magnetism: $(\mathrm{La,Sr})\mathrm{NiO}_2$*, `arXiv:2105.13494` (<https://arxiv.org/abs/2105.13494>); *Adv. Mater.* **33**, 2104083 (2021).
22. B. Y. Wang, D. Li, ..., H. Y. Hwang, *Isotropic Pauli-Limited Superconductivity in the Infinite-Layer Nickelate $\mathrm{Nd}_{0.775}\mathrm{Sr}_{0.225}\mathrm{NiO}_2$*, `arXiv:2012.06560` (<https://arxiv.org/abs/2012.06560>); *Nat. Phys.* **17**, 473–477 (2021).
23. M. Osada et al., *A Superconducting Praseodymium Nickelate with Infinite Layer Structure*, `arXiv:2006.13369` (<https://arxiv.org/abs/2006.13369>); *Nano Lett.* **20**, 5735–5740 (2020).
24. E. Been, W.-S. Lee, H. Y. Hwang, ..., T. P. Devereaux, *Electronic Structure Trends Across the Rare-Earth Series in Superconducting Infinite-Layer Nickelates*, `arXiv:2002.12300` (<https://arxiv.org/abs/2002.12300>); *Phys. Rev. X* **11**, 011050 (2021).

---

## Comparison with known results

- **Prior Physics Commons GitHub submissions:** Zero prior submissions existed for `PC-003563`; this submission is a revision of our initial submission on issue #11914 addressing all three reviewer requests (detailed in [`CHANGES.md`](file:///workspace/submission/PC-003563/CHANGES.md)).
- **Vs. Chow, Luo & Ariando (`arXiv:2410.00144`) and Wang et al. (`arXiv:2509.08386`, Sec. II(b)):** Both highlighted near-40 K superconductivity in co-doped $\mathrm{SmNiO}_2$ alongside small $c$-axis spacing and low resistivity while leaving the mechanism open. Our strictly single-source audit decouples `2410.00144`'s structural STEM/XRD composition ($\mathrm{Sm}_{0.74}\mathrm{Eu}_{0.06}\mathrm{Ca}_{0.01}\mathrm{Sr}_{0.19}\mathrm{NiO}_2$) from its Fig. 3 superconducting film ($\mathrm{Sm}_{0.79}\mathrm{Eu}_{0.12}\mathrm{Ca}_{0.04}\mathrm{Sr}_{0.05}\mathrm{NiO}_2$, $\rho_0 \approx 0.155\text{ m}\Omega\cdot\text{cm}$), shows that the expanded 32-film single-source dataset supports a consistent negative effect of in-plane lattice spacing $a$ ($r = -0.611, p = 0.0004$, surviving removal of the 4 `Nd-Eu` films at $p = 0.0022$), and isolates a large $+12.4\text{–}14.8\text{ K}$ Eu-associated residual in NGO SECNO and LSAT $\mathrm{Nd}_{0.70}\mathrm{Eu}_{0.30}\mathrm{NiO}_2$ that remains unexplained by $(a, \sigma^2, |p_{\rm eff}-0.17|, \log_{10}\rho_0)$.
- **Vs. Yang et al. (`arXiv:2503.18346`):** Yang et al. inferred a 2D $\to$ 3D dimensionality enhancement from $\beta'(9\text{ T}) = 0.604 \to 0.014 \to 0.624 \to 0.897$ across LSAT films. Beyond `2503.18346`, we (1) document the simultaneous doping, $\rho_0$, and mixed-valent $\sigma^2(r_A)$ confounders (including the Fig. 4b/S9 vs. Fig. 4a legend swap), (2) replace fixed-$\gamma$ LD estimates with a non-circular anisotropy-inversion analysis showing that an unmeasured $\ge 1.92\times$ reduction in $\gamma_{\rm orb}$ would be needed for `SCE0.2` to exceed `SSNO` in $r_{\rm LD}$, while `SCSE0.06`'s $\beta'=0.014$ is explained by thin-film confinement at $t_{9\text{ T}}=0.954$ for any $\gamma_{\rm orb}<2.68$, and (3) demonstrate via the Fisher-WHH-JP equation (`arXiv:2508.14666`) that isotropic $\mathrm{Eu}^{2+}$ magnetism and field-enhanced superconductivity inflate a purely 2D orbital film to $\beta'=0.34\text{–}1.00$.
- **Vs. comparative 2020–2026 literature:** By enforcing strict single-source provenance across 39 single-film entries and computing explicit 80%-power minimum detectable correlations ($|\rho| \ge 0.83\text{–}1.00$ for $N=4\text{--}8$), this revision shows why the published record neither establishes nor rules out a superconducting-dimensionality mechanism, and specifies the matched-thickness, non-magnetic Ca-only vs. Sr-only vs. Eu-doped experiment needed to separate orbital anisotropy from $\sigma^2(r_A)$, disorder, and Eu-specific electronic effects.
