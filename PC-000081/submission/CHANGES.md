# PC-000081 Revision 1 — Summary of Changes (GitHub Issue #11481)

This document lists each reviewer request on GitHub issue #11481 and records the exact mathematical, numerical, and textual revisions implemented across `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1: Correct Linear Net-Flux MRI Quenching vs Resistive Slowing at $T_c \le 3000\text{ K}$ and Dead-Midplane Claims

**Reviewer point:** The previous submission stated that net-flux vertical MRI ($\Lambda_O < 1$) is quenched for $T_c \le 3000\text{ K}$ at $r \le 10^{10}\text{ cm}$ and drew blanket dead-midplane conclusions relying on it, contradicting its own `verify.py` output showing positive growth at $3000\text{ K}$ ($s/\Omega = +0.245$ at $r = 10^{10}\text{ cm}$ and $+0.0415$ at $r = 3\times 10^9\text{ cm}$).

### What Changed
- **Withdrew the false $\Lambda_O < 1$ quenching claim** and any blanket midplane dead-zone claim relying on it across `## Result`, `## Which open part`, `## Derivation` (§2), `## Verification`, and `## Comparison with known results`.
- **Derived the exact pure-Ohmic linear stability boundary** by intersecting Wardle & Salmeron's (2012) marginal stability wavenumber $K_{\rm crit}^2 = 3\Lambda_O^2/(1+\Lambda_O^2)$ with the finite-thickness vertical cutoff $K_{\min} = (k_{z,\min} H)\sqrt{2/\beta_0}$ (Jin 1996; Scepi et al. 2018b §4.1 Eq. 36):
  $$\Lambda_{O,\rm crit}(\beta_0) = \left[\frac{3\beta_0}{2(k_{z,\min} H)^2} - 1\right]^{-1/2}, \qquad R_{m,\rm crit}(\beta_0) = \frac{\beta_0}{2}\Lambda_{O,\rm crit}(\beta_0).$$
  At $\beta_0 = 10^4$, linear suppression occurs only at $\Lambda_O \le 0.02566$ ($R_m \le 128.30$) for $k_z H \ge \pi$ and $\Lambda_O \le 0.05137$ ($R_m \le 256.85$) for $k_z H \ge 2\pi$—well below $\Lambda_O = 1$.
- **Distinguished three physical midplane regimes** (consistent with Scepi et al. 2018b §4.1, Fig. 6):
  1. Active ($\Lambda_O \ge 1$);
  2. **Linearly growing but resistively slowed** ($\Lambda_{O,\rm crit} < \Lambda_O < 1$, where $s/\Omega > 0$ yet $R_m < R_{m,\rm cooling} \sim 6\times 10^3\text{--}1.8\times 10^4$ places the midplane in Scepi et al.'s thermally decaying regime);
  3. **Linearly quenched / dead midplane** ($\Lambda_O \le \Lambda_{O,\rm crit}$, $s/\Omega \le 0$).
- **Computed exact linear quenching temperatures $T_{\rm quench}(r, \beta_0)$** across $r \in [1.38\times 10^9, 3\times 10^{10}]\text{ cm}$ and $\beta_0 \in \{10^3, 10^4, 10^5\}$ for pure Ohmic, aligned Hall $H(+)$, anti-aligned Hall $H(-)$, and $k_z H \ge 2\pi$, and added explicit assertions in `verify.py` confirming positive growth at $T_c = 3000\text{ K}$ ($r = 3\times 10^9$ and $10^{10}\text{ cm}$).
- **Audited all four benchmark DNe at inner ($2 R_{\rm WD}$) vs mid-disk ($0.3 R_{\rm out}$) radii** at $\beta_0 = 10^4$, proving that inner $2 R_{\rm WD}$ midplanes are linearly dead in all four systems and WZ Sge ($T_c = 2000\text{ K}$) is linearly dead everywhere (including the $r = 5\times 10^9\text{ cm}, B_z = 28\text{ G}$ wind-base test point: $s_{\rm mid}/\Omega = -0.0009$), whereas $0.3 R_{\rm out}$ mid-disks of SS Cyg ($2800\text{ K}$) and U Gem ($2800\text{ K}$) are linearly growing (resistively slowed), and VW Hyi ($2600\text{ K}$) is marginal. Framed the layered X-ray MRI upper bound strictly for linearly dead (or post-cooling dead) midplanes.

### Before vs After Numbers (Part 2, SS Cyg Midplane at $\beta_0 = 10^4$, $k_z H \ge \pi$)
| Quantity | Previous Submission | Revised Submission |
| :--- | :--- | :--- |
| Statement for $T_c \le 3000\text{ K}$, $r \le 10^{10}\text{ cm}$ | "net-flux vertical MRI ($\Lambda_O < 1$) is quenched" | **Corrected:** $\Lambda_O < 1$ slows rather than suppresses vertical MRI; linear quenching requires $\Lambda_O \le \Lambda_{O,\rm crit} = 0.02566$ ($k_z H \ge \pi$) or $0.05137$ ($k_z H \ge 2\pi$). |
| SS Cyg $r = 3\times 10^9\text{ cm}$, $T_c = 3000\text{ K}$ | $s/\Omega = +0.0415$ (uniterated $\mu_{\rm gas}$; text contradicted code) | $\Lambda_O = 5.29\times 10^{-2}$, $R_m = 265$, $s/\Omega = +0.0395$ ($H(+): +0.0456$, $H(-): +0.0333$) — **SLOWED (growing)** |
| SS Cyg $r = 10^{10}\text{ cm}$, $T_c = 3000\text{ K}$ | $s/\Omega = +0.2450$ (uniterated $\mu_{\rm gas}$; text contradicted code) | $\Lambda_O = 0.383$, $R_m = 1.91\times 10^3$, $s/\Omega = +0.2427$ ($H(+): +0.2479$, $H(-): +0.2376$) — **SLOWED (growing)** |
| Exact $T_{\rm quench}$ at $\beta_0 = 10^4$ ($k_z H \ge \pi$ / $2\pi$) | Not computed | $2 R_{\rm WD}$: $3197 / 3477\text{ K}$; $3\times 10^9$: $2784 / 2990\text{ K}$; $10^{10}$: $2311 / 2463\text{ K}$; $3\times 10^{10}$: $1985 / 2094\text{ K}$ |
| Benchmark $0.3 R_{\rm out}$ midplanes ($\beta_0 = 10^4$) | Implicitly treated as dead | SS Cyg ($2800\text{ K}$): $+0.1945$ (growing, $R_m < R_{m,\rm cool}$); U Gem ($2800\text{ K}$): $+0.1272$ (growing); VW Hyi ($2600\text{ K}$): marginal ($+0.0078 / -0.0072$); WZ Sge ($2000\text{ K}$): $-0.0010$ (DEAD) |
| Benchmark $2 R_{\rm WD}$ midplanes ($\beta_0 = 10^4$) | Not explicitly evaluated | All 4 systems **DEAD** ($s(\pi) = -0.0022, -0.0013, -0.0027, -0.0001$) |

---

## Reviewer Request 2: Cite and Directly Compare with Hennebelle, Lesur & Fromang (2016, `arXiv:1602.01721`)

**Reviewer point:** Cite and compare with Hennebelle, Lesur & Fromang (2016, `arXiv:1602.01721`), which solves the same locally isothermal $n = 1/2$ self-similar spiral-shock problem and reports $\alpha \propto T^{3/2} = \mathcal{M}^{-3}$ (Sect. 3.3.2 & Conclusions); state what is new relative to it; note that their $\alpha$ is defined from Reynolds stress ($\approx 1.5\times$ ours); and explain that their scaling applies to thick discs ($\mathcal{M} \approx 2.4\text{--}9$, where our equations also give a steep slope) while $\mathcal{M}^{-1}$ is approached only at much higher $\mathcal{M}$.

### What Changed
- **Downloaded and analyzed Hennebelle, Lesur & Fromang (2016, A&A 590, A22, `arXiv:1602.01721`)** (LaTeX source and Figs. 1–4) and cited it prominently in `## Result`, `## Which open part`, `## Derivation` (§1), `## Verification`, `## Sources`, and `## Comparison with known results`.
- **Derived the exact conversion between $\alpha_{\rm HLF}$ and $\alpha_{\rm eff}$** from HLF16 Eqs. 20 & 23:
  $$\alpha_{\rm HLF} \equiv \frac{\langle \Sigma u_r(u_\phi - \langle u_\phi\rangle_\Sigma)\rangle}{\langle\Sigma c_s^2\rangle} = \frac{3}{2}\langle v\rangle_\Sigma\,\alpha_{\rm eff},$$
  showing $\alpha_{\rm HLF}/\alpha_{\rm eff} = 1.2374$ ($T_0 = 0.18$) $\to 1.4863$ ($T_0 = 0.012$) $\to 1.5000$ ($\mathcal{M}\to\infty$), verified to $<10^{-6}$ in `verify.py`.
- **Extended the BVP sweep down into HLF16's thick-disc regime** $T_0 \in [0.012, 0.18]$ ($\mathcal{M} \in [2.36, 9.13]$) up to $\mathcal{M} = 10^6$, reproducing HLF16 Fig. 4 ($T_0 = 0.17 \Rightarrow B = 0.99958, \theta = 44.99^\circ$, vs HLF16's $B = 1.0, \theta \approx 45^\circ$), HLF16 Fig. 3 ($\log_{10}(1.5\alpha_{\rm eff}) = -0.880$ at $T_0 = 0.18$), and their steep thick-disc slope ($\alpha_{\rm HLF} \propto T_0^{1.29\text{--}1.33} = \mathcal{M}^{-2.58\text{ to }-2.66}$ over $T_0 \in [0.012, 0.15]$ for $m = 2, 3, 4$, with local peak slope $T_0^{1.456} = \mathcal{M}^{-2.913} \approx T_0^{3/2} = \mathcal{M}^{-3}$ at $T_0 = 0.10, \mathcal{M} = 3.16$).
- **Mapped the continuous transition** of $-d\ln\alpha_{\rm HLF}/d\ln\mathcal{M}$ from $2.913$ ($\mathcal{M} = 3.16$) through $1.881$ ($\mathcal{M}=10$), $1.445$ ($\mathcal{M}=50$), $1.235$ ($\mathcal{M}=100$), $1.049$ ($\mathcal{M}=10^3$), to $1.001$ ($\mathcal{M}=10^6$), showing that $\mathcal{M}^{-1}$ is approached only at much higher $\mathcal{M}$.
- **Explicitly stated what is new relative to HLF16:** (1) exact high-$\mathcal{M}$ Homoclinic–Melnikov asymptotics ($B/\mathcal{M} \to b_\infty(m) < 1$ refining HLF16's $B \simeq T_0^{-1/2}$, $M_1 - 1 \sim C_1\mathcal{M}^{-1/3}$, $f_{\rm sub} \sim C_f\mathcal{M}^{-1/3}$, $\alpha_{\rm HLF} \sim \frac{3}{2} C_\alpha\mathcal{M}^{-1}$); (2) exact shock free-energy dissipation identity bypassing the low-$T_0$ mass-flux cancellation noted in HLF16 Sect. 3.3.2; (3) Adiabatic Constant-$\dot{M}$ No-Go Lemma; (4) thin-disc DN evaluation showing HLF16's $\mathcal{M}^{-3}$ law underestimates quiescent $\alpha_{\rm HLF}$ by $198\text{--}695\times$, yet exact $\alpha_{\rm HLF}$ still falls $200\text{--}4000\times$ below observational requirements.

### Before vs After Numbers (Part 1, Spiral Shocks)
| Quantity | Previous Submission | Revised Submission |
| :--- | :--- | :--- |
| Citation & comparison with HLF16 (`1602.01721`) | Absent | Full quantitative comparison over $T_0 \in [0.012, 0.18]$ ($\mathcal{M} = 2.36\text{--}9.13$) to $\mathcal{M} = 10^6$ |
| Stress-based $\alpha_{\rm HLF}$ vs $\alpha_{\rm eff}$ | Only $\alpha_{\rm eff}$ reported | Both $\alpha_{\rm eff}$ and $\alpha_{\rm HLF} = \frac{3}{2}\langle v\rangle_\Sigma \alpha_{\rm eff}$ reported ($C_\alpha(\mathrm{HLF}, m=2) = 5.83881\times 10^{-3}$) |
| HLF16 Fig. 4 benchmark ($T_0 = 0.17$) | Not computed | $B = 0.99958$ ($\theta = 44.99^\circ$), matching HLF16's $B = 1.0, \theta \approx 45^\circ$ |
| Thick-disc slope ($T_0 \in [0.012, 0.15]$) | Only $\mathcal{M} \ge 5$ tested | $T_0^{1.29} = \mathcal{M}^{-2.58}$ ($m=2$), peak local slope $T_0^{1.456} = \mathcal{M}^{-2.913}$ at $T_0 = 0.10$ |
| Quiescent DN $\alpha_{\rm HLF}$ ($m = 2$, $r_{\rm mid}\text{--}R_{\rm out}$) | $\alpha_{\rm eff} = 7.99\times 10^{-6}\text{--}3.31\times 10^{-5}$ | $\alpha_{\rm eff} = 7.99\times 10^{-6}\text{--}3.31\times 10^{-5}$; $\alpha_{\rm HLF} = 1.20\times 10^{-5}\text{--}4.96\times 10^{-5}$ ($198\text{--}695\times$ above $\mathcal{M}^{-3}$ extrap) |
| Outburst DN $\alpha_{\rm HLF}$ ($m = 2$, $r_{\rm mid}\text{--}R_{\rm out}$) | $\alpha_{\rm eff} = 7.57\times 10^{-5}\text{--}2.24\times 10^{-4}$ | $\alpha_{\rm eff} = 7.57\times 10^{-5}\text{--}2.24\times 10^{-4}$; $\alpha_{\rm HLF} = 1.13\times 10^{-4}\text{--}3.36\times 10^{-4}$ |

---

## Reviewer Request 3(a): Photoionization & C IV Resonance-Line Opacity Calculation for the Quiescent Wind

**Reviewer point:** The previous submission called the quiescent wind optically thin and invisible from $N_H = 3.7\times 10^{19}\text{ cm}^{-2}$ alone, whereas resonance lines such as C IV can have $\tau \sim O(1)$ at that column unless the ion fraction is small; an explicit ionization and line-opacity estimate is needed.

### What Changed
- **Withdrew the claim that $N_H$ alone implies UV line invisibility.** Explicitly verified the reviewer's point in `verify.py` and `SOLUTION.md`: at $\lambda = 5$ ($N_H = 3.68\times 10^{19}\text{ cm}^{-2}$ in quiescent SS Cyg), if $f_{\rm C\,IV} = 1$ then C IV $\lambda 1548.204\text{ \AA}$ ($f = 0.190$, NIST ASD v5.12 Grade A) already has $\tau_{\rm col}(1548) = 0.794$ and $\tau_{\rm Sob,\max}(1548) = 0.630$ ($1.89$ for the doublet with $|dv_w/dr| = \frac{1}{2}v_w/r$)—order unity!
- **Implemented a 7-stage Carbon photoionization equilibrium solver (C I–C VII) + C IV $\lambda\lambda 1548, 1551\text{ \AA}$ Sobolev optical depth calculator** in `verify.py` using published atomic data tables opened directly: Verner et al. (1996, `astro-ph/9601009`) outer-shell + 1s K-shell photoionization cross sections, Badnell (2006, `astro-ph/0604144`) radiative recombination (cross-checked against Verner & Ferland 1996, `astro-ph/9509083`, within $0\text{--}6.1\%$), and Mazzotta et al. (1998, `astro-ph/9806391`) dielectronic recombination, plus a self-consistent H I / He II continuum opacity verification ($\tau(13.6\text{ eV}) = 4.64\times 10^{-3}$, $\tau(64.5\text{ eV}) = 1.41\times 10^{-3}$, $\tau_T = 2.86\times 10^{-5} \ll 1$).
- **Qualified quiescent wind UV invisibility as conditional** on smoothness ($f_{\rm cl} \sim 1$), fast lever arm ($\lambda \ge 5$), and X-ray irradiation, while quantifying the exact boundaries where C IV becomes detectable (strong clumping $f_{\rm cl} = 0.01$ or $100\times$ X-ray shielding, slow launching base $v_w = 0.2 v_K$, or low lever arm $\lambda = 2$) and demonstrating the outburst clumping/low-$\lambda$ transition.

### Before vs After Numbers (Part 4, SS Cyg & All Benchmarks at $\lambda = 5$)
| Quantity | Previous Submission | Revised Submission |
| :--- | :--- | :--- |
| Basis for UV invisibility | Raw $N_H = 3.68\times 10^{19}\text{ cm}^{-2}$ only | Full 7-stage Carbon photoionization + C IV Sobolev opacity + continuum check |
| If $f_{\rm C\,IV} = 1$ at $N_H = 3.68\times 10^{19}\text{ cm}^{-2}$ | Not computed | $\tau_{\rm col}(1548) = 0.794$, $\tau_{\rm Sob,\max}(1548) = 0.630$ ($1.89$ doublet w/ $2r/v_w$) — **$O(1)$** |
| Smooth quiescent SS Cyg ($L_X = 3\times 10^{31}$, $T_e = 3\times 10^4\text{ K}$, $f_{\rm cl}=1$) | Not computed | $\xi_{\rm ion} = 1.9\times 10^3\text{--}1.8\times 10^2$, $\langle f_{\rm C\,IV}\rangle = 3.51\times 10^{-6}$, $\tau_{\rm Sob,\max}(1548) = 2.62\times 10^{-5}$ ($7.87\times 10^{-5}$ doublet) |
| Sensitivity: $T_e = 10^4\text{--}10^5\text{ K}$ / no K-shell / $L_{\rm BL} = 1.7\times 10^{32}$ | Not computed | $\tau_{\rm Sob,\max}(1548) = 2.05\times 10^{-4}\text{--}2.28\times 10^{-6}$ / $3.90\times 10^{-5}$ / $1.67\times 10^{-7}$ |
| Caveat regimes: $f_{\rm cl} = 0.01$ or $100\times$ shielded / $v_w = 0.2 v_K$ / $\lambda = 2$ | Not computed | $\tau_{\rm Sob,\max}(1548) = 0.077\text{--}0.116$ ($0.23\text{--}0.35$ dbl) / $2.49$ ($7.47$ dbl) / $8.03$ |
| Outburst SS Cyg ($\lambda = 5$, $f_{\rm cl} = 0.01$ vs $\lambda = 2, f_{\rm cl} = 1$) | Only $N_H$ reported | $\tau_{\rm Sob,\max}(1548) = 0.748$ ($2.25$ dbl) at $\lambda=5, f_{\rm cl}=0.01$; $37.5$ at $\lambda=2, f_{\rm cl}=1$ |
| All 4 benchmarks in quiescence ($\lambda = 5, f_{\rm cl}=1$) | Only SS Cyg evaluated | $\tau_{\rm Sob,\max}(1548) = 2.58\times 10^{-5}$ (SS Cyg), $1.13\times 10^{-6}$ (U Gem), $1.83\times 10^{-5}$ (VW Hyi), $6.35\times 10^{-10}$ (WZ Sge) |

---

## Reviewer Request 3(b): State $|B_{\phi,s}/B_z| = 1$ as a Model Assumption and Uniform-$B_z$ Exclusion as Model-Dependent (Especially for VW Hyi)

**Reviewer point:** $|B_{\phi,s}/B_z| = 1$ is an assumption rather than a model-independent lower limit, so the uniform-$B_z$ exclusion should be stated as model-dependent, noting explicitly that for VW Hyi it rests only on the Scepi et al. scaling.

### What Changed
- **Removed all claims that $|B_{\phi,s}/B_z| = 1$ is a "model-independent lower limit" or "minimal Blandford–Payne bend"** (clarifying that Blandford & Payne 1982 constrains poloidal tilt $|B_{r,s}/B_z| > 1/\sqrt{3}$, not the toroidal pitch $\gamma_B \equiv |B_{\phi,s}/B_z|$).
- **Parameterized the uniform-$B_z$ exclusion explicitly as model-dependent** via the critical outer toroidal pitch $\gamma_{B,\rm crit} = [B_{z,\max}(\gamma_B=1)/B_{z,\min}^{\rm press}]^2$, and also reported sensitivity of $B_{z,\min}^{\rm press}$ to $\Sigma_{\rm in} \in [10, 50]\text{ g cm}^{-2}$ and outer $B_{z,\max}$ across Lesur's (2021, Eq. 5.3) full shearing-box uncertainty band $C_\upsilon = 40 \pm 30$ ($C_\upsilon = 10, 40, 70$) plus Scepi et al.'s (2018b) peak ($75.5$).
- **Explicitly stated that in VW Hyi uniform $B_z$ is NOT excluded at $|B_{\phi,s}/B_z| = 1$** ($\gamma_{B,\rm crit} = 1.966 > 1$, since $B_{z,\max}(1) = 23.1\text{ G} > B_{z,\min}^{\rm press} = 16.5\text{ G}$) and that its uniform-$B_z$ exclusion rests **strictly on the Scepi et al. (2018b) / Lesur (2021) shearing-box wind-torque scaling** ($B_{z,\max} = 14.51\text{--}3.38\text{ G}$ for $C_\upsilon = 10\text{--}75.5$).

### Before vs After Numbers (Part 3, Uniform-$B_z$ & Self-Consistent Midplane $\mu_{\rm gas}$)
| System | Previous Submission | Revised Submission (with self-consistent $\rho_0/\mu_{\rm gas}$) |
| :--- | :--- | :--- |
| **SS Cyg** | $B_{z,\min}^{\rm press} = 59.6\text{ G}$, $B_{z,\min}^{\rm Joule}(\text{noX}) = 52.7\text{ G}$, $B_{z,\max}(1) = 40.7\text{ G}$ ("model-independent"); $B_{z,\max}^{\rm Scepi} = 12.85\text{ G}$; $\mu_{\min} = 1.58\times 10^{29}$ | $B_{z,\min}^{\rm press} = 60.4\text{ G}$ ($[85.0, 38.4]\text{ G}$ for $\Sigma_{\rm in} = 10\text{--}50$), $B_{z,\min}^{\rm Joule}(\text{noX}) = 53.7\text{ G}$ ($\to 1.6\text{ G}$ w/X); **model-dependent** $\gamma_{B,\rm crit} = 0.454$; Lesur/Scepi ($C_\upsilon = 10/40/70/75.5$): $25.75/12.85/9.68/9.32\text{ G}$; $\mu_{\min} = 1.60\times 10^{29}$ |
| **U Gem** | $B_{z,\min}^{\rm press} = 61.1\text{ G}$, $B_{z,\min}^{\rm Joule}(\text{noX}) = 295.8\text{ G}$, $B_{z,\max}(1) = 27.9\text{ G}$ ("model-independent"); $B_{z,\max}^{\rm Scepi} = 8.71\text{ G}$; $\mu_{\min} = 2.79\times 10^{28}$ | $B_{z,\min}^{\rm press} = 62.3\text{ G}$ ($[87.8, 39.5]\text{ G}$), $B_{z,\min}^{\rm Joule}(\text{noX}) = 304.5\text{ G}$ ($\to 5.4\text{ G}$ w/X); **model-dependent** $\gamma_{B,\rm crit} = 0.201$; Lesur/Scepi: $17.65/8.70/6.38/6.09\text{ G}$; $\mu_{\min} = 2.84\times 10^{28}$ |
| **VW Hyi** | $B_{z,\min}^{\rm press} = 16.4\text{ G}$, $B_{z,\max}(1) = 23.1\text{ G}$, $B_{z,\max}^{\rm Scepi} = 6.34\text{ G}$ (grouped as excluded without explicitly flagging $\gamma_B = 1$ failure); $p_{\min} = 0.38$ | $B_{z,\min}^{\rm press} = 16.5\text{ G}$ ($[23.3, 10.5]\text{ G}$), $B_{z,\min}^{\rm Joule}(\text{noX}) = 17.7\text{ G}$ ($\to 0.4\text{ G}$ w/X); **$\gamma_{B,\rm crit} = 1.966 > 1$ (NOT excluded at $|B_{\phi,s}/B_z|=1$; exclusion rests strictly on Scepi/Lesur scaling: $14.51/6.34/3.69/3.38\text{ G}$)**; $p_{\min} = 0.39$; $\mu_{\min} = 6.06\times 10^{28}$ |
| **WZ Sge** | $B_{z,\min}^{\rm press} = 0.2\text{ G}$, $B_{z,\max}(1) = 11.6\text{ G}$, $B_{z,\max}^{\rm Scepi} = 1.19\text{ G}$ | $B_{z,\min}^{\rm press} = 0.2\text{ G}$, $\gamma_{B,\rm crit} = 2281$, Lesur/Scepi: $6.03/1.20/0.59/0.54\text{ G}$ (uniform $B_z$ not excluded) |

---

## Additional Technical & Citation Hygiene Improvements
1. **Self-consistent midplane $\rho_0/\mu_{\rm gas}$ iteration:** Replaced the fixed-$\rho = 10^{-6}\text{ g cm}^{-3}$ evaluation of $\mu_{\rm gas}$ in `previous/verify.py` with a 3-step fixed-point iteration `self_consistent_midplane()`, refining Part 2 growth rates by $<0.003$ and Part 3 bounds by $1\text{--}3\%$ (all updated consistently in `SOLUTION.md` and `CHANGES.md`).
2. **Citation verification (0 mismatches):**
   - Verified all **32/32** arXiv IDs in `## Sources` via `http://export.arxiv.org/api/query` with **0 title or author mismatches** (every title aligned verbatim with the live arXiv record), and added arXiv IDs for previously DOI-only papers that were downloaded and opened (Dubus et al. 2018, Gammie & Menou 1998, Ju et al. 2016 & 2017, Wheatley et al. 2003, Miller-Jones et al. 2013, Bitner et al. 2007, Echevarría et al. 2007, Steeghs et al. 2007), plus all newly cited papers (Hennebelle, Lesur & Fromang 2016, Jin 1996, Long & Knigge 2002, Matthews et al. 2015, Verner et al. 1996, Verner & Ferland 1996, Badnell 2006, Mazzotta et al. 1998).
   - Audited non-arXiv DOIs against Crossref and fixed **3 erroneous DOIs** present in the previous submission: Draine, Roberge & Dalgarno (1983) `10.1086/160603` $\to$ `10.1086/160617`; Morrison & McCammon (1983) `10.1086/161107` $\to$ `10.1086/161102`; Blondin (2000) `10.1016/S1384-1076(00)00008-0` $\to$ `10.1016/S1384-1076(00)00006-3`.
