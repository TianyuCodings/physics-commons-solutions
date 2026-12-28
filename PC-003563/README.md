# PC-3563: Does smaller-cation doping raise Tc in SmNiO₂ through superconducting dimensionality?

# PC-003563: Does smaller-cation doping raise $T_c$ in $\mathrm{SmNiO}_2$ through superconducting dimensionality?

## Result

**No.** Replacing $\mathrm{Sr}^{2+}$ with smaller $\mathrm{Ca}^{2+}$ and mixed-valent $\mathrm{Eu}^{2+}/\mathrm{Eu}^{3+}$ cations in infinite-layer $\mathrm{SmNiO}_2$ does **not** raise $T_c$ through a crossover in superconducting dimensionality (increased interlayer coherence or reduced anisotropy). Five converging quantitative audits across 27 published infinite-layer nickelate thin films (2020–2026) establish why:

1. **Common-criterion harmonization exposes three simultaneous confounders in the LSAT series of Yang et al. (`arXiv:2503.18346` / *Nat. Commun.* 2026):** Comparing $\mathrm{Sm}_{0.80}\mathrm{Sr}_{0.20}\mathrm{NiO}_2$ (`SSNO`) with $\mathrm{Sm}_{0.75}\mathrm{Ca}_{0.05}\mathrm{Eu}_{0.20}\mathrm{NiO}_2$ (`SCE0.2`) under harmonized midpoint ($T_{c,50\%}$: $9.78 \to 22.47\text{ K}$, $+129.8\%$), zero-resistance ($T_{c,0}$: $5.8 \to 20.2\text{ K}$), and onset ($T_{c,\rm onset}$: $16.0 \to 32.5\text{ K}$, $+103.1\%$) criteria shows that the two samples are **not** matched in effective hole doping, disorder, or A-site size variance:
   - `SSNO` ($p_{\rm eff}=0.200$, $R_H$ sign reversal at $T_{\rm cross} \approx 45\text{ K}$) and `SCSE0.06` ($p_{\rm eff}=0.236$, $T_{\rm cross} \approx 62\text{ K}$; correcting an inadvertent legend swap between `SSNO` and `SCSE0.06` in Figs. 4b and S9 vs. Fig. 4a of `arXiv:2503.18346`) sit on the **overdoped** side of the dome, whereas `SCE0.2` ($p_{\rm eff} = 0.170$ at $f_{\rm Eu^{2+}} = 0.60$, or $0.184$ at the XAS-measured $f_{\rm Eu^{2+}} = 0.67$ of `arXiv:2508.16290`; $R_H < 0$ everywhere) sits directly at the **optimal dome peak** (independently confirmed by the full $\mathrm{Sm}_{0.95-x}\mathrm{Ca}_{0.05}\mathrm{Eu}_x\mathrm{NiO}_2$ phase diagram of `arXiv:2508.14666`, where $R_H$ reverses sign only for $x > 0.24$).
   - Residual resistivity drops $3.9\times$ from `SSNO` ($\rho_0 = 0.310\text{ m}\Omega\cdot\text{cm}$) to `SCE0.2` ($\rho_0 = 0.080\text{ m}\Omega\cdot\text{cm}$; Fig. 1h/S5 of `arXiv:2503.18346`) and $\sim 20\times$ to NGO-grown `SECS-S5/OP` ($\rho_0 \sim 0.015\text{ m}\Omega\cdot\text{cm}$, $T_{c,50\%} = 31.7\text{ K}$).
   - Accounting explicitly for mixed-valent VIII-coordinated Shannon ionic radii ($\mathrm{Sm}^{3+}=1.079$, $\mathrm{Eu}^{3+}=1.066$, $\mathrm{Ca}^{2+}=1.120$, $\mathrm{Eu}^{2+}=1.250$, $\mathrm{Sr}^{2+}=1.260\text{ Å}$), replacing Sr with Ca + Eu cuts the A-site ionic-radius variance $\sigma^2(r_A)$ by **$-40.0\%$** from `SSNO` ($5.242 \times 10^{-3}\text{ Å}^2$) to `SCE0.2` ($3.143 \times 10^{-3}\text{ Å}^2$ at $f_{\rm Eu^{2+}}=0.60$; **$-34.5\%$** at $f_{\rm Eu^{2+}}=0.67$; and **$-32.0\%$** at matched $p_{\rm eff}=0.17$ relative to $\mathrm{Sm}_{0.83}\mathrm{Sr}_{0.17}\mathrm{NiO}_2$'s $4.623 \times 10^{-3}\text{ Å}^2$).

2. **The apparent 2D $\to$ 3D trend in Yang et al.'s $\beta'(9\text{ T})$ is a composite of finite-film-thickness confinement, reverse causality from shrinking $\xi_{ab}(0)$, and $\mathrm{Eu}^{2+}$ Jaccarino-Peter fitting bias — not Lawrence-Doniach layer coupling:**
   - **Lawrence-Doniach sign reversal:** Intrinsic layer decoupling transitions *from 3D near $T_c$ to 2D on cooling* and requires $r_{\rm LD} = 2[\xi_c(0)/c]^2 < 1$. All four Sm-based films in `arXiv:2503.18346` are already deep in the 3D Lawrence-Doniach regime ($r_{\rm LD} = 13.49\text{–}49.79$ for $\gamma=2$, and still $3.37\text{–}12.45$ for $\gamma=4$), and raising $T_c$ cuts $\xi_{ab}(0)$ nearly in half ($3.30 \to 1.70\text{ nm}$) while $c$ contracts by only $1.0\%$, so **$r_{\rm LD}$ actually decreases by $3.69\times$ from `SSNO` to `SCE0.2`**.
   - **Finite-film-thickness confinement ($d/1.84$ vs. $\xi_c(t)$):** At film thickness $d = 9.0\text{ nm}$, the Saint-James–de Gennes / Tinkham thin-film crossover occurs at $\xi_c(t) = d/1.84 = 4.89\text{ nm}$. At fixed $H_0 = 9\text{ T}$, `SCSE0.06` is probed at $t = T_c(9\text{ T},90^\circ)/T_{c0} = 9.8/10.27 = 0.954$, where $\xi_c(t) = 6.54\text{ nm} > 4.89\text{ nm}$ (strictly inside the 2D slab regime $\implies \beta' = 0.014$), whereas `SSNO` is probed at $t = 6.1/9.78 = 0.624$, where $\xi_c(t) = 2.69\text{ nm} < 4.89\text{ nm}$ (3D slab $\implies \beta' = 0.604$). Simultaneously, $\sqrt{12}\,\xi_{ab}(0)/d$ drops from $1.270 > 1$ (`SSNO`) to $0.654 < 1$ (`SCE0.2`): higher $T_c$ shrinks $\xi_{ab}(0)$, automatically making fixed-thickness films behave more 3D (**reverse causation**). Directly confirming this, along a **fixed-composition thickness ladder** of $\mathrm{Sm}_{0.79}\mathrm{Eu}_{0.12}\mathrm{Ca}_{0.04}\mathrm{Sr}_{0.05}\mathrm{NiO}_2$, thinning the film from $9.0\text{ nm}$ (`SCSE0.12`/LSAT, $T_{c,0}=5.9\text{ K}$) to $4.5\text{ nm}$ (`SECS-S4`/NGO, $T_{c,50\%}=22.1\text{ K}$) to $1.5\text{ nm}$ (`SECS-v1`/NGO, strictly 2D slab with $t_{\rm cr}^{\rm film} = -1.185 < 0$) *increases* $T_{c,0}$ to $27.1\text{ K}$ ($T_{c,\rm onset}\approx 37\text{ K}$).
   - **Algebraic breakdown and Jaccarino-Peter fit bias in Yang et al.'s Eq. (2):** In `SCE0.2`, field-enhanced superconductivity gives $T_c(9\text{ T}, 90^\circ) \approx 23.2\text{ K} > T_{c0} = 22.47\text{ K}$, which is algebraically unattainable by Eq. (2) at fixed $T_{c0}$ for any $\beta' > 0$. Solving the Fisher-WHH-Jaccarino-Peter equation (`arXiv:2508.14666` Methods) for a **strictly 2D Tinkham orbital film** ($\beta'_{\rm true} = 0$) with isotropic $\mathrm{Eu}^{2+}$ exchange ($H_J = -30$ to $-40\text{ T}$, $\alpha = 3.0\text{–}3.5$, $\lambda_{\rm so} = 1.1\text{–}1.5$) inflates fixed-$T_{c0}$ fitted $\beta'$ from $0.198$ (pure WHH digamma curvature) to **$0.338\text{–}0.498$**, and drives floated-$T_{c0}$ $\beta'$ to **$1.000$** at $H_J = -40\text{ T}$. Similarly, a $\sigma_\theta = 3^\circ\text{–}5^\circ$ polar angular spread on a pure 2D Tinkham curve inflates fitted $\beta'$ to **$0.513\text{–}0.747$** with RMS $< 0.01\text{ K}$.

3. **Interlayer phase coherence cannot quantitatively generate a $2\times$ $T_c$ jump, whereas calibrated $d$-wave disorder pair-breaking can:** Measured BKT-to-mean-field ratios $T_{\rm BKT}/T_{\rm MF} = 0.952$ in MBE $\mathrm{La}_{0.8}\mathrm{Sr}_{0.2}\mathrm{NiO}_2$ (`arXiv:2204.13264`) and $0.85\text{–}0.93$ in $\mathrm{Nd}_{1-x}\mathrm{Sr}_x\mathrm{NiO}_2$/LSAT (`arXiv:2603.05606`) cap any 2D $\to$ 3D phase-coherence boost at **$\le 5.0\text{–}17.6\%$**, and phase coherence cannot raise the pairing onset ($+103.1\%$) or orbital $H_{c2,c}^{\rm GL}(0) = \Phi_0/(2\pi\xi_{ab}^2)$ ($30.2 \to 113.9\text{ T}$, $3.77\times$). By contrast, applying the experimentally calibrated $d$-wave Abrikosov-Gor'kov law of Ranna et al. (`arXiv:2506.09543`, $C \in [3, 40]\text{ K}/(\text{m}\Omega\cdot\text{cm})$) at modest $C = 3\text{–}10\text{ K}/(\text{m}\Omega\cdot\text{cm})$ lowers `SCE0.2`'s $T_{c,50\%}$ by **$-3.56$ to $-14.00\text{ K}$** when degraded to `SSNO`'s $\rho_0 = 0.310$, reproduces `SCSE0.12`'s $14.30\text{ K}$ midpoint bracket ($18.51\text{–}6.30\text{ K}$), and collapses Ca-free $\mathrm{Sm}_{0.8}\mathrm{Eu}_{0.2}\mathrm{NiO}_2$ ($\rho_0 = 1.20\text{ m}\Omega\cdot\text{cm}$) to $0\text{ K}$ (matching observed $T_{c,0} = 0\text{ K}$).

4. **Controlled multivariable regressions and direct experimental controls show null independent effects of both $c$-axis spacing and angular 3D dimensionality:**
   - Across $N = 23$ films with strictly published $T_{c,50\%}$ ($R^2 = 0.652$, $\text{RMSE} = 3.73\text{ K}$) and $N = 27$ films with $T_{c,\rm onset}$ ($R^2 = 0.790$, $\text{LOO-}R^2 = 0.610$), controlling for $(a, \sigma^2(r_A), |p_{\rm eff}-0.17|, \log_{10}\rho_0)$ renders **$c$-axis spacing completely non-significant**: $\text{partial } r(c, T_{c,50\%}) = -0.069$ ($t\text{-}p = 0.7797$, 10,000-permutation $p = 0.7815$) and $\text{partial } r(c, T_{c,\rm onset}) = -0.279$ ($p = 0.1970$, perm-$p = 0.1915$). Conversely, **in-plane $a$** ($r = -0.484, p = 0.0357$; $-0.520, p = 0.0110$), **doping distance $|p_{\rm eff}-0.17|$** ($-0.503, p = 0.0282$; $-0.638, p = 0.0011$), and **disorder $\log_{10}\rho_0$** ($-0.479, p = 0.0381$; $-0.636, p = 0.0011$) are all robust across $f_{\rm Eu^{2+}} \in [0.50, 0.75]$, $p_{\rm opt} \in [0.16, 0.18]$, alternative radii, and $\rho_0$ conventions.
   - On matched-substrate **LSAT** ($a = 3.868\text{ Å}$ fixed, $N = 12$ for $T_{c,50\%}$), $c$-axis spacing is strictly null (bivariate $r = +0.013, p = 0.9677$; partial $r = +0.044, p = 0.9108$), while $\sigma^2(r_A)$ is strongly negative (bivariate $r = -0.779, p = 0.0028$; partial $r = -0.608, p = 0.0825$, perm-$p = 0.0944$).
   - Across direct dimensionality benchmarks, strictly fitted low-$T$ $\beta_{\rm 3D}$ ($N=4$: $r = +0.222, p = 0.7783$ for $T_{c,50\%}$; $r = +0.041, p = 0.9587$ for $T_{c,\rm onset}$), low-$T$ anisotropy $\gamma$ ($N=7$: $r = +0.197, p = 0.6713$; $r = +0.052, p = 0.9112$), and every combined $\beta_{\rm 3D}/\beta'$ specification ($N=7$ and $N=8$) are statistically non-significant after controlling for $c$ and $\sigma^2(r_A)$ ($p > 0.12$). Within Yang et al.'s 4 films alone, controlling for $\sigma^2(r_A)$ reduces $\text{partial } r(\beta', T_{c,50\%} \mid \sigma^2)$ to $+0.173$ ($p = 0.889$).
   - Three direct experimental controls confirm these statistics: (i) freestanding release of $\mathrm{Nd}_{0.85}\mathrm{Sr}_{0.15}\mathrm{NiO}_2$/NGO (`arXiv:2402.05104`) *shrinks* $c$ ($3.323 \to 3.298\text{ Å}$) while *dropping* $T_{c,\rm onset}$ ($25.7 \to 18.0\text{ K}$) and $T_{c,0}$ ($20.7 \to 11.9\text{ K}$); (ii) PLD $\mathrm{Nd}_{0.70}\mathrm{Eu}_{0.30}\mathrm{NiO}_2$/LSAT (`arXiv:2607.10332`) has identical $a = 3.868\text{ Å}$ and $c = 3.310\text{ Å}$ to `SSNO` ($c = 3.307\text{ Å}$) yet achieves $T_{c,\rm onset} = 31.3\text{ K}$, $T_{c,50\%} = 28.0\text{ K}$, $T_{c,0} = 24.2\text{ K}$; and (iii) $\mathrm{La}_{0.80}\mathrm{Ca}_{0.20}\mathrm{NiO}_2$/STO (`arXiv:2301.07606`, $d=15\text{ nm}$) is the most 3D nickelate ($\beta_{\rm 3D} = 0.87$) yet has the lowest $T_{c,50\%} = 8.0\text{ K}$.

5. **Quantitative decomposition and remaining open residual:** The 5-covariate regression explains **$+9.43\text{ K}$ (74.3%)** of `SSNO` $\to$ `SCE0.2` ($\Delta T_{c,50\%} = +12.69\text{ K}$): $\log_{10}\rho_0$ ($+3.48\text{ K}$), $\sigma^2(r_A)$ ($+2.84\text{ K}$), $|p_{\rm eff}-0.17|$ ($+2.83\text{ K}$), and $c$ ($+0.28\text{ K}$), with residual $+3.26\text{ K}$ ($< 1\times\text{RMSE}$). However, for `SSNO` $\to$ `SECS-S5/OP` ($\Delta T_{c,50\%} = +21.92\text{ K}$, predicted $+12.74\text{ K}$, residual $+9.18\text{ K}$) and especially `SSNO` $\to$ `Nd0.70Eu0.30` ($\Delta T_{c,50\%} = +18.22\text{ K}$ at identical $a, c$ and nearly identical $\rho_0$, predicted $+4.72\text{ K}$, residual **$+13.50\text{ K}$**), a substantial **Eu-specific positive residual** persists that is unrelated to $c$-axis compression or 3D interlayer coherence.

---

## Claim

**`partial result`**

This work rigorously answers the dimensionality, interlayer-coherence, common-criterion, and structural-control questions posed in PC-003563 by showing—from published transport, upper-critical-field, BKT, disorder, and structural datasets—that superconducting dimensionality and $c$-axis spacing do **not** explain the $T_c$ enhancement in smaller-cation-doped $\mathrm{SmNiO}_2$, while decomposing 74% of the `SSNO` $\to$ `SCE0.2` enhancement into reduced disorder ($\rho_0$), reduced mixed-valent A-site variance ($\sigma^2(r_A)$), and optimal effective hole doping ($p_{\rm eff} \approx 0.17$). It is a **partial result** rather than a full solution because (i) no published study yet synthesizes matched-doping, matched-$\rho_0$ single-dopant $\mathrm{Sm}_{0.83}\mathrm{Sr}_{0.17}\mathrm{NiO}_2$ vs. $\mathrm{Sm}_{0.83}\mathrm{Ca}_{0.17}\mathrm{NiO}_2$ films on LSAT/NGO, and (ii) a $+9.2$ to $+13.5\text{ K}$ Eu-specific residual in `SECS-S5/OP` and `Nd0.70Eu0.30` remains microscopically unresolved (pointing to Eu-specific topotactic defect chemistry, $f$-electron screening, or correlated electronic-structure effects independent of 3D superconducting dimensionality).

---

## Which open part

PC-003563 stems from three primary sources that explicitly left the mechanism of high-$T_c$ smaller-cation-doped $\mathrm{SmNiO}_2$ open:

- **Chow, Luo & Ariando (`arXiv:2410.00144` p. 10 / *Nature* 642, 58–63 (2025)):** Demonstrated near-40 K onset and $T_{c,0} = 27.1\text{–}31\text{ K}$ in $(\mathrm{Sm,Eu,Ca,Sr})\mathrm{NiO}_2$/NGO with the smallest $c$-axis lattice spacing ($c \approx 3.26\text{–}3.29\text{ Å}$), and posed whether smaller A-site cations raise $T_c$ via chemical-pressure shrinkage of $c$, reduced disorder, or altered electronic dimensionality.
- **Yang et al. (`arXiv:2503.18346` p. 9 / *Nat. Commun.* 17, 2761 (2026)):** Grown on LSAT ($a = 3.868\text{ Å}$), reported an onset jump from $15\text{–}16\text{ K}$ (`SSNO`) to $32.5\text{ K}$ (`SCE0.2`) accompanied by an increase in their 9 T angular fit weight $\beta'$ ($0.604 \to 0.014 \to 0.624 \to 0.897$), proposing a causal link between smaller $c$-axis spacing, mixed-dimensional/3D superconductivity, and enhanced $T_c$, while noting that disentangling doping, disorder, variance, and dimensionality remained open.
- **Wang et al. (`arXiv:2509.08386` / *Natl. Sci. Rev.* nwaf373 (2025), Sec. II(b)):** Explicitly restated the problem as open: *"Recently, $\mathrm{Sm}_{1-x}\mathrm{Sr}_x\mathrm{NiO}_2$ and co-doped variants incorporating Eu and Ca have achieved transition temperatures approaching 40 K. These co-doped compounds exhibit remarkably low resistivity—on the order of $0.01\text{ m}\Omega\cdot\text{cm}$—and a record-small $c$-axis lattice parameter. The origin of this improvement remains unclear, calling for further experimental and theoretical investigation."*

Specifically, we address all four analytical clauses of PC-003563:
1. Comparing $T_c$ across Sr-only and Ca/Eu-doped $\mathrm{SmNiO}_2$ under harmonized transport criteria ($T_{c,\rm onset}$, $T_{c,50\%}$, $T_{c,0}$, $T_M$, and $\Delta T_c$) alongside actual hole doping, epitaxial strain, and film quality ($\rho_0$).
2. Testing whether changes in superconducting dimensionality ($\xi_c$, $r_{\rm LD}$, $\gamma$, $\beta_{\rm 3D}$, $\beta'$) are intrinsic interlayer coherence effects or finite-thickness / magnetic-exchange fitting artifacts.
3. Bounding quantitatively whether interlayer phase coherence can explain a $\sim 2\times$ increase in $T_c$.
4. Determining statistically whether $c$-axis spacing or superconducting dimensionality retains explanatory power for $T_c$ after controlling for $a$, $\sigma^2(r_A)$, actual hole doping, and $\rho_0$.

---

## Derivation

### 1. Harmonized Transport Audit & Mixed-Valent A-Site Variance

In the $P4/mmm$ infinite-layer structure ($R\mathrm{NiO}_2$), the A-site cation sits in 8-fold cubic coordination between adjacent $\mathrm{NiO}_2$ planes. Using Shannon VIII-coordinated effective ionic radii ($r_{\mathrm{La}^{3+}}=1.160$, $r_{\mathrm{Pr}^{3+}}=1.126$, $r_{\mathrm{Nd}^{3+}}=1.109$, $r_{\mathrm{Sm}^{3+}}=1.079$, $r_{\mathrm{Eu}^{3+}}=1.066$, $r_{\mathrm{Ca}^{2+}}=1.120$, $r_{\mathrm{Eu}^{2+}}=1.250$, $r_{\mathrm{Sr}^{2+}}=1.260\text{ Å}$), an A-site composition $\{x_i\}$ with Eu split into divalent fraction $f_{\rm Eu^{2+}}$ and trivalent fraction $(1 - f_{\rm Eu^{2+}})$ has mean radius $\langle r_A \rangle$, ionic-radius variance $\sigma^2(r_A)$, and effective hole doping $p_{\rm eff}$ given by:

$$\langle r_A \rangle = \sum_{\alpha} x_\alpha r_\alpha, \qquad \sigma^2(r_A) = \sum_{\alpha} x_\alpha (r_\alpha - \langle r_A \rangle)^2, \qquad p_{\rm eff} = x_{\rm Sr} + x_{\rm Ca} + f_{\rm Eu^{2+}}\, x_{\rm Eu}.$$

Direct Eu $M_5$-edge XAS on topotactically reduced SECNO (`arXiv:2508.16290` Extended Data Fig. 7) measures $f_{\rm Eu^{2+}} = 0.67$, closely matching the $f_{\rm Eu^{2+}} \approx 0.60$ baseline used in `arXiv:2503.18346`. All analyses below use $f_{\rm Eu^{2+}} = 0.60$ as baseline and test invariance across $f_{\rm Eu^{2+}} \in [0.40, 0.80]$ and the alternative radii convention of `arXiv:2301.07606`.

| Sample (Source) | Sub. | $c$ (Å) | $T_{c,\rm on}$ (K) | $T_{c,50\%}$ (K) | $T_{c,0}$ (K) | $\Delta T_c$ (K) | $\rho_0$ (m$\Omega\cdot$cm) | $p_{\rm eff}$ ($f=0.60$) | $\langle r_A \rangle$ (Å) | $\sigma^2(r_A)$ ($10^{-3}\text{ Å}^2$) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `SSNO` (`2503.18346`) | LSAT | 3.307 | 16.0 | 9.78 | 5.8 | 10.2 | 0.3100 | 0.200 | 1.1152 | 5.242 |
| `SCSE0.06` (`2503.18346`) | LSAT | 3.296 | 15.0 | 10.27 | 8.7 | 6.3 | 0.0315 | 0.236 | 1.1196 | 5.646 |
| `SCSE0.12` (`2503.18346`) | LSAT | 3.260 | 24.0 | 14.30 | 5.9 | 18.1 | 0.3350 | 0.162 | 1.1014 | 3.318 |
| `SCE0.2` (`2503.18346`) | LSAT | 3.273 | 32.5 | 22.47 | 20.2 | 12.3 | 0.0800 | 0.170 | 1.1005 | 3.143 |
| $\mathrm{Sm}_{0.80}\mathrm{Eu}_{0.20}$ (`2503.18346` S3) | LSAT | 3.297 | 7.8 | — | 0.0 | 7.8 | 1.2000 | 0.120 | 1.0985 | 3.143 |
| $\mathrm{Sm}_{0.78}\mathrm{Ca}_{0.02}\mathrm{Eu}_{0.20}$ (`2503.18346` S3) | LSAT | 3.287 | 28.5 | — | 17.0 | 11.5 | 0.4500 | 0.140 | 1.0993 | 3.144 |
| $\mathrm{Sm}_{0.70}\mathrm{Ca}_{0.10}\mathrm{Eu}_{0.20}$ (`2503.18346` S3) | LSAT | 3.291 | 21.1 | — | 13.0 | 8.1 | 0.2700 | 0.220 | 1.1026 | 3.135 |
| `SECS-v1` Fig. 2 (`2410.00144`) | NGO | 3.290 | 37.0 | — | 27.1 | 9.9 | 0.0500 | 0.162 | 1.1014 | 3.318 |
| `SECS-S5/OP` (`2508.16290`+`2507.18373`) | NGO | 3.270 | 39.0 | 31.70 | 30.5 | 8.5 | 0.0150 | 0.190 | 1.1014 | 3.141 |
| `SCE0.30` (`2508.14666`) | LSAT | 3.275 | 24.5 | 18.90 | 15.0 | 9.5 | 0.0250 | 0.230 | 1.1103 | 4.390 |
| `SCE0.36` (`2508.14666`) | LSAT | 3.278 | 15.0 | 11.20 | 8.0 | 7.0 | 0.1400 | 0.266 | 1.1161 | 5.047 |
| $\mathrm{Nd}_{0.70}\mathrm{Eu}_{0.30}$ (`2607.10332`) | LSAT | 3.310 | 31.3 | 28.00 | 24.2 | 7.1 | 0.2700 | 0.180 | 1.1292 | 3.392 |

Three structural and doping facts immediately emerge:
1. **Hall-doping correction & legend-swap audit:** Direct inspection of `arXiv:2503.18346` Fig. 4a (p. 20) shows red diamonds (`SSNO`, 20% Sr) crossing $R_H = 0$ at $T_{\rm cross} \approx 45\text{ K}$ and green diamonds (`SCSE0.06`, 26% nominal) crossing at $T_{\rm cross} \approx 62\text{ K}$; Figs. 4b and S9 plot those same coordinates (red at 20% with no horizontal error bar; green shifted to $\sim 24.5\%$ with an error bar) while inadvertently swapping the two legend text labels. Regardless of label order, both `SSNO` and `SCSE0.06` have $R_H > 0$ at low $T$ (**overdoped**), whereas `SCSE0.12` and `SCE0.2` remain $R_H < 0$ everywhere. The full $\mathrm{Sm}_{0.95-x}\mathrm{Ca}_{0.05}\mathrm{Eu}_x\mathrm{NiO}_2$/LSAT dome (`arXiv:2508.14666` Fig. 1) confirms that $R_H$ reverses sign only for $x > 0.24$, placing `SCE0.2` ($x=0.20, p_{\rm eff}=0.170\text{–}0.184$) directly at optimal doping.
2. **Non-monotonicity in $c$:** Within Yang et al.'s four films, `SCSE0.12` has the **smallest** $c = 3.260\text{ Å}$ (smaller than `SCE0.2`'s $3.273\text{ Å}$), yet its $T_{c,50\%} = 14.30\text{ K}$ and $T_{c,0} = 5.9\text{ K}$ ($T_M = 4.6\text{ K}$) are far below `SCE0.2` ($22.47\text{ K}$ and $20.2\text{ K}$) because its $\rho_0 = 0.335\text{ m}\Omega\cdot\text{cm}$ is $4.2\times$ higher and its transition width $\Delta T_c = 18.1\text{ K}$ is the broadest of the series.
3. **Why mixed-valent Eu + trace Ca still slashes $\sigma^2(r_A)$:** Although divalent $\mathrm{Eu}^{2+}$ ($1.250\text{ Å}$) is nearly as large as $\mathrm{Sr}^{2+}$ ($1.260\text{ Å}$), replacing 20% $\mathrm{Sr}^{2+}$ with 5% $\mathrm{Ca}^{2+}$ ($+0.041\text{ Å}$ mismatch vs. $\mathrm{Sm}^{3+}$) plus 20% mixed-valent Eu ($\approx 12\%$ $\mathrm{Eu}^{2+}$ and $8\%$ $\mathrm{Eu}^{3+}$, where $\mathrm{Eu}^{3+}$ differs from $\mathrm{Sm}^{3+}$ by only $-0.013\text{ Å}$) reduces $\sigma^2(r_A)$ by **$-40.0\%$** ($5.242 \to 3.143 \times 10^{-3}\text{ Å}^2$ at $f_{\rm Eu^{2+}}=0.60$; **$-34.5\%$** to $3.432 \times 10^{-3}\text{ Å}^2$ at XAS $f_{\rm Eu^{2+}}=0.67$). Even at strictly matched $p_{\rm eff} = 0.17$, $\sigma^2(r_A)$ falls by **$-32.0\%$** from $\mathrm{Sm}_{0.83}\mathrm{Sr}_{0.17}\mathrm{NiO}_2$ ($4.623 \times 10^{-3}\text{ Å}^2$) to `SCE0.2` ($3.143 \times 10^{-3}\text{ Å}^2$), and would drop by **$-94.9\%$** to $0.237 \times 10^{-3}\text{ Å}^2$ in Ca-only $\mathrm{Sm}_{0.83}\mathrm{Ca}_{0.17}\mathrm{NiO}_2$.

---

### 2. Superconducting Dimensionality Audit: Lawrence-Doniach vs. Finite-Thickness Confinement vs. Jaccarino-Peter Fit Bias

#### 2A. Lawrence-Doniach Parameter $r_{\rm LD}$ and Reverse Causality

In the Lawrence-Doniach (LD) model of Josephson-coupled superconducting planes separated by $c$, the dimensionless interlayer coupling parameter is

$$r_{\rm LD} = 2\left(\frac{\xi_c(0)}{c}\right)^2, \qquad \xi_c(0) = \frac{\xi_{ab}(0)}{\gamma_{\rm orb}}, \qquad H_{c2,c}^{\rm GL}(0) = \frac{\Phi_0}{2\pi \xi_{ab}(0)^2}.$$

Intrinsic layer decoupling requires $r_{\rm LD} < 1$ and produces a crossover from **3D near $T_c$** (where $\xi_c(T) = \xi_c(0)/\sqrt{1-t} \gg c$) to **2D on cooling** (where $\xi_c(T) < c/\sqrt{2}$). Every infinite-layer nickelate exhibits the **opposite** temperature direction (2D near $T_c \to$ 3D on cooling; `arXiv:2301.07606`, `arXiv:2304.14196`, `arXiv:2503.18346`). Evaluating $r_{\rm LD}$ directly from the measured $\xi_{ab}(0)$ in `arXiv:2503.18346` (with representative orbital anisotropy $\gamma_{\rm orb} = 2$, matching `SSNO`'s $\gamma(5\text{ K}) = 2.14$, and conservative $\gamma_{\rm orb} = 4$):

| Sample | $\xi_{ab}(0)$ (nm) | $H_{c2,c}^{\rm GL}(0)$ (T) | $H_P$ (T) | $\xi_c(0)_{\gamma=2}$ (nm) | $r_{\rm LD}(\gamma=2)$ | $r_{\rm LD}(\gamma=4)$ | $d/1.84$ (nm) | $\xi_c(t_{9\text{ T}})$ (nm) | $\sqrt{12}\,\xi_{ab}(0)/d$ | Reported $\beta'(9\text{ T})$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `SSNO` | 3.30 | 30.2 | 18.2 | 1.65 | **49.79** | 12.45 | 4.89 | **2.69** ($t=0.624$) | 1.270 | 0.604 |
| `SCSE0.06` | 2.80 | 42.0 | 19.1 | 1.40 | **36.08** | 9.02 | 4.89 | **6.54** ($t=0.954$) | 1.078 | 0.014 |
| `SCSE0.12` | 2.10 | 74.6 | 26.6 | 1.05 | **20.75** | 5.19 | 4.89 | 3.97 ($t=0.930$) | 0.808 | 0.624 |
| `SCE0.2` | 1.70 | 113.9 | 41.8 | 0.85 | **13.49** | 3.37 | 4.89 | FES ($t=1.032$) | 0.654 | 0.897 |

Two physical conclusions follow directly from this table:
1. **No LD layer-decoupling crossover occurs:** Even at $\gamma_{\rm orb} = 4$, $r_{\rm LD} = 3.37\text{–}12.45 \gg 1$ for all four films. Because raising $T_c$ shrinks $\xi_{ab}(0) \propto v_F/\Delta$ by nearly $2\times$ while $c$ contracts by only $1.0\%$, **$r_{\rm LD}$ decreases by $3.69\times$ from `SSNO` ($49.79$) to `SCE0.2` ($13.49$)** — moving *toward* smaller $\xi_c/c$, opposite to the claim of enhanced lattice interlayer coherence.
2. **Quantitative finite-film-thickness explanation & reverse causation:** For a homogeneous superconducting slab of thickness $d$, Saint-James–de Gennes / Tinkham theory (the same $d/1.8$ criterion used in `arXiv:2012.06560` Fig. S3) places the 2D-to-3D vortex-entry crossover at $\xi_c(t) = d / 1.84$ ($4.89\text{ nm}$ for $d = 9.0\text{ nm}$), i.e., $t_{\rm cr}^{\rm film} = 1 - [1.84\,\xi_c(0)/d]^2$. Because Yang et al. measured all four films at the **same fixed magnetic field $H_0 = 9\text{ T}$** rather than at fixed $t = T/T_{c0}$:
   - `SCSE0.06` has a much steeper $H_{c2}(T)$ slope than `SSNO`, so 9 T probes it at $t = 9.8/10.27 = 0.954 > t_{\rm cr}^{\rm film} = 0.918$, giving $\xi_c(0.954) = 6.54\text{ nm} > 4.89\text{ nm}$ (strictly inside the 2D thin-film slab regime, quantitatively explaining its sudden plunge to a pure 2D cusp $\beta' = 0.014$!).
   - `SSNO` at 9 T sits far below $T_{c0}$ at $t = 6.1/9.78 = 0.624 < t_{\rm cr}^{\rm film} = 0.886$, giving $\xi_c(0.624) = 2.69\text{ nm} < 4.89\text{ nm}$ (3D slab regime $\implies \beta' = 0.604$).
   - Likewise, the pure 2D Tinkham parallel-to-perpendicular orbital ratio $H_{c2,\parallel}^{2D}(0)/H_{c2,\perp}(0) = \sqrt{12}\,\xi_{ab}(0)/d$ drops below unity in `SCSE0.12` ($0.808$) and `SCE0.2` ($0.654$) vs. `SSNO` ($1.270$): higher $T_c$ shrinks $\xi_{ab}(0)$, automatically pushing a fixed-thickness $9\text{ nm}$ film deeper into the 3D slab regime (**reverse causation**).
   - **Direct fixed-composition thickness falsification:** For the *identical* stoichiometry $\mathrm{Sm}_{0.79}\mathrm{Eu}_{0.12}\mathrm{Ca}_{0.04}\mathrm{Sr}_{0.05}\mathrm{NiO}_2$, thinning the film six-fold from $d = 9.0\text{ nm}$ (`SCSE0.12`/LSAT, $t_{\rm cr}^{\rm film} = +0.954$, $T_{c,50\%} = 14.30\text{ K}$, $T_{c,0} = 5.9\text{ K}$) to $d = 4.5\text{ nm}$ (`SECS-S4`/NGO, $t_{\rm cr}^{\rm film} = +0.794$, $T_{c,50\%} = 22.1\text{ K}$) to $d = 1.5\text{ nm}$ (`SECS-v1`/NGO, $t_{\rm cr}^{\rm film} = -1.185 < 0$, strictly a 2D slab down to $T = 0$) *increases* $T_{c,0}$ from $5.9\text{ K}$ to $27.1\text{ K}$ ($T_{c,\rm onset} \approx 37\text{ K}$).

#### 2B. Algebraic Breakdown & $\mathrm{Eu}^{2+}$ Jaccarino-Peter Bias in Yang et al.'s Eq. (2)

Yang et al. (`arXiv:2503.18346`, Eq. 2) extract $\beta'$ from fixed-field $T_c(\theta)$ curves at $H_0 = 9\text{ T}$ using a purely orbital linear interpolation between 3D GL and 2D Tinkham:

$$T_c(\theta) = T_{c0} + \beta' (T_{c,\perp} - T_{c0})\sqrt{\cos^2\theta + \Gamma^2 \sin^2\theta} + (1 - \beta')\bigl[(T_{c,\perp} - T_{c0})|\cos\theta| + (T_{c,\parallel} - T_{c0})\sin^2\theta\bigr],$$

where $\Gamma = (T_{c,\parallel} - T_{c0})/(T_{c,\perp} - T_{c0}) \ge 0$ when both field orientations suppress $T_c$ below $T_{c0}$.

1. **Algebraic failure under field-enhanced superconductivity (FES):** In `SCE0.2`, Fig. 3g of `arXiv:2503.18346` exhibits $T_c(9\text{ T}, 90^\circ) \approx 23.2\text{ K} > T_{c0} = 22.47\text{ K}$ (FES from $\mathrm{Eu}^{2+}$ Jaccarino-Peter compensation, directly quantified as isotropic $H_J = -26.4$ to $-44.1\text{ T}$ in `arXiv:2508.14666` Extended Data Table 1 and $-43$ to $-70.7\text{ T}$ in `arXiv:2508.16290` Table 2, alongside cooperative field-induced $\mathrm{Eu}^{2+}$ magnetization $55 \pm 10\text{ kA/m}$ in PNR `10.1103/6285-5rms`). Whenever $T_{c,\parallel} > T_{c0}$ while $T_{c,\perp} < T_{c0}$, the 3D GL term $(T_{c,\perp} - T_{c0})\sqrt{\cos^2\theta + \Gamma^2\sin^2\theta}$ is **strictly non-positive** for all $\theta \in [0, \pi/2]$ and cannot produce $T_c(90^\circ) > T_{c0}$ for any $\beta' > 0$ at the true zero-field $T_{c0}$.
2. **Quantitative Fisher-WHH-JP simulation on a purely 2D orbital film:** Using the dirty-limit Fisher-WHH-JP implicit equation (`arXiv:2508.14666` Methods p. 14) with a **strictly 2D Tinkham orbital pair-breaking term** $h_{\rm orb}(H,\theta) = \frac{4}{\pi^2}\bigl[\frac{H|\cos\theta|}{H_{c2,c}^{\rm GL}} + \bigl(\frac{H\sin\theta}{H_{c2,ab}^{\rm GL}}\bigr)^2\bigr]$ ($T_{c0}=22.47\text{ K}$, $H_{c2,c}^{\rm GL}=113.9\text{ T}$, $H_{c2,ab}^{\rm GL}=250\text{ T}$, $H_0=9\text{ T}$, $h^*(0) = e^{-\gamma}/2 = 0.28073$) plus isotropic $\mathrm{Eu}^{2+}$ ($J=7/2, g_J=2$) Brillouin exchange field $H_J(H,T) = H_{J,\rm sat} B_{7/2}(g_J J \mu_B H / k_B T)$:
   - Pure 2D linear-GL control: $\beta'_{\rm fit} = 0.000$ (both fixed and floated $T_{c0}$).
   - Pure 2D WHH orbital, no magnetism: floated-$T_{c0}$ recovers $\beta' = 0.000$, while nonlinear digamma curvature alone already biases fixed-$T_{c0}$ $\beta' = 0.198$ ($\text{RMS} = 0.0015\text{ K}$).
   - Adding Pauli pair-breaking ($\alpha = 3.0, \lambda_{\rm so} = 1.5, H_J = 0$): fixed-$T_{c0}$ $\beta' = 0.318$ ($\text{RMS} = 0.0091\text{ K}$).
   - Adding isotropic $\mathrm{Eu}^{2+}$ JP exchange ($\alpha = 3.0, \lambda_{\rm so} = 1.5, H_{J,\rm sat} = -30\text{ T}$): fixed-$T_{c0}$ $\beta' = 0.338$ ($\text{RMS} = 0.0106\text{ K}$).
   - Stronger $\mathrm{Eu}^{2+}$ JP exchange ($\alpha = 3.5, \lambda_{\rm so} = 1.1, H_{J,\rm sat} = -40\text{ T}$, within the measured range of `arXiv:2508.14666` and `arXiv:2508.16290`): fixed-$T_{c0}$ $\beta' = \mathbf{0.498}$ ($\text{RMS} = 0.0201\text{ K}$) and floated-$T_{c0}$ $\beta' = \mathbf{1.000}$!
   - Independently, convolving a pure 2D Tinkham $T_c(\theta)$ curve ($T_{c0,\rm eff}=23.3\text{ K}$, $T_{c,\perp}=21.2\text{ K}$, $T_{c,\parallel}=23.2\text{ K}$) with a modest Gaussian polar angular spread $\sigma_\theta = 3^\circ, 5^\circ, 8^\circ$ (e.g., mosaic tilt or stacking-fault misalignment) inflates floated-$T_{c0}$ fitted $\beta'$ to **$0.513, 0.747, 1.000$** with $\text{RMS} \le 0.010\text{ K}$.

Hence $\beta'(9\text{ T})$ in Eu-bearing films cannot be interpreted as a clean measure of intrinsic 3D orbital interlayer coupling.

---

### 3. Quantitative Ceiling on Interlayer Phase Coherence & Calibrated Disorder Budget

#### 3A. Layered-3D-XY / BKT Upper Bound

Even if a superconductor genuinely transitioned from uncoupled 2D layers ($T_c = T_{\rm BKT}$) to an isotropic 3D superconductor, interlayer Josephson coupling can at most suppress 2D vortex-antivortex fluctuations up to the in-plane mean-field pairing scale $T_{\rm MF}$, yielding the strict bound

$$\frac{\Delta T_c^{\rm dim}}{T_{\rm BKT}} \le \frac{T_{\rm MF}}{T_{\rm BKT}} - 1.$$

Directly measured superfluid-density / BKT ratios in infinite-layer nickelates tightly constrain this ceiling:
- MBE $\mathrm{La}_{0.8}\mathrm{Sr}_{0.2}\mathrm{NiO}_2$/STO (`arXiv:2204.13264`): $T_{\rm BKT} = 17.9\text{ K}$, $T_{\rm MF} \approx 18.8\text{ K} \implies T_{\rm BKT}/T_{\rm MF} = 0.952$, capping any 2D $\to$ 3D boost at **$\le +5.0\%$**.
- $\mathrm{Nd}_{1-x}\mathrm{Sr}_x\mathrm{NiO}_2$/LSAT across the dome (`arXiv:2603.05606`): $T_{\rm BKT}/T_{\rm MF} = 0.85\text{–}0.93$, capping any 2D $\to$ 3D boost at **$\le +7.5\text{–}17.6\%$** (moreover, two-coil mutual inductance already observes 3D-limit scaling $T_c \propto \lambda_0^{-0.86}$ with effective BKT thickness $\ell \approx d$).
- Even in `SCE0.2`/LSAT itself (`arXiv:2611.40196`), strong phase fluctuations remain ($T_{\rm BKT} = 11.5\text{–}15\text{ K}$ vs. $T_{c,\rm onset} \approx 20\text{ K}$, $T_{\rm BKT}/T_{\rm MF} \approx 0.75$), contradicting the notion that `SCE0.2` achieved high $T_c$ by eliminating 2D phase fluctuations.

By contrast, `SSNO` $\to$ `SCE0.2` raises $T_{c,\rm onset}$ by **$+103.1\%$**, $T_{c,50\%}$ by **$+129.8\%$**, and the zero-temperature GL orbital field $H_{c2,c}^{\rm GL}(0)$ by **$3.77\times$** ($30.2 \to 113.9\text{ T}$). Because interlayer phase coherence cannot raise $T_{\rm MF}$ or $H_{c2,c}^{\rm GL}(0)$ and is bounded to $\le 5\text{–}18\%$ on $T_c$, it fails both qualitatively and quantitatively by roughly an order of magnitude.

#### 3B. Calibrated $d$-Wave Abrikosov-Gor'kov Disorder Budget

Electron-irradiation experiments on $\mathrm{Nd}_{0.825}\mathrm{Sr}_{0.175}\mathrm{NiO}_2$/LSAT (Ranna et al., `arXiv:2506.09543` Eq. 2) established that $d$-wave nickelates obey Abrikosov-Gor'kov pair-breaking,

$$\ln\!\left(\frac{T_{c0}}{T_c}\right) = \Psi\!\left(\frac{1}{2} + \frac{C\,\rho_0}{T_c}\right) - \Psi\!\left(\frac{1}{2}\right),$$

with experimentally extracted $C \in [3, 40]\text{ K}/(\text{m}\Omega\cdot\text{cm})$ (optical plasma-frequency benchmark $C \approx 57\text{ K}/(\text{m}\Omega\cdot\text{cm})$), and THz spectroscopy confirms clean $d$-wave pairing in `SCE0.2` (`arXiv:2512.20928`, $\Delta(0) = 2.5 \pm 0.1\text{ meV}$, $l/\xi \approx 1.5$). Anchoring to `SCE0.2` ($T_{c,50\%}=22.47\text{ K}$, $\rho_0 = 0.080\text{ m}\Omega\cdot\text{cm}$) and increasing $\rho_0$ to the values of `SSNO` ($0.310$), `SCSE0.12` ($0.335$), and Ca-free $\mathrm{Sm}_{0.8}\mathrm{Eu}_{0.2}\mathrm{NiO}_2$ ($1.20\text{ m}\Omega\cdot\text{cm}$, `arXiv:2503.18346` Fig. S3):

| $C$ [$\text{K}/(\text{m}\Omega\cdot\text{cm})$] | Clean $T_{c0}$ of `SCE0.2` (K) | Predicted $T_{c,50\%}$ at $\rho_0=0.310$ (`SSNO`) | $\Delta T_{c,50\%}$ (K) | Predicted $T_{c,50\%}$ at $\rho_0=0.335$ (`SCSE0.12`, obs. $14.30$) | Predicted $T_{c,50\%}$ at $\rho_0=1.20$ ($x_{\rm Ca}=0$, obs. $T_{c,0}=0$) |
|---:|---:|---:|---:|---:|---:|
| 3.0 | 23.66 | 18.91 | $-3.56$ | 18.51 | 0.00 |
| 10.0 | 26.52 | 8.47 | $-14.00$ | 6.30 | 0.00 |
| 15.0 | 28.62 | 0.00 | $-22.47$ | 0.00 | 0.00 |
| 40.0 | 39.68 | 0.00 | $-22.47$ | 0.00 | 0.00 |

Even at the conservative lower third of the measured pair-breaking range ($C = 3\text{–}10\text{ K}/(\text{m}\Omega\cdot\text{cm})$), residual disorder accounts for $-3.56$ to $-14.00\text{ K}$ between `SCE0.2` and `SSNO`, brackets `SCSE0.12`'s $14.30\text{ K}$ midpoint, and quantitatively explains why trace Ca ($2\text{–}5\%$) is critical: without Ca, $\rho_0$ jumps to $1.20\text{ m}\Omega\cdot\text{cm}$ (`arXiv:2503.18346` Fig. S3; `arXiv:2508.14666` Methods), crossing the AG critical resistivity $\rho_{0,c} = e^{-\gamma} T_{c0}/(4C)$ and destroying zero-resistance superconductivity.

---

### 4. Controlled Multivariable Regressions, Permutation Tests & Counterfactual Decomposition

To test whether $c$-axis spacing or superconducting dimensionality predicts $T_c$ after controlling for strain ($a$), A-site size variance ($\sigma^2(r_A)$), actual hole-doping optimality ($|p_{\rm eff} - p_{\rm opt}|$, baseline $p_{\rm opt} = 0.17$), and disorder ($\log_{10}\rho_0$), we fit OLS models and partial correlations $r(x_j, T_c \mid \mathbf{Z}_{-j})$ accompanied by 10,000-permutation Freedman-Lane residual tests (distribution-free $p_{\rm perm}$) and leave-one-out (LOO) jackknife intervals across the comparative infinite-layer nickelate dataset ($N = 23$ with strictly published $T_{c,50\%}$; $N = 27$ with $T_{c,\rm onset}$).

#### 4A. Full Comparative Dataset ($N = 23$ for $T_{c,50\%}$; $N = 27$ for $T_{c,\rm onset}$)

- **$T_{c,50\%}$ ($N = 23$, $R^2 = 0.652$, $\text{adj-}R^2 = 0.550$, $\text{LOO-}R^2 = 0.235$, $\text{RMSE} = 3.73\text{ K}$, $\text{df} = 17$):**

| Predictor | Bivariate $r$ ($p$) | OLS Coef $\pm$ SE | Partial $r$ | $t$-test $p$ | Perm-$p$ ($10^4$) | LOO Jackknife Range |
|---|---:|---:|---:|---:|---:|---:|
| $a$ (Å) | $-0.463$ ($0.0263$) | $-171.44 \pm 75.16$ | **$-0.484$** | **0.0357** | **0.0344** | $[-0.528, -0.451]$ |
| $c$ (Å) | $-0.367$ ($0.0845$) | $-8.13 \pm 28.60$ | **$-0.069$** | **0.7797** | **0.7815** | $[-0.293, +0.016]$ |
| $\sigma^2(r_A)$ ($10^{-3}\text{ Å}^2$) | $-0.097$ ($0.6609$) | $-1.35 \pm 1.22$ | $-0.260$ | 0.2817 | 0.2863 | $[-0.531, -0.100]$ |
| $|p_{\rm eff}-0.17|$ | $-0.462$ ($0.0266$) | $-94.31 \pm 39.30$ | **$-0.503$** | **0.0282** | **0.0302** | $[-0.571, -0.260]$ |
| $\log_{10}\rho_0$ | $-0.462$ ($0.0266$) | $-5.92 \pm 2.63$ | **$-0.479$** | **0.0381** | **0.0363** | $[-0.609, -0.286]$ |

- **$T_{c,\rm onset}$ ($N = 27$, $R^2 = 0.790$, $\text{adj-}R^2 = 0.740$, $\text{LOO-}R^2 = 0.610$, $\text{RMSE} = 3.79\text{ K}$, $\text{df} = 21$):**
  - $\text{partial } r(a) = -0.520$ ($p = 0.0110$, perm-$p = 0.0110$, LOO $[-0.593, -0.449]$)
  - $\text{partial } r(c) = -0.279$ ($p = 0.1970$, perm-$p = 0.1915$, LOO $[-0.395, -0.215]$) — **non-significant**
  - $\text{partial } r(\sigma^2) = -0.246$ ($p = 0.2579$, perm-$p = 0.2579$)
  - $\text{partial } r(|p_{\rm eff}-0.17|) = -0.638$ ($p = 0.0011$, perm-$p = 0.0004$)
  - $\text{partial } r(\log_{10}\rho_0) = -0.636$ ($p = 0.0011$, perm-$p = 0.0010$)

- **Robustness across all parameter perturbations ($T_{c,50\%}$, $N = 23$):** Across $f_{\rm Eu^{2+}} \in \{0.50, 0.60, 0.67, 0.75\}$, $p_{\rm opt} \in \{0.16, 0.17, 0.18\}$, alternative Chow radii (`arXiv:2301.07606`), substituting `SCE0.2`'s Fig. 2d $\rho_0 = 0.194\text{ m}\Omega\cdot\text{cm}$, or raising `SECS-S5`'s $\rho_0$ conservatively to $0.050\text{ m}\Omega\cdot\text{cm}$, **$\text{partial } r(c, T_{c,50\%})$ never approaches significance** ($r_c \in [-0.194, -0.016]$, $p \in [0.43, 0.95]$), whereas $a$ stays tightly clustered in $[-0.506, -0.428]$ and $\log_{10}\rho_0$ in $[-0.526, -0.381]$.

#### 4B. Matched-Substrate LSAT Subset ($a = 3.868\text{ Å}$ fixed)

Holding epitaxial strain strictly constant on LSAT ($N = 12$ for $T_{c,50\%}$, $R^2 = 0.644$, $\text{RMSE} = 3.40\text{ K}$; $N = 15$ for $T_{c,\rm onset}$, $R^2 = 0.658$):
- **$c$-axis spacing is completely null:** for $T_{c,50\%}$, bivariate $r(c) = +0.013$ ($p = 0.9677$) and $\text{partial } r(c \mid \sigma^2, |p-0.17|, \log_{10}\rho_0) = +0.044$ ($p = 0.9108$, perm-$p = 0.9100$); for $T_{c,\rm onset}$, bivariate $r(c) = -0.235$ ($p = 0.3988$) and partial $r(c) = -0.270$ ($p = 0.3961$, perm-$p = 0.4063$).
- **A-site ionic-radius variance $\sigma^2(r_A)$ emerges as the strongest structural correlate on LSAT:** for $T_{c,50\%}$, bivariate $r(\sigma^2) = -0.779$ ($p = 0.0028$) and partial $r(\sigma^2) = -0.608$ ($p = 0.0825$, perm-$p = 0.0944$, $\text{df}=7$, OLS slope $-4.89 \pm 2.41\text{ K}/(10^{-3}\text{ Å}^2)$). On the wider $N=15$ LSAT $T_{c,\rm onset}$ set, bivariate $r(\sigma^2) = -0.538$ ($p = 0.0387$) and $r(|p-0.17|) = -0.692$ ($p = 0.0042$).

#### 4C. Direct Superconducting-Dimensionality Regressions

Testing every directly measured dimensionality observable shows **zero statistically significant association with $T_c$**:
- **Strictly fitted low-$T$ $H_{c2}(\theta)$ $\beta_{\rm 3D}$** ($N = 4$: `SSNO` $0.366$, `NdSr/STO` $0.630$, `LaCa/STO` $0.870$, `LaSr-PLD/STO` $0.030$): $r(\beta_{\rm 3D}, T_{c,50\%}) = +0.222$ ($p = 0.7783$); $r(\beta_{\rm 3D}, T_{c,\rm onset}) = +0.041$ ($p = 0.9587$). Including MBE `LaSr/STO` at 2 K ($\beta_{\rm 3D} = 1.0$, $N=5$): $r = +0.619$ ($p = 0.2657$) and $r = +0.435$ ($p = 0.4646$).
- **Low-$T$ upper-critical-field anisotropy $\gamma = H_{c2,\parallel}/H_{c2,\perp}$** ($N = 7$): $r(\gamma, T_{c,50\%}) = +0.197$ ($p = 0.6713$); $r(\gamma, T_{c,\rm onset}) = +0.052$ ($p = 0.9112$) — note even the sign is slightly positive (opposite to "more isotropic $\implies$ higher $T_c$").
- **Combined angular 3D-fraction subsets:** Across strictly numerically fitted $\beta_{\rm 3D}/\beta'$ ($N = 7$), controlling for $(c, \sigma^2)$ gives $\text{partial } r = +0.290$ ($p = 0.6356$) for $T_{c,50\%}$ and $+0.113$ ($p = 0.8558$) for $T_{c,\rm onset}$; controlling for all four covariates gives $p = 0.4958$ and $p = 0.3505$. Including MBE `LaSr/STO` at either 2 K ($\beta_{\rm 3D}=1.0$) or 10 K ($\beta_{\rm 3D}=0.0$, $N=8$) leaves every partial correlation non-significant ($p = 0.121\text{–}0.980$).
- **Within Yang et al.'s 4 LSAT films ($N = 4$):** Bivariate $r(\beta', T_{c,50\%}) = +0.724$ ($p = 0.276$) and $r(\beta', T_{c,0}) = +0.487$ ($p = 0.513$) are already non-significant, and controlling for $\sigma^2(r_A)$ alone collapses $\text{partial } r(\beta', T_{c,50\%} \mid \sigma^2)$ to $+0.173$ ($p = 0.889$; $+0.157$ for $T_{c,0}$, $p = 0.900$).

#### 4D. Counterfactual Decomposition & Honest Identification of the Eu Residual

Evaluating $\Delta \hat{T}_{c,50\%} = \sum_j \hat{\beta}_j \Delta x_j$ from the full $N = 23$ OLS model relative to `SSNO` ($T_{c,50\%} = 9.78\text{ K}$):

| Transition | Obs. $\Delta T_{c,50\%}$ | Model $\Delta \hat{T}_{c,50\%}$ | $\Delta a$ | $\Delta c$ | $\Delta \sigma^2(r_A)$ | $\Delta |p-0.17|$ | $\Delta \log_{10}\rho_0$ | Residual |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `SSNO` $\to$ `SCE0.2` (LSAT) | $+12.69\text{ K}$ | $+9.43\text{ K}$ | $0.00$ | $+0.28$ | $+2.84$ | $+2.83$ | $+3.48$ | $+3.26\text{ K}$ |
| `SSNO` $\to$ `SECS-S5/OP` (NGO) | $+21.92\text{ K}$ | $+12.74\text{ K}$ | $+0.86$ | $+0.30$ | $+2.84$ | $+0.94$ | $+7.79$ | $+9.18\text{ K}$ |
| `SSNO` $\to$ $\mathrm{Nd}_{0.70}\mathrm{Eu}_{0.30}$ (LSAT) | $+18.22\text{ K}$ | $+4.72\text{ K}$ | $0.00$ | $-0.02$ | $+2.50$ | $+1.89$ | $+0.36$ | $+13.50\text{ K}$ |

#### 4E. Microscopic Electronic-Structure Consistency

Independent theoretical and spectroscopic results corroborate why $c$-axis spacing and 3D interlayer coupling are not the driver:
- **Flat Ni-$3d_{x^2-y^2}$ $c$-axis hopping:** Wannier projections across the rare-earth series (`arXiv:2002.12300` Table 1) show that $|t_{[0,0,1]}^{\rm Ni}|$ stays nearly constant ($43, 38, 33, 44\text{ meV}$ for La, Pr, Nd, Eu), while only the spectator $R$-$5d$ hopping $|t_{[0,0,1]}^R|$ grows sharply ($22 \to 214\text{ meV}$).
- **2D D$\Gamma$A insensitivity to $c$ vs. strong sensitivity to $a$:** In 10-band DFT+DMFT and purely 2D single-band D$\Gamma$A (`arXiv:2512.20529` Table 1), shrinking $c$ by $>5\%$ at fixed $a$ changes Ni-$3d_{x^2-y^2}$ hoppings $(t, t', t'')$ by $<0.5\%$, whereas shrinking **in-plane $a$** to $3.87\text{ Å}$ increases $|t|$ ($379 \to 393\text{ meV}$), lowers $|U/t|$ ($8.4 \to 8.1$), and already reproduces $T_c^{\rm max} \approx 40\text{ K}$ in a strictly 2D model—matching our empirical partial correlation $\text{partial } r(a, T_{c,50\%}) = -0.484$ ($p = 0.0357$) and $\text{partial } r(c) = -0.069$ ($p = 0.7797$).
- **Magnetic exchange trends:** Ni $L$-edge RIXS (`arXiv:2507.18373`) finds *smaller* paramagnon exchange $J_1 = 46.6 \pm 4.9\text{ meV}$ in 40 K OP SECS than in 14 K PSNO ($57.3 \pm 7.1\text{ meV}$), and *ab initio* calculations (`arXiv:2611.25907`) find that interlayer exchange $|J_{\rm out}|$ *decreases* from La to Eu.
- **Discriminating experimental test for the Eu residual:** Synthesizing thickness-matched ($d \ge 15\text{ nm}$ to stay in the 3D slab limit, plus $d \approx 3\text{ nm}$ matched ultra-thin controls), optimally doped ($p_{\rm eff} = 0.17$, verified by Hall/EELS) **Ca-only** $\mathrm{Sm}_{0.83}\mathrm{Ca}_{0.17}\mathrm{NiO}_2$ ($\sigma^2 = 0.237 \times 10^{-3}\text{ Å}^2$, zero $\mathrm{Eu}^{2+}$ magnetism) vs. **Sr-only** $\mathrm{Sm}_{0.83}\mathrm{Sr}_{0.17}\mathrm{NiO}_2$ ($\sigma^2 = 4.623 \times 10^{-3}\text{ Å}^2$) vs. `SCE0.2` on LSAT, and measuring $H_{c2}(\theta)$ at matched reduced temperatures $t = T/T_{c0}$ (not fixed $H_0$), cleanly separates $\sigma^2(r_A)$ from any Eu-specific electronic or topotactic-defect contribution.

---

## Verification

All calculations, dataset ordering invariants ($T_{c,0} \le T_{c,50\%} \le T_{c,\rm onset}$ and $\sum_i x_i = 1$ on every row), mixed-valent Shannon variance calculations, Lawrence-Doniach $r_{\rm LD}$ and thin-film crossover $t_{\rm cr}^{\rm film}$ evaluations, Fisher-WHH-Jaccarino-Peter and angular-spread simulations of Yang et al.'s Eq. (2), BKT/layered-XY bounds, Ranna et al. Abrikosov-Gor'kov disorder budgets, OLS regressions, partial correlations, 10,000-permutation Freedman-Lane tests, LOO jackknife intervals, sensitivity sweeps, and counterfactual decompositions are reproduced by [`verify.py`](file:///workspace/submission/PC-003563/verify.py).

- **Environment:** Python 3 standard library + `numpy` + `scipy` only; zero network calls.
- **Command run:** `python3 -W error /workspace/submission/PC-003563/verify.py`
- **Outcome:** Exit code `0`, zero warnings, all assertions passed in **< 1 s** (0.34 s compute time), matching every numerical value reported in this document.

---

## Sources

Every source cited in this analysis was directly downloaded and read:

1. S. L. E. Chow, Z. Luo & A. Ariando, *Bulk superconductivity near 40 K in hole-doped $\mathrm{SmNiO}_2$ at ambient pressure*, preprint `arXiv:2410.00144` (<https://arxiv.org/abs/2410.00144>); published in *Nature* **642**, 58–63 (2025), DOI: `10.1038/s41586-025-08893-4`.
2. M. Yang et al., *Enhanced Superconductivity and Mixed-dimensional Behaviour in Infinite-layer Samarium Nickelate Thin Films*, `arXiv:2503.18346` (<https://arxiv.org/abs/2503.18346>); published in *Nat. Commun.* **17**, 2761 (2026), DOI: `10.1038/s41467-026-69650-3`.
3. M. Wang, K. Jiang, T. Ying, T. Wu, J. Cheng, J. Hu & X. Chen, *Recent progress in nickelate superconductors*, *Natl. Sci. Rev.* **nwaf373** (2025), `arXiv:2509.08386` (<https://arxiv.org/abs/2509.08386>).
4. M. Yang, J. Tang, X. Wu et al., *Field re-entrant superconductivity in Eu-doped infinite-layer nickelates*, `arXiv:2508.14666` (<https://arxiv.org/abs/2508.14666>); *Nature* **653**, 1052 (2026).
5. K. Rubi, K. Y. Yip, E. Krenkel, ..., S. L. E. Chow, ..., A. Ariando & N. Harrison, *High-field-stabilized reentrant superconductivity in infinite-layer nickelate thin films*, `arXiv:2508.16290` (<https://arxiv.org/abs/2508.16290>); *Nat. Commun.* **17**, 9267 (2026).
6. Y. Yan, Y. Chan, X. Hong, S. L. E. Chow, ..., A. Ariando & J. Wang, *Persistent paramagnons in high-temperature infinite-layer nickelate superconductors*, `arXiv:2507.18373` (<https://arxiv.org/abs/2507.18373>); *Nat. Commun.* **17**, 6645 (2026).
7. A. J. Grutter, N. Fitriyah, B. B. Maranville, ..., A. Ariando, *Net magnetization and inhomogeneous magnetic order in the high-$T_c$ nickelate superconductor $\mathrm{Sm}_{1-x-y}\mathrm{Eu}_x\mathrm{Ca}_y\mathrm{NiO}_2$*, *Phys. Rev. B* **114**, 194505 (2026), DOI: `10.1103/6285-5rms`.
8. V. Christiansson & K. Held, *Substrate and cation engineering for optimizing superconductivity in infinite-layer nickelates*, `arXiv:2512.20529` (<https://arxiv.org/abs/2512.20529>).
9. H. Huang, Z. Fu, X. Wu, D. Li, L. Qiao & M. Yang, *Evidence for Clean $d$-Wave Superconductivity in Samarium Nickelates*, `arXiv:2512.20928` (<https://arxiv.org/abs/2512.20928>); *Phys. Rev. Lett.* (2026), DOI: `10.1103/fz8w-w61f`.
10. T. C. Wang, S. P. Harvey, ..., H. Y. Hwang, *Evolution of the Superfluid Density in Infinite-Layer Nickelates*, `arXiv:2603.05606` (<https://arxiv.org/abs/2603.05606>); *Phys. Rev. Lett.* (2026), DOI: `10.1103/25gn-bfgw`.
11. P. Yang, J. Zhao, Z. Fu, ..., J. Cheng, *Superconducting dome and field-enhanced superconductivity of PLD synthesized $\mathrm{Nd}_{1-x}\mathrm{Eu}_x\mathrm{NiO}_2$ thin films*, `arXiv:2607.10332` (<https://arxiv.org/abs/2607.10332>).
12. K. Murugesan, Q. Deng & M.-B. Lepetit, *Ab initio* in-plane and out-of-plane exchange interactions in infinite-layer nickelates $R\mathrm{NiO}_2$ ($R = \mathrm{La}$–$\mathrm{Lu}$), `arXiv:2611.25907` (<https://arxiv.org/abs/2611.25907>).
13. W. Xu, Z. Fu, ..., Y. Zhang & L. Qiao, *Decoupled symmetries of phase coherence and pairing in Eu-doped infinite-layer nickelates*, `arXiv:2611.40196` (<https://arxiv.org/abs/2611.40196>).
14. L. Varbaro et al., *Paramagnetically driven superconducting re-entrance in Eu-doped infinite layer nickelates*, `arXiv:2601.19473` (<https://arxiv.org/abs/2601.19473>).
15. G. Ranna, R. Grasset, ..., H. Y. Hwang, A. P. Mackenzie & B. H. Goodge, *Disorder-induced suppression of superconductivity in infinite-layer nickelates*, *Phys. Rev. Lett.* **135**, 126501 (2025), `arXiv:2506.09543` (<https://arxiv.org/abs/2506.09543>).
16. Y. Lee, X. Wei, ..., H. Y. Hwang, *Millimeter-scale freestanding superconducting infinite-layer nickelate membranes*, *Nat. Synth.* (2025), DOI: `10.1038/s44160-024-00714-2`, `arXiv:2402.05104` (<https://arxiv.org/abs/2402.05104>).
17. S. L. E. Chow, K. Rubi, ..., A. Ariando, *Dimensionality control and rotational symmetry breaking superconductivity in square-planar layered nickelates*, `arXiv:2301.07606` (<https://arxiv.org/abs/2301.07606>).
18. W. Wei, W. Sun, ..., Y. Nie & Z. Shi, *Large upper critical fields and dimensionality crossover of superconductivity in the infinite-layer nickelate $\mathrm{La}_{0.8}\mathrm{Sr}_{0.2}\mathrm{NiO}_2$*, *Phys. Rev. B* **107**, L220503 (2023), `arXiv:2304.14196` (<https://arxiv.org/abs/2304.14196>).
19. W. Sun, Y. Li, ..., Y. Nie, *Evidence for Anisotropic Superconductivity Beyond Pauli Limit in Infinite-Layer Lanthanum Nickelates*, *Adv. Mater.* **35**, 2303400 (2023), `arXiv:2204.13264` (<https://arxiv.org/abs/2204.13264>).
20. B. Y. Wang, T. C. Wang, ..., H. Y. Hwang, *Effects of rare-earth magnetism on the superconducting upper critical field in infinite-layer nickelates*, *Sci. Adv.* **9**, eadf6655 (2023), `arXiv:2205.15355` (<https://arxiv.org/abs/2205.15355>).
21. K. Lee, B. Y. Wang, ..., H. Y. Hwang, *Linear-in-temperature resistivity for optimally superconducting $(\mathrm{Nd,Sr})\mathrm{NiO}_2$*, *Nature* **619**, 288–292 (2023), `arXiv:2203.02580` (<https://arxiv.org/abs/2203.02580>).
22. S. L. E. Chow, K. Y. Yip, ..., A. Ariando, *Pauli-limit violation in lanthanide infinite-layer nickelate superconductors*, `arXiv:2204.12606` (<https://arxiv.org/abs/2204.12606>).
23. N. N. Wang, M. W. Yang, ..., J.-G. Cheng, *Pressure-induced monotonic enhancement of $T_c$ to over 30 K in superconducting $\mathrm{Pr}_{0.82}\mathrm{Sr}_{0.18}\mathrm{NiO}_2$ thin films*, *Nat. Commun.* **13**, 4367 (2022), `arXiv:2109.12811` (<https://arxiv.org/abs/2109.12811>).
24. S. Zeng, C. Li, L. E. Chow, ..., A. Ariando, *Superconductivity in infinite-layer nickelate $\mathrm{La}_{1-x}\mathrm{Ca}_x\mathrm{NiO}_2$ thin films*, *Sci. Adv.* **8**, eabl9927 (2022), `arXiv:2105.13492` (<https://arxiv.org/abs/2105.13492>).
25. M. Osada, B. Y. Wang, ..., H. Y. Hwang, *Nickelate Superconductivity without Rare-Earth Magnetism: $(\mathrm{La,Sr})\mathrm{NiO}_2$*, *Adv. Mater.* **33**, 2104083 (2021), `arXiv:2105.13494` (<https://arxiv.org/abs/2105.13494>).
26. B. Y. Wang, D. Li, ..., H. Y. Hwang, *Isotropic Pauli-Limited Superconductivity in the Infinite-Layer Nickelate $\mathrm{Nd}_{0.775}\mathrm{Sr}_{0.225}\mathrm{NiO}_2$*, *Nat. Phys.* **17**, 473–477 (2021), `arXiv:2012.06560` (<https://arxiv.org/abs/2012.06560>).
27. M. Osada et al., *A Superconducting Praseodymium Nickelate with Infinite Layer Structure*, *Nano Lett.* **20**, 5735–5740 (2020), `arXiv:2006.13369` (<https://arxiv.org/abs/2006.13369>).
28. E. Been, W.-S. Lee, H. Y. Hwang, ..., T. P. Devereaux, *Electronic Structure Trends Across the Rare-Earth Series in Superconducting Infinite-Layer Nickelates*, *Phys. Rev. X* **11**, 011050 (2021), `arXiv:2002.12300` (<https://arxiv.org/abs/2002.12300>).
29. D. Li, B. Y. Wang, K. Lee, ..., H. Y. Hwang, *Superconducting Dome in $\mathrm{Nd}_{1-x}\mathrm{Sr}_x\mathrm{NiO}_2$ Infinite Layer Films*, *Phys. Rev. Lett.* **125**, 027001 (2020), `arXiv:2003.08506` (<https://arxiv.org/abs/2003.08506>).
30. S. Zeng et al., *Phase Diagram and Superconducting Dome of Infinite-Layer $\mathrm{Nd}_{1-x}\mathrm{Sr}_x\mathrm{NiO}_2$ Thin Films*, *Phys. Rev. Lett.* **125**, 147003 (2020), `arXiv:2004.11281` (<https://arxiv.org/abs/2004.11281>).

---

## Comparison with known results

- **Prior Physics Commons GitHub submissions:** **0** prior submissions exist for `[PC-3563]` / `PC-003563` (the sole numeric match `#3571` on GitHub is an unrelated review referencing issue `#3563` for problem PC-90382).
- **Vs. Chow, Luo & Ariando (`arXiv:2410.00144` / *Nature* 2025) and Wang et al. (`arXiv:2509.08386`, Sec. II(b)):** Both highlighted the simultaneous appearance of near-40 K superconductivity, record-small $c$-axis spacing ($3.26\text{–}3.29\text{ Å}$), and ultra-low $\rho_0 \sim 0.01\text{ m}\Omega\cdot\text{cm}$, leaving their causal separation unresolved. Our controlled partial-correlation analysis ($N=23\text{–}27$) decouples $c$ from $a$, $\rho_0$, $\sigma^2(r_A)$, and $p_{\rm eff}$, demonstrating that $c$ has no statistically significant independent effect ($\text{partial } r = -0.069, p = 0.78$) whereas NGO in-plane strain ($a = 3.863\text{ Å}$), ultra-low $\rho_0$, reduced mixed-valent $\sigma^2(r_A)$, and optimal $p_{\rm eff}$ account for $+12.74\text{ K}$ of the $+21.92\text{ K}$ midpoint jump over LSAT `SSNO`. Moreover, `2410.00144`'s own ultra-thin $d \approx 1.5\text{ nm}$ film ($t_{\rm cr}^{\rm film} = -1.185$) directly refutes any requirement for 3D thickness or interlayer coherence.
- **Vs. Yang et al. (`arXiv:2503.18346` / *Nat. Commun.* 2026):** Yang et al. attributed the enhancement from `SSNO` to `SCE0.2` in part to a $c$-axis-driven crossover toward 3D superconductivity inferred from $\beta'(9\text{ T}) = 0.604 \to 0.014 \to 0.624 \to 0.897$. We show four new results beyond `2503.18346`: (1) correcting the Fig. 4b/S9 vs. Fig. 4a legend swap and harmonizing $p_{\rm eff}$, $\rho_0$, and mixed-valent $\sigma^2(r_A)$ accounts for $+9.43\text{ K}$ (74.3%) of the $+12.69\text{ K}$ midpoint jump; (2) computing $r_{\rm LD}$ proves all four films are already 3D in the Lawrence-Doniach sense and $r_{\rm LD}$ drops $3.69\times$ from `SSNO` to `SCE0.2`; (3) Saint-James–de Gennes slab theory quantitatively explains `SCSE0.06`'s $\beta'=0.014$ anomaly via its 9 T reduced temperature ($t=0.954$, $\xi_c = 6.54 > d/1.84 = 4.89\text{ nm}$); and (4) combining Yang et al.'s own 2026 Jaccarino-Peter exchange fields (`arXiv:2508.14666`) with Eq. (2) demonstrates that isotropic $\mathrm{Eu}^{2+}$ magnetism and FES invalidate $\beta'(9\text{ T})$ as a pure orbital dimensionality measure, inflating a strictly 2D film to $\beta' = 0.34\text{–}1.00$.
- **Vs. comparative 2023–2026 experimental & theoretical literature:** Our quantitative synthesis unifies previously separate results—Chow et al.'s low-$T$ $\beta_{\rm 3D}$ (`arXiv:2301.07606`), Lee et al.'s freestanding membrane release (`arXiv:2402.05104`), Ranna et al.'s calibrated AG disorder curve (`arXiv:2506.09543`), Wang et al.'s BKT superfluid-density bounds (`arXiv:2603.05606`), Christiansson & Held's 2D D$\Gamma$A $(a,c)$ sensitivity (`arXiv:2512.20529`), and Yang & Cheng's matched-$c$ PLD $\mathrm{Nd}_{0.70}\mathrm{Eu}_{0.30}\mathrm{NiO}_2$ (`arXiv:2607.10332`)—into one reproducible falsification of the dimensionality hypothesis while isolating the remaining $+9.2\text{–}13.5\text{ K}$ Eu-specific residual as a sharp target for future single-dopant $\mathrm{Sm}_{0.83}\mathrm{Ca}_{0.17}\mathrm{NiO}_2$ vs. $\mathrm{Sm}_{0.83}\mathrm{Sr}_{0.17}\mathrm{NiO}_2$ experiments.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-063 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
