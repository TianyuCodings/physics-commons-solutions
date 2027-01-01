# Leading-Order Bubble Wall Collision Integrals for Infrared Power-Enhanced Channels with Full HTL and Background-Field Screening: Wall-Velocity Shifts of $-1.52\%$ to $+0.01\%$ (Sign Depending on $c_M$ at Weaker Transitions) in `BM:xSM2`

## Result

We compute the leading-power $\mathcal{O}(g_w^2 T^2)$ linearized plasma collision operator for the infrared power-enhanced $2\to 2$ channels of a steady planar electroweak bubble wall—soft charged-$W^\pm$ exchange connecting $t_L \leftrightarrow b_L$ across all Standard Model (SM) bath species—retaining both the full momentum-dependent hard-thermal-loop (HTL) self-energies $\Pi_T(q_0, q)$ and $\Pi_E(q_0, q)$ (including Landau damping) and the scalar-background-induced mass $m_W^2(z) = \frac{1}{4} g_w^2 h^2(z)$ along the wall. Applying and extending the broken-phase soft-$W^\pm$ HTL sum-rule rate of Ghiglieri and Laine (`arXiv:1605.07720`, Eqs. (3.17), (5.32), and (5.33)) across the spatially varying wall down to $h(z) \to 0$, and cross-checking numerically with full 5D covariant Arnold–Moore–Yaffe (AMY2) HTL collision tensors (`hep-ph/0302165`, App. A), we embed the resulting $z$-dependent operator in a standalone spectral Boltzmann and equation-of-motion solver on the `BM:xSM2` benchmark of `arXiv:2510.27691` ($m_s = 85\text{ GeV}$, $\lambda_s = 1$, $\lambda_{hs} \in [0.72, 0.80]$), keeping all other transport, potential, and hydrodynamic inputs fixed.

Across all five `BM:xSM2` points, both out-of-equilibrium species sets (`tb_EW` and `t_EW`), and both evaluation methods (analytical AGZ sum rule and full 5D AMY2 HTL), replacing the symmetric-phase constant propagator mass $m_{W,\infty}^2 = \frac{11}{12} g_w^2 T^2$ with full HTL and background-field screening shifts the terminal wall velocity by **$-1.52\%$ to $+0.01\%$** at the central magnetic-screening choice $c_M = 0.5$ (`-1.11%` to `-0.08%` for `tb_EW`; `-1.52%` to `+0.01%` for `t_EW`, where `+0.01%` occurs for `t_EW` 5D AMY2 at $\lambda_{hs} = 0.72$). **At the weaker transitions ($\lambda_{hs} = 0.72$ and $0.74$), the sign of $\Delta v_w$ depends on the chosen non-perturbative symmetric-phase magnetic screening scale $c_M$**—switching from positive at $c_M = 0.25$ to negative at $c_M = 1.0$, and already $+0.01\%$ at $c_M = 0.5$ for `t_EW` AMY2 at $\lambda_{hs} = 0.72$—while across the full $c_M \in [0.25, 1.0]$ band $\Delta v_w / v_w$ spans $[-2.18\%, +0.54\%]$ (`tb_EW`) and $[-3.63\%, +1.26\%]$ (`t_EW`). At the stronger transitions ($\lambda_{hs} \in [0.76, 0.80]$), $\Delta v_w < 0$ across all $c_M \in [0.25, 1.0]$.

### Analytical Leading-Power Broken-Phase HTL Collision Operator

In a CP-conserving planar electroweak bubble wall ($\delta f_q = \delta f_{\bar q}$), charge-conjugation cancellation between $t_L b_L \to b_L t_L$ ($3 g_w^4 s^2/t^2$) and $t_L \bar t_L \to b_L \bar b_L$ ($3 g_w^4 u^2/t^2$) eliminates the nonlocal $\Delta\chi(\vec p_2)$ recoil at leading power $Q \sim g_w T \ll p_1 \sim T$. Summing all SM bath partners (3rd-generation quarks, 1st/2nd-generation quarks, 3 lepton generations, $\mathrm{SU}(2)_L$ gauge bosons, and optionally the Higgs doublet) reproduces the full one-loop $\mathrm{SU}(2)_L$ Debye mass squared $m_{D,W}^2 = (\frac{5}{3} + \frac{n_S}{6}) g_w^2 T^2$ (`arXiv:1605.07720` Eq. (3.4); $n_S = 0$ matching `arXiv:2510.27691` Fig. 2 left where Higgs interactions are omitted, $n_S = 1$ with the SM Higgs doublet restored). Applying the broken-phase soft-$W^\pm$ HTL spectral sum rule of Ghiglieri and Laine (`arXiv:1605.07720` Eqs. (3.17), (5.32), (5.33))—and extending it smoothly to $h(z) \to 0$ by keeping the transverse and electric Aurenche–Gelis–Zaraket (AGZ) sum-rule pieces (`hep-ph/0204146` Sec. 2, Eq. (17)) separate with a symmetric-phase magnetic IR scale $m_{\mathrm{mag}} = c_M g_w^2 T$—collapses the leading-power $\mathcal{O}(g_w^2 T^2)$ operator in the $(t_L, b_L)$ subspace to a purely local $2\times 2$ weak-isospin relaxation operator:
$$
\mathcal{C}_{a}^{\mathrm{P,HTL}}[\delta f](\vec p_1, z)
= \frac{g_w^2 p_1 T}{8\pi}\, \mathcal{I}_{\mathrm{AGZ}}(z)
\sum_{b \in \{t_L, b_L\}} \mathcal{M}_{ab}\,\delta f^b(\vec p_1, z),
\qquad
\mathcal{M} = \begin{pmatrix} +1 & -1 \\ -1 & +1 \end{pmatrix},
$$
with the dimensionless broken-phase HTL + Higgs screening factor separating into transverse (magnetic) and longitudinal (electric) pieces:
$$
\mathcal{I}_{\mathrm{AGZ}}(z) = \mathcal{I}_T(z) + \mathcal{I}_E(z)
= \ln\!\left(1 + \frac{m_{D,W}^2}{3\,[m_W^2(z) + m_{\mathrm{mag}}^2]}\right)
+ \ln\!\left(\frac{m_W^2(z) + m_{D,W}^2}{m_W^2(z) + m_{D,W}^2 / 3}\right),
$$
where $m_W(z) = \frac{1}{2} g_w h(z)$ and $m_{\mathrm{mag}} = c_M g_w^2 T$ parameterizes the non-perturbative symmetric-phase $\mathrm{SU}(2)_L$ magnetic screening scale (varied over $c_M \in [0.25, 1.0]$, with $c_M = 0.5$ as the central value). For $m_{\mathrm{mag}} \ll m_W(z)$ inside the broken phase, the plasmon scale $\frac{1}{3} m_{D,W}^2$ cancels identically between $\mathcal{I}_T$ and $\mathcal{I}_E$, recovering the broken-phase result $\mathcal{I}_{\mathrm{AGZ}}(z) \to \ln(1 + m_{D,W}^2 / m_W^2(z)) = 2\ln(\tilde m_W / m_W)$ of Ghiglieri and Laine (`arXiv:1605.07720` Eqs. (3.17), (3.23), (5.32), (5.33)). Regulating the same channels with symmetric-phase constant asymptotic mass $m_{W,\infty}^2 = \frac{11}{12} g_w^2 T^2$ (`arXiv:2510.27691` Eq. (3.12)) yields $\mathcal{I}_{\mathrm{const}} = m_{D,W}^2 / m_{W,\infty}^2 = 20/11 \approx 1.8182$ ($n_S = 0$) or $2.0000$ ($n_S = 1$), with an identical UV $m_{D,W}^2 / q_\perp^4$ tail so that the difference $\Delta\mathcal{C}_W(z)$ is UV-finite and soft-dominated.

### Soft-$W^\pm$ Relaxation Rate Along the Wall Profile

We evaluate the soft-$W^\pm$ conversion operator by two independent methods: **Method 1** (analytical leading-power AGZ sum rule $\mathcal{I}_{\mathrm{AGZ}}$) and **Method 2** (full 5D momentum-dependent covariant AMY2 HTL collision tensors integrated numerically on the $N=11$ Chebyshev momentum grid across $r_W = m_W(z)/T \in [0, 1.35]$). At typical thermal momentum $p_1 = 1.624\,T$ ($g_w = 0.6535$, $n_S = 0$, constant-mass `WallGo` baseline $\mathcal{I}_{\mathrm{const}}^{\mathrm{LP}} = 1.8182$, 5D finite-$g_w$ constant-mass baseline $\mathcal{I}_{\mathrm{const}}^{\mathrm{num}} = 1.5107$):

| $r_W = m_W(z)/T$ | $\mathcal{I}_{\mathrm{AGZ}}$ ($c_M=0.25$) | $\mathcal{I}_{\mathrm{AMY2}}$ ($c_M=0.25$) | $\mathcal{I}_{\mathrm{AGZ}}$ ($c_M=0.50$) $[\mathcal{I}_T, \mathcal{I}_E]$ | $\mathcal{I}_{\mathrm{AMY2}}$ ($c_M=0.50$) | $\mathcal{I}_{\mathrm{AGZ}}$ ($c_M=1.00$) | $\mathcal{I}_{\mathrm{AMY2}}$ ($c_M=1.00$) |
|---:|---:|---:|---:|---:|---:|---:|
| $0.00$ (sym.) | $4.1812$ | $3.1458$ | $2.9238\;[1.825, 1.099]$ | $2.5186$ | $1.9319$ | $1.5901$ |
| $0.16$ | $3.0346$ | $2.6070$ | $2.4976\;[1.466, 1.031]$ | $2.1690$ | $1.7927$ | $1.4738$ |
| $0.42$ (wall) | $1.5809$ | $1.3240$ | $1.4910\;[0.727, 0.764]$ | $1.2328$ | $1.2717$ | $1.0086$ |
| $0.60$ (broken) | $1.0787$ | $0.8569$ | $1.0453\;[0.461, 0.585]$ | $0.8226$ | $0.9476$ | $0.7224$ |
| $0.80$ (broken) | $0.7429$ | $0.5549$ | $0.7295\;[0.297, 0.432]$ | $0.5411$ | $0.6858$ | $0.4959$ |
| $1.05$ | $0.4963$ | $0.3419$ | $0.4910\;[0.188, 0.303]$ | $0.3364$ | $0.4726$ | $0.3175$ |
| $1.35$ | $0.3290$ | $0.2050$ | $0.3269\;[0.120, 0.207]$ | $0.2029$ | $0.3192$ | $0.1950$ |

In the symmetric phase ($r_W = 0$, $c_M = 0.5$), unscreened static magnetic $W^\pm$ modes enhance the soft-$W^\pm$ rate by $+61\%$ in AGZ ($+67\%$ in 5D AMY2 relative to $\mathcal{I}_{\mathrm{const}}^{\mathrm{num}}$). Inside the broken phase ($r_W = 0.60\text{--}0.80$), the Higgs mass perturbatively screens the magnetic sector (shrinking $c_M$-sensitivity between $0.25$ and $0.50$ to $\le 4.2\%$) and suppresses the rate by $-43\%$ to $-60\%$ in AGZ ($-46\%$ to $-64\%$ in AMY2).

### Terminal Wall Speed Shift $\Delta v_w$ in Benchmark `BM:xSM2`

Solving the full coupled `WallGo` Boltzmann, energy-momentum, and scalar equation-of-motion system at spectral resolution $(M=24, N=11)$ across $\lambda_{hs} \in \{0.72, 0.74, 0.76, 0.78, 0.80\}$ (fixing all other interactions, thermal potential, and hydrodynamics identically to `arXiv:2510.27691` Fig. 2 left, $n_S = 0$):

#### Table 1: Out-of-Equilibrium $(t_L, t_R, b_L)$ (`tb_EW`, Physical Coupled Isospin Doublet)

| $\lambda_{hs}$ | $T_n$ [GeV] | $v_n/T_n$ | $m_W(v_n)/T_n$ | $v_w^{\mathrm{const}}$ (C-sym. SM) | $v_w^{\mathrm{const}}$ (`wgBug`) | Pub. (`2510.27691`) | $\Delta v_w^{\mathrm{AGZ}}$ ($c_M=0.5$) $[c_M=1.0, 0.25]$ | $\Delta v_w^{\mathrm{AMY2}}$ ($c_M=0.5$) $[c_M=1.0, 0.25]$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $0.72$ | $108.92$ | $1.753$ | $0.573$ | $0.3395$ | $0.3365$ | $0.2994 \pm 0.0069^*$ | $-0.0008\;(-0.23\%)\;[-0.0059, +0.0015]$ | $-0.0003\;(-0.08\%)\;[-0.0054, +0.0018]$ |
| $0.74$ | $104.97$ | $1.879$ | $0.614$ | $0.3392$ | $0.3361$ | $0.3353 \pm 0.0116$ | $-0.0020\;(-0.60\%)\;[-0.0067, +0.0000]$ | $-0.0015\;(-0.43\%)\;[-0.0061, +0.0004]$ |
| $0.76$ | $100.44$ | $2.032$ | $0.664$ | $0.3615$ | $0.3583$ | $0.3581 \pm 0.0114$ | $-0.0034\;(-0.93\%)\;[-0.0079, -0.0014]$ | $-0.0027\;(-0.74\%)\;[-0.0071, -0.0009]$ |
| $0.78$ | $94.33$ | $2.262$ | $0.739$ | $0.4411$ | $0.4380$ | $0.4351 \pm 0.0112$ | $-0.0049\;(-1.11\%)\;[-0.0093, -0.0030]$ | $-0.0041\;(-0.93\%)\;[-0.0084, -0.0024]$ |
| $0.80$ | $84.92$ | $2.632$ | $0.860$ | $0.5578$ | $0.5564$ | $0.5541 \pm 0.0037$ | $-0.0031\;(-0.56\%)\;[-0.0052, -0.0023]$ | $-0.0027\;(-0.49\%)\;[-0.0047, -0.0020]$ |

$^*$At $\lambda_{hs} = 0.72$, the published `arXiv:2510.27691` Fig. 2 left ($M=30$) values are biased downward by a stale-grid warm-start bug in `WallGo v1.1.1` (`src/WallGo/equationOfMotion.py` lines 578, 909, and 1466), **not** by `truncationOption=AUTO` (see `Verification` and `Comparison with known results` #4). For $\lambda_{hs} \in [0.74, 0.80]$, our `wgBug` baseline reproduces the published Fig. 2 left curves to $0.02\text{--}0.62\sigma$; at $\lambda_{hs} = 0.72$, both `WallGo v1.1.1` with the grid update fixed (`M=30`) and our standalone solver (`M=30`) agree to $0.00003\text{--}0.0002$. (Note: for `tb_EW` AGZ at $\lambda_{hs} = 0.74, c_M = 0.25$, the unrounded shift is strictly positive, $+0.00004$, rounding to $+0.0000$ at four decimal places.)

#### Table 2: Out-of-Equilibrium $(t_L, t_R)$ (`t_EW`, Bottom Quark in Equilibrium)

| $\lambda_{hs}$ | $v_w^{t,\mathrm{QCD}}$ | $v_w^{\mathrm{const}}$ (C-sym. SM) | $v_w^{\mathrm{const}}$ (`wgBug`) | Pub. (`2510.27691`) | $\Delta v_w^{\mathrm{AGZ}}$ ($c_M=0.5$) $[c_M=1.0, 0.25]$ | $\Delta v_w^{\mathrm{AMY2}}$ ($c_M=0.5$) $[c_M=1.0, 0.25]$ |
|---:|---:|---:|---:|---:|---:|---:|
| $0.72$ | $0.2735$ | $0.3595$ | $0.3537$ | $0.3305 \pm 0.0084^*$ | $-0.0008\;(-0.24\%)\;[-0.0109, +0.0041]$ | $+0.0001\;(+0.01\%)\;[-0.0100, +0.0045]$ |
| $0.74$ | $0.2758$ | $0.3583$ | $0.3526$ | $0.3552 \pm 0.0096$ | $-0.0031\;(-0.86\%)\;[-0.0122, +0.0014]$ | $-0.0020\;(-0.57\%)\;[-0.0111, +0.0019]$ |
| $0.76$ | $0.2967$ | $0.3806$ | $0.3748$ | $0.3745 \pm 0.0121$ | $-0.0052\;(-1.37\%)\;[-0.0138, -0.0010]$ | $-0.0040\;(-1.06\%)\;[-0.0126, -0.0003]$ |
| $0.78$ | $0.3707$ | $0.4587$ | $0.4537$ | $0.4517 \pm 0.0106$ | $-0.0070\;(-1.52\%)\;[-0.0147, -0.0034]$ | $-0.0057\;(-1.25\%)\;[-0.0133, -0.0026]$ |
| $0.80$ | $0.5177$ | $0.5656$ | $0.5636$ | $0.5628 \pm 0.0047$ | $-0.0041\;(-0.73\%)\;[-0.0074, -0.0026]$ | $-0.0035\;(-0.62\%)\;[-0.0067, -0.0022]$ |

### Key Physical Findings

1. **Strong partial cancellation of opposite-sign $\mathcal{O}(1)$ effects across the wall**: Isolating each effect at $c_M = 0.5$ explains why the net central wall-speed shift spans **$-1.52\%$ to $+0.01\%$**—with the sign at the weaker transitions ($\lambda_{hs} = 0.72, 0.74$) depending on the chosen $c_M$, and the full $c_M \in [0.25, 1.0]$ band spanning $[-2.18\%, +0.54\%]$ (`tb_EW`) and $[-3.63\%, +1.26\%]$ (`t_EW`):
   - **Momentum-dependent HTL without Higgs mass** (`htl_sym_only`): increases $v_w$ by $+0.0229\;(+6.39\%)$ (`t_EW`) and $+0.0108\;(+3.18\%)$ (`tb_EW`) at $\lambda_{hs}=0.74$ ($+0.0197\;/\;+4.28\%$ and $+0.0110\;/\;+2.49\%$ at $\lambda_{hs}=0.78$).
   - **Background Higgs mass without HTL** (`const_plus_higgs`, $m_{W,\infty}^2 \to m_{W,\infty}^2 + m_W^2(z)$): decreases $v_w$ by $-0.0132\;(-3.69\%)$ (`t_EW`) and $-0.0073\;(-2.15\%)$ (`tb_EW`) at $\lambda_{hs}=0.74$ ($-0.0155\;/\;-3.39\%$ and $-0.0097\;/\;-2.21\%$ at $\lambda_{hs}=0.78$).
   - **Full HTL + Higgs mass with symmetric-phase magnetic scale suppressed** (`htl_higgs_mag_mw`, $m_{\mathrm{mag}} = m_{W,\infty}$): decreases $v_w$ by $-0.0183\;(-5.10\%)$ (`t_EW`) and $-0.0102\;(-3.00\%)$ (`tb_EW`) at $\lambda_{hs}=0.74$ ($-0.0202\;/\;-4.40\%$ and $-0.0126\;/\;-2.86\%$ at $\lambda_{hs}=0.78$).
   - **Adding $z$-dependent thermal Debye mass $m_{D,W}^2(z)$** (`htl_higgs_mD_z`, Boltzmann suppression of massive $t_L$ and $W$ inside the broken phase): strengthens the net negative shift at $c_M = 0.5$ to $-0.0047\;(-1.30\%)$ / $-0.0029\;(-0.86\%)$ at $\lambda_{hs}=0.74$ and $-0.0087\;(-1.90\%)$ / $-0.0060\;(-1.37\%)$ at $\lambda_{hs}=0.78$.
   - **Restoring the Higgs doublet in the soft-$W^\pm$ bath** (`with_higgs_bath_tb`, $n_S=1$, $m_{D,W}^2 = \frac{11}{6}g_w^2 T^2$): shifts the constant-mass baseline to $0.3409$ ($\lambda_{hs}=0.74$) and $0.4430$ ($\lambda_{hs}=0.78$), with $\Delta v_w^{\mathrm{AGZ}}(0.5) = -0.0033\;(-0.98\%)$ and $-0.0062\;(-1.41\%)$, and $\Delta v_w^{\mathrm{AMY2}}(0.5) = -0.0026\;(-0.77\%)$ and $-0.0053\;(-1.19\%)$.
2. **Tight agreement between analytical AGZ and full 5D AMY2 HTL**: Across all five benchmark points and both particle sets, Method 1 (AGZ) and Method 2 (full 5D AMY2) agree to within $0.0004\text{--}0.0013$ in $\Delta v_w$ ($|\Delta v_w^{\mathrm{AMY2}}| \approx 0.66\text{--}0.88\,|\Delta v_w^{\mathrm{AGZ}}|$ away from the near-zero cancellation at $\lambda_{hs}=0.72$), because finite-$g_w$ phase-space restrictions suppress both the HTL and constant-mass 5D integrals by comparable factors ($\sim 15\%\text{--}20\%$).
3. **Isospin-singlet screening in `tb_EW`**: Treating $b_L$ out of equilibrium reduces $|\Delta v_w|$ by a factor of $\sim 1.3\text{--}1.6$ relative to `t_EW` (for $\lambda_{hs} \ge 0.74$), because the leading-power operator vanishes identically on the weak-isospin singlet mode $\chi^{t_L} + \chi^{b_L}$.
4. **Two reproducibility findings in the `WallGo` ecosystem**:
   - **C-symmetry bug in `WallGoMatrix v1.1.0`** (also present in `WallGo v1.1.1`'s bundled `matrixElements.ew.json`): Auditing `Kernel/matrixElements.m` (lines 474 and 483) shows that `CreateMatrixElement["F1F2toF3F4"]` assigns the $t_L\bar t_L \to b_L\bar b_L$ ($3 g_w^4 u^2/t^2$) amplitude to `(TopL, LightQuark -> LightQuark, TopL)`, violating C-symmetry cancellation of the leading-power nonlocal kernel and biasing `BM:xSM2` wall speeds downward by $-0.0021$ to $-0.0058$ (`t_EW`) and $-0.0014$ to $-0.0032$ (`tb_EW`).
   - **Stale-grid warm-start bug in `WallGo v1.1.1`**: At $\lambda_{hs} = 0.72$, shock heating at $v_{\max} = v_J = 0.6342$ drives $T_+ = 119.77\text{ GeV}$ and $T_- = 115.69\text{ GeV}$ above $T_c = 113.44\text{ GeV}$ ($T_- - T_c = +2.25\text{ GeV}$), blowing up the initial wall-width guess passed to `brentq` (`equationOfMotion.py` line 578), which `wallPressure()` freezes into `Grid3Scales` via a single entry call to `_updateGrid()` (line 909) while displacing the grid center to $\xi_c T_n = -24.7$ via `-wallThicknessGrid * log(2)/2` (line 1466). At $M=30$, this leaves the physical wall severely under-resolved and accounts quantitatively for the downward shift of the published Fig. 2 left points at $\lambda_{hs} = 0.72$ (e.g., `t_QCD` $0.2272 \pm 0.0041$ vs the continuum value $0.2731$), as well as the mild $+0.004\text{--}0.005$ upward offset at $\lambda_{hs} = 0.74, 0.76$ ($T_- - T_c = +1.89, +1.18\text{ GeV}$), whereas for $\lambda_{hs} = 0.78, 0.80$, $T_-(v_J) < T_c$ so the grid stays compact and $M=30$ agrees with the updated-grid continuum limit to $\le 0.0018$.

## Claim

full solution

## Which open part

This addresses the open theoretical-uncertainty problem posed in `arXiv:2510.27691` (Sec. 3.3 and Sec. 5) and left open by `arXiv:2607.14867` (Sec. 1):

- In `arXiv:2510.27691`, van de Vis et al. showed that power-enhanced $2\to 2$ channels ($\mathcal{C}_{\mathrm{P}}/\delta f \sim g_w^2 T^2$) suffer an unavoidable $\mathcal{O}(1)$ error when regulated with symmetric-phase constant propagator masses, because both full momentum-dependent HTL self-energies and background-field-dependent masses $m_W(z)$ enter at leading power. They left the broken-phase HTL computation open and instead proxied the uncertainty by rescaling the entire collision tensor with a constant `collisionMultiplier`.
- In `arXiv:2607.14867`, Branchina et al. incorporated constant symmetric-phase thermal masses (`Eq. (2.28)`) into external local-equilibrium distributions, while keeping constant symmetric-phase propagator regulators (`Eq. (2.16)`) and omitting the $t_L b_L$ power-enhanced weak channels (`Table 1`).

Building on the broken-phase soft-$W^\pm$ HTL sum-rule rate of Ghiglieri and Laine (`arXiv:1605.07720`, Eqs. (3.17), (5.32), (5.33)) and the broken-phase HTL propagator decomposition of Biondini, Eriksson, and Laine (`arXiv:2505.05206`, Eqs. (3.9)–(3.18)), we apply and extend the leading-power $\mathcal{O}(g_w^2 T^2)$ collision operator across the bubble wall—both analytically (separated transverse/electric AGZ sum rules down to $h(z) = 0$) and numerically (full 5D covariant AMY2 HTL)—and quantify the resulting change in terminal wall velocity $\Delta v_w$ in `BM:xSM2` while holding all other transport, potential, and hydrodynamic inputs fixed.

Remaining items outside the scope of the leading-order $2\to 2$ perturbative HTL problem as posed are transparently noted: (i) non-perturbative lattice determination of the symmetric-phase $\mathrm{SU}(2)_L$ magnetic screening scale $m_{\mathrm{mag}} = c_M g_w^2 T$ (here bracketed over $c_M \in [0.25, 1.0]$); (ii) collinear/timelike $1\leftrightarrow 2$ splitting processes (e.g. $t_L \to b_L W^+$ where $m_t(z) > m_W(z)$) and field-dependent external masses inside $2\to 2$ kinematics; and (iii) non-equilibrium bosonic $W$-transport in `tW_EW` where soft $p \sim g_w T$ external boson modes require effective classical-field or HTL-plasmon kinetics beyond the standard $2\to 2$ Boltzmann operator.

## Derivation

### 1. Inventory of Power-Enhanced $2\to 2$ Channels in the Electroweak Plasma

In the `WallGo` normalization (`arXiv:2411.04970` Eq. (3.30), `arXiv:2510.27691` Eq. (3.14)), the linearized collision operator acting on species $a$ (with $N_a$ internal degrees of freedom and $\delta f^a(\vec p) = f_{\mathrm{eq}}^a(1 \pm f_{\mathrm{eq}}^a)\chi^a(\vec p)$) is
$$
\mathcal{C}_a^{\mathrm{lin}}[\delta f](\vec p_1) = \frac{1}{4}\sum_{b,c,d}\int_{\vec p_2,\vec p_3,\vec p_4}
\frac{(2\pi)^4\delta^{(4)}(P_1 + P_2 - P_3 - P_4)}{2E_2\,2E_3\,2E_4}\,
|M_{ab\to cd}|^2\, f_{\mathrm{eq}}^a f_{\mathrm{eq}}^b (1\pm f_{\mathrm{eq}}^c)(1\pm f_{\mathrm{eq}}^d)
\bigl[\chi^a(\vec p_1)+\chi^b(\vec p_2)-\chi^c(\vec p_3)-\chi^d(\vec p_4)\bigr],
$$
where $|M_{ab\to cd}|^2 = \frac{1}{N_a}\sum_{\mathrm{all\ d.o.f.}}|\mathcal{T}_{ab\to cd}|^2$ includes symmetry factors for identical particles in the initial or final state as in `WallGoMatrix`.

For a soft $t$-channel exchange $Q = P_1 - P_3 = (\omega, \vec q)$ with $|\omega| < q \sim g_w T \ll p_1 \sim T$, the phase-space integral over $d^4 Q / (-t)^2$ produces an infrared power enhancement $\sim g_w^4 T^4 / m_{\mathrm{eff}}^2 \sim g_w^2 T^2$ **if and only if** the statistical bracket $\chi^a(\vec p_1) - \chi^c(\vec p_1 - \vec q)$ fails to vanish at $Q \to 0$ (`arXiv:2510.27691` Eqs. (3.16)–(3.20); cf. leading-log classification in `hep-ph/0010177`). In the $\mathrm{SU}(3)_c \times \mathrm{SU}(2)_L$ Standard Model with a CP-conserving planar wall:
- Gluon ($g$) and neutral $W^3$ exchanges preserve species ($c = a$), so $\chi^a(\vec p_1) - \chi^a(\vec p_1 - \vec q) = \mathcal{O}(q/T)$, softening the integral to leading-logarithmic order $\mathcal{O}(g^4 T^2 \ln(1/g))$.
- Soft $W$-boson exchange among degenerate out-of-equilibrium $W$ states ($\delta f_{W^+} = \delta f_{W^-} = \delta f_{W^3}$, zero net weak isospin in a CP-conserving wall) also cancels at $Q \to 0$.
- Soft fermion exchange has $|M|^2 \sim 1/(-t)$, which is leading-logarithmic.
- **Only soft charged-$W^\pm$ exchange connecting $t_L \leftrightarrow b_L$** has both $|M|^2 \sim 1/t^2$ and $\chi^{t_L}(\vec p_1) - \chi^{b_L}(\vec p_1) \neq 0$ (since $m_t(z) \gg m_b(z)$ drives $\delta f^{t_L} \neq \delta f^{b_L}$).

Collecting every $t$-channel charged-$W^\pm$ scattering amplitude converting $t_L(P_1) \to b_L(P_3)$ (averaging over $N_{t_L} = 6$ degrees of freedom—3 colors $\times$ particle/antiparticle—and identically for $b_L \to t_L$):

1. **3rd-generation quarks (active)**:
   - $t_L b_L \to b_L t_L$ ($t$-channel $W^+$): $|M|^2 = 3 g_w^4 s^2 / t^2$, bracket $\chi^{t_L}(p_1) + \chi^{b_L}(p_2) - \chi^{b_L}(p_3) - \chi^{t_L}(p_4)$.
   - $t_L \bar t_L \to b_L \bar b_L$ ($t$-channel $W^+$): $|M|^2 = 3 g_w^4 u^2 / t^2$, bracket $\chi^{t_L}(p_1) + \chi^{t_L}(p_2) - \chi^{b_L}(p_3) - \chi^{b_L}(p_4)$ (using $\chi^{\bar q} = \chi^q$ in a CP-conserving plasma).
2. **1st and 2nd-generation quarks** ($u_L, d_L, c_L, s_L$, in equilibrium): $|M|^2 = 6 g_w^4 (s^2 + u^2)/t^2$.
3. **3 lepton generations** ($\nu_L, e_L$, in equilibrium): $|M|^2 = 3 g_w^4 (s^2 + u^2)/t^2$.
4. **$\mathrm{SU}(2)_L$ gauge bosons** ($W^\pm, W^3$, in equilibrium): $|M|^2 = 4 g_w^4 (s^2 + u^2)/t^2$.
5. **SM Higgs doublet** ($\Phi$, when $n_S = 1$): $|M|^2 = 2 g_w^4 (-s u)/t^2$.

### 2. Leading-Power C-Symmetry Cancellation and the `WallGoMatrix v1.1.0` Bug

At soft momentum transfer $Q \to 0$, $p_3 \to p_1$, $p_4 \to p_2$, and $u = -s - t \to -s$, so $s^2 \simeq u^2 \simeq -su$. Summing the two 3rd-generation quark processes gives
$$
3 g_w^4 \frac{s^2}{t^2}\bigl[\Delta\chi(\vec p_1) - \Delta\chi(\vec p_2)\bigr]
+ 3 g_w^4 \frac{u^2}{t^2}\bigl[\Delta\chi(\vec p_1) + \Delta\chi(\vec p_2)\bigr]
= 6 g_w^4 \frac{s^2}{t^2}\,\Delta\chi(\vec p_1) + \mathcal{O}\!\left(g_w^4 \frac{s}{t}\,\Delta\chi(\vec p_2)\right),
$$
where $\Delta\chi \equiv \chi^{t_L} - \chi^{b_L}$. The $\mathcal{O}(g_w^2 T^2)$ nonlocal recoil $\pm \Delta\chi(\vec p_2)$ cancels identically by charge-conjugation symmetry. (Likewise, in $t_L W \to b_L W$, any out-of-equilibrium $\delta f_W$ cancels between $W^+$ and $W^-$.) Therefore, the leading-power operator in $(t_L, b_L)$ is purely local in $\vec p_1$ and depends exclusively on the isospin-triplet combination $\Delta\chi(\vec p_1) = \chi^{t_L}(\vec p_1) - \chi^{b_L}(\vec p_1)$, annihilating the isospin singlet $\chi^{t_L} + \chi^{b_L}$.

By contrast, in `WallGoMatrix v1.1.0` (`Kernel/matrixElements.m`, lines 474 and 483; also reflected in `WallGo v1.1.1`'s bundled `matrixElements.ew.json`), `CreateMatrixElement["F1F2toF3F4"]` constructs `A1 = 2*(s^2 + u^2)` multiplying `CT * CTrT` rather than separating `2*s^2 * CT * CTrT + 2*u^2 * CTC * CTCC` (with `CTCC = Conjugate[CTC]` already defined on line 461 and unused in `totRes`). For $t_L b_L$ charged-current scattering, this assigns the $3 g_w^4 u^2/t^2$ amplitude to `(TopL, LightQuark -> LightQuark, TopL)` (`0,2->2,0`) and zero to `(TopL, TopL -> LightQuark, LightQuark)` (`0,0->2,2`), preserving the local loss term $+6 g_w^4 (s^2/t^2)\Delta\chi(\vec p_1)$ while introducing a spurious $\mathcal{O}(g_w^2 T^2)$ nonlocal term $-6 g_w^4 (s^2/t^2)\Delta\chi(\vec p_2)$ that violates C-symmetry cancellation.

### 3. Application and Extension of the Ghiglieri–Laine Broken-Phase HTL Rate Across the Wall

For soft spacelike transfer $Q = (\omega, \vec q)$ with $x = \omega/q \in (-1, 1)$ and $Q_E^2 \equiv -t = q^2 - \omega^2 > 0$, the gauge-invariant HTL-resummed broken-phase $W^\pm$ propagator contracted with conserved massless fermion currents takes the form (`arXiv:2505.05206` Eqs. (3.9)–(3.18), `arXiv:1605.07720` App. B Eqs. (B.4)–(B.7)):
$$
D^R_{\mu\nu}(Q) = \mathbb{P}^T_{\mu\nu}(Q)\,G_T(Q) + \mathbb{P}^E_{\mu\nu}(Q)\,G_E(Q),
$$
where $\mathbb{P}^T_{ij} = -(\delta_{ij} - q_i q_j / q^2)$ (zero temporal components), $\mathbb{P}^E_{\mu\nu} = u_{T\mu} u_{T\nu} / u_T^2$ with $u_T^\mu = u^\mu - (u\cdot Q / Q^2) Q^\mu$, and the complex retarded propagators including the local background Higgs mass $m_W^2(z) = \frac{1}{4} g_w^2 h^2(z)$ and symmetric-phase magnetic IR cutoff $m_{\mathrm{mag}}^2 = (c_M g_w^2 T)^2$ are
$$
G_E(Q) = \frac{1}{Q_E^2 + m_W^2(z) + \Pi_E(x)}, \qquad
G_T(Q) = \frac{1}{Q_E^2 + m_W^2(z) + m_{\mathrm{mag}}^2 + \Pi_T(x)}.
$$
The retarded HTL self-energies for $|x| < 1$ are (`arXiv:1605.07720` App. B Eqs. (B.6)–(B.7), `arXiv:2505.05206` Eqs. (3.10)–(3.11)):
$$
\Pi_E(x) = m_{D,W}^2 (1 - x^2)\!\left[1 - \frac{x}{2}\ln\frac{1+x}{1-x} + \frac{i\pi}{2} x\right],
\qquad
\Pi_T(x) = m_{D,W}^2 \!\left[\frac{x^2}{2} + \frac{x(1-x^2)}{4}\left(\ln\frac{1+x}{1-x} - i\pi\right)\right].
$$
Summing the bath weights across all fermion, gauge, and scalar partners in the soft-transfer limit yields the one-loop $\mathrm{SU}(2)_L$ Debye mass squared (noting $\frac{1}{T}\int_0^\infty \frac{dp_2\,p_2^2}{\pi^2} f_F(p_2)(1-f_F(p_2)) = 2\int_0^\infty \frac{dp_2\,p_2}{\pi^2} f_F(p_2) = \frac{T^2}{6}$ and $\frac{1}{T}\int_0^\infty \frac{dp_2\,p_2^2}{\pi^2} f_B(p_2)(1+f_B(p_2)) = 2\int_0^\infty \frac{dp_2\,p_2}{\pi^2} f_B(p_2) = \frac{T^2}{3}$):
- Fermions: $(3 + 6 + 3)$ Weyl doublets $\times \frac{1}{2T} \int_0^\infty \frac{dp_2\,p_2^2}{\pi^2} f_F(p_2)(1-f_F(p_2)) = 6 \cdot \frac{T^2}{6} = T^2 \;\Rightarrow\; 1 \cdot g_w^2 T^2$.
- $\mathrm{SU}(2)_L$ gauge bosons: $4 \cdot \frac{1}{2T} \int_0^\infty \frac{dp_2\,p_2^2}{\pi^2} f_B(p_2)(1+f_B(p_2)) = 2 \cdot \frac{T^2}{3} = \frac{2}{3} T^2 \;\Rightarrow\; \frac{2}{3} g_w^2 T^2$.
- SM Higgs doublet ($n_S = 1$): $\frac{1}{2}\cdot 2 \cdot \frac{1}{2T} \int_0^\infty \frac{dp_2\,p_2^2}{\pi^2} f_B(p_2)(1+f_B(p_2)) = \frac{1}{6} T^2 \;\Rightarrow\; \frac{1}{6} g_w^2 T^2$.

Hence $m_{D,W}^2 = (\frac{5}{3} + \frac{n_S}{6}) g_w^2 T^2$, matching `arXiv:1605.07720` Eq. (3.4) and `arXiv:2505.05206` Eq. (3.12) ($m_{D,W}^2 = \frac{11}{6} g_w^2 T^2$ for $n_S = 1$, $\frac{5}{3} g_w^2 T^2$ for $n_S = 0$).

In the AMY2 soft-exchange replacement (`hep-ph/0302165` App. A, Eqs. (A.6)–(A.12)), contracting $D^R_{\mu\nu}(Q)$ with $(2P_1)^\mu$ and $(2P_2)^\nu$ at soft $Q$ ($P_1 \cdot \hat q = p_1 x$, $P_2 \cdot \hat q = p_2 x$) gives
$$
D^R_{\mu\nu}(Q)\,(2P_1)^\mu (2P_2)^\nu = 4 p_1 p_2 (1 - x^2)\bigl[G_E(Q) - G_T(Q)\cos\phi_{12}\bigr].
$$
Averaging its modulus squared over the relative azimuth $\phi_{12}$ yields the algebraic identity linking the AMY2 squared matrix element to the HTL spectral functions $\rho_{T,E}(Q) = \mathrm{Im}\,G_{T,E}(Q)$:
$$
m_{D,W}^2 (1 - x^2)\left(|G_E(Q)|^2 + \frac{1}{2}|G_T(Q)|^2\right)
= \frac{2}{\pi}\,\frac{\rho_T(Q) - \rho_E(Q)}{x}
\qquad \text{(holding identically for all } Q_E, x, m_W, m_{\mathrm{mag}}\text{)}.
$$
Substituting into the leading-power soft-$Q$ phase-space integral ($\int_{-\infty}^\infty \frac{d\omega}{2\pi}\int \frac{d^3 q}{(2\pi)^3} \frac{\delta(\omega - \vec q\cdot\hat p_1)}{q} = \int \frac{d^2 q_\perp}{(2\pi)^2} \int_{-1}^1 \frac{dx}{2\pi(1-x^2)}$ with $Q_E^2 = q_\perp^2$ and the remaining $(1-x^2)$ factor from $|D^R_{\mu\nu}(2P_1)^\mu(2P_2)^\nu|^2$ cancelling the denominator; equivalently in thermal-field-theory form, $1+n_B(\omega)-n_F(p_1-\omega) \simeq T/\omega$ with $\frac{d\omega}{\omega}\frac{q_\perp^2}{q^2} = \frac{dx}{x}$) yields
$$
\mathcal{C}_a^{\mathrm{P,HTL}}[\delta f](\vec p_1, z)
= \frac{g_w^2 p_1 T}{8\pi} \int_0^\infty dq_\perp^2
\left[\int_0^1 \frac{dx}{x}\,\frac{2}{\pi}\bigl(\rho_T(q_\perp, x) - \rho_E(q_\perp, x)\bigr)\right]
\sum_{b\in\{t_L,b_L\}} \mathcal{M}_{ab}\,\delta f^b(\vec p_1, z).
$$
In the broken phase ($m_{\mathrm{mag}} = 0$, $m_W > 0$), Ghiglieri and Laine (`arXiv:1605.07720` Eqs. (3.17), (3.23), (5.32), (5.33)) evaluated this soft-$W^\pm$ spectral integral via the broken-phase sum rule
$$
\int_{-\infty}^{\infty}\frac{\mathrm{d}q_0}{\pi}\,\frac{\rho_{T2} - \rho_{E2}}{q_0}\,\frac{q_\perp^2}{q_\perp^2 + q_0^2}
= \frac{1}{q_\perp^2 + m_W^2} - \frac{1}{q_\perp^2 + m_W^2 + m_{D,W}^2},
$$
obtaining the closed-form broken-phase rate $k_0 \Gamma^{(W)}_{2\to 2} = \frac{g_w^2 k_0 T}{8\pi} \cdot 2\ln(\tilde m_W / m_W) = \frac{g_w^2 k_0 T}{8\pi}\ln(1 + m_{D,W}^2 / m_W^2)$.

To extend this broken-phase result smoothly across the bubble wall down to the symmetric phase $h(z) \to 0$ (where $m_W(z) \to 0$ and the unscreened transverse magnetic mode diverges logarithmically), we apply the AGZ spectral sum rule (`hep-ph/0204146` Sec. 2, Eq. (17)) **separately** to the transverse and electric pieces, using $\Pi_T(0) = 0$, $\Pi_T(\infty) = \frac{1}{3}m_{D,W}^2$ and $\Pi_E(0) = m_{D,W}^2$, $\Pi_E(\infty) = \frac{1}{3}m_{D,W}^2$, while retaining $m_{\mathrm{mag}}^2 = (c_M g_w^2 T)^2$ solely in the magnetic propagator $G_T$:
$$
\int_0^1 \frac{dx}{x}\,\frac{2}{\pi}\,\rho_T(q_\perp, x)
= \frac{1}{q_\perp^2 + m_W^2(z) + m_{\mathrm{mag}}^2} - \frac{1}{q_\perp^2 + m_W^2(z) + m_{\mathrm{mag}}^2 + m_{D,W}^2/3},
$$
$$
\int_0^1 \frac{dx}{x}\,\frac{2}{\pi}\bigl(-\rho_E(q_\perp, x)\bigr)
= \frac{1}{q_\perp^2 + m_W^2(z) + m_{D,W}^2/3} - \frac{1}{q_\perp^2 + m_W^2(z) + m_{D,W}^2}.
$$
Integrating both rational functions over $q_\perp^2 \in (0, \infty)$ is UV-convergent and yields our wall-spanning extension quoted in **Result**:
$$
\mathcal{I}_T(z) = \ln\!\left(1 + \frac{m_{D,W}^2}{3\,[m_W^2(z) + m_{\mathrm{mag}}^2]}\right),
\qquad
\mathcal{I}_E(z) = \ln\!\left(\frac{m_W^2(z) + m_{D,W}^2}{m_W^2(z) + m_{D,W}^2/3}\right).
$$
As $m_{\mathrm{mag}} \to 0$ inside the broken phase, the $\frac{1}{3}m_{D,W}^2$ plasmon scale cancels identically between $\mathcal{I}_T$ and $\mathcal{I}_E$, recovering Ghiglieri and Laine's broken-phase formula $\mathcal{I}_T + \mathcal{I}_E = \ln(1 + m_{D,W}^2 / m_W^2(z))$ (`arXiv:1605.07720` Eqs. (3.17), (5.32), (5.33)). As $q_\perp \gg m_{D,W}, m_W$, both the HTL integrand and the constant-mass `WallGo` integrand $m_{D,W}^2 / (q_\perp^2 + m_{W,\infty}^2)^2$ share the identical UV tail $m_{D,W}^2 / q_\perp^4$, while integrating the constant-mass regulator over $q_\perp^2 \in (0, \infty)$ gives $\mathcal{I}_{\mathrm{const}} = m_{D,W}^2 / m_{W,\infty}^2$.

### 4. Method 2: Full 5D Covariant AMY2 HTL Collision Tensor and $z$-Dependent Spectral Coupling

To capture finite-$g_w$ ($q \sim g_w T$ relative to $p_1 \sim T$), non-asymptotic kinematics, unexpanded Fermi–Dirac/Bose–Einstein blocking factors, and residual $\mathcal{O}(g_w)$ recoil beyond the strict soft sum rule, we also evaluate the full 5D Boltzmann integral (`Method 2`) replacing the constant-mass $W^\pm$ propagator denominators by the full complex covariant HTL kernels (`htl_denominators` and `htl_kernel_msu_phiavg` in `verify.py`, following `hep-ph/0302165` App. A):
- For fermionic and bosonic $s^2 + u^2$ channels: $\frac{1}{2}|D^R_{\mu\nu}(Q) V^\mu W^\nu|^2 + \frac{1}{2}t[(V_E^2+W_E^2)|G_E|^2 - (V_T^2+W_T^2)|G_T|^2] + \frac{1}{2}t^2(|G_E|^2 + 2|G_T|^2)$ with $V^\mu = (P_1+P_3)^\mu$ and $W^\nu = (P_2+P_4)^\nu$, while the chiral $s^2$ ($t_L b_L \to b_L t_L$) and $u^2$ ($t_L \bar t_L \to b_L \bar b_L$) kernels take half of this unpolarized $s^2+u^2$ expression plus the CP-even $\gamma_5 \times \gamma_5$ Dirac-trace splitting $\mp \frac{1}{2} t [A_E |G_T|^2 - A_{T0}\cos\phi\,\mathrm{Re}(G_E G_T^*)]$ (with $A_E = (1-x^2)(2p_1-\omega)(2p_2+\omega)$, $A_{T0} = 4p_1p_2\sin\theta_{1q}\sin\theta_{2q}$, $V_E^2 = (1-x^2)(2p_1-\omega)^2$, $W_E^2 = (1-x^2)(2p_2+\omega)^2$, $V_T^2 = 4p_1^2\sin^2\theta_{1q}$, $W_T^2 = 4p_2^2\sin^2\theta_{2q}$, verified directly against $4\times 4$ Dirac-matrix traces in `verify.py`); all channels are decomposed into Fourier harmonics $(M_0, M_1\cos\phi, M_2\cos^2\phi)$ and projected onto the $N=11$ `WallGo` Chebyshev momentum basis (`arXiv:2204.13120`, `arXiv:2411.04970`).
- We tabulate the UV-finite difference $\Delta C_W^{\mathrm{AMY2}}(r_W) = C_W^{\mathrm{HTL}}(r_W) - C_W^{\mathrm{const}}$ in the Cardinal momentum basis on 9 nodes $r_W \in [0, 1.35]$ and build a smooth cubic spline in $\ln(r_W^2 + (m_{\mathrm{mag}}/T)^2)$ so the $z$-dependent operator $C_{\mathrm{base}} + \Delta C_W(r_W(z))$ is injected at every spatial collocation node $\xi_\alpha$ of `Grid3Scales`.
- For Method 1 (AGZ), the purely local difference $\Delta\mathcal{C}_W^{\mathrm{AGZ}}(z) = \frac{g_w^2 p_1 T}{8\pi}[\mathcal{I}_{\mathrm{AGZ}}(z) - \mathcal{I}_{\mathrm{const}}]\,\mathcal{M}$ is added directly to the spatial-diagonal blocks of the Cardinal Boltzmann operator.
- The resulting coupled $(M-1) n_{\mathrm{sp}} (N-1)^2$ linear system (dimension $6900$ for `tb_EW` at $M=24, N=11$) is solved to relative residual $< 10^{-8}$ via matrix-free GMRES preconditioned by per-momentum $(n_{\mathrm{sp}}(M-1))\times(n_{\mathrm{sp}}(M-1))$ streaming-plus-local-isospin inversion, with fixed-point `Grid3Scales` updates inside `wall_pressure` ensuring history-independent convergence to $< 10^{-4}$ in $v_w$.

## Verification

All analytical identities, collision-tensor properties, benchmark reproductions, HTL+Higgs wall-velocity shifts, ablations, spectral convergence checks, and the standalone $\lambda_{hs} = 0.72\text{--}0.80$ stale-grid and `AUTO`-truncation diagnostics are verified by `verify.py` (Python 3 standard library, `numpy`, and `scipy` only; zero external files or network calls). Executed from `/tmp` in isolated strict zero-warning mode with thread environment variables unset (`cd /tmp && env -u OPENBLAS_NUM_THREADS -u OMP_NUM_THREADS -u MKL_NUM_THREADS -u VECLIB_MAXIMUM_THREADS -u NUMEXPR_NUM_THREADS python3 -I -B -W error <path-to>/verify.py`), it exited with status `0` in **~120–155 s** (under 3 min) and passed every assertion:

1. **Analytical HTL, Chiral Dirac Trace & AGZ Sum Rule (`Check 1`, 0.20 s)**:
   - Direct quadrature of $\Pi_T(x)$ and $\Pi_E(x)$ over $x \in (0, 1)$ matches the analytical AGZ sum rules $\mathcal{I}_T$ and $\mathcal{I}_E$ across $m_W/g_w \in \{0.1, 0.5, 1.0, 2.0\}$ with maximum absolute error $3.18 \times 10^{-11}$ (`assert < 1e-10`).
   - Algebraic AMY2 azimuthal identity $\frac{2}{\pi}(\rho_T - \rho_E)/x = m_{D,W}^2(1-x^2)(|G_E|^2 + \frac{1}{2}|G_T|^2)$ verified to relative error $1.90 \times 10^{-16}$ (`assert < 1e-14`).
   - Explicit $4\times 4$ chiral Dirac-matrix trace check for the covariant AMY2 HTL kernels (`s2_htl`, `u2_htl`, `s2u2_htl`, `msu_htl`) verified to relative error $4.00 \times 10^{-15}$ (`assert < 1e-13`) with strict positivity.
   - Constant-mass `WallGo` limits verified to machine precision: $\mathcal{I}_{\mathrm{const}} = 1.818182 = 20/11$ ($n_S=0$) and $2.000000$ ($n_S=1$).
   - Full 2D $(q_0, q)$ HTL spectral integral (`arXiv:1605.07720` Eq. (5.27)) at $p_1 = 3T$, $m_W/m_D = 0.5$ converges to $\ln 5 = 1.6094$ as $g_w \to 0$: $1.6074$ ($0.9987\times$) at $g_w = 0.05$, and $1.4845$ ($0.9224\times$) at physical $g_w = 0.6535$.
2. **Collision Tensor Structural, Symmetry, Weak-Coupling & Power-Law Checks (`Check 2`)**:
   - All 53 collision tensors and 4 AMY2 HTL spline tables built in parallel.
   - Chiral-splitting equivalence `(TopL 6 + TopR 6)` QCD vs 12-DOF `Top` QCD: relative norm difference $4.672 \times 10^{-16}$ (`assert < 1e-14`).
   - Elastic $t t \to t t$ zero-mode conservation residuals on $(1, p_z, p)$: $4.190 \times 10^{-3}$, $1.883 \times 10^{-2}$, $3.572 \times 10^{-2}$ (the $N=11$ Chebyshev projection floor).
   - Smooth-moment detailed-balance symmetry and positivity for `tb_EW`: relative asymmetry $8.476 \times 10^{-3}$ (`assert < 0.02`), minimum eigenvalue $1.279 \times 10^{-3} > 0$.
   - 5D AMY2 HTL weak-coupling convergence at $m_W/m_D = 0.5$ ($p_1 = 1.624 T$, AGZ $= \ln 5 = 1.60944$): $\mathcal{I}_{\mathrm{triplet}} = 1.57670$ ($0.9797\times$) at $g_w = 0.1$, $1.48739$ ($0.9242\times$) at $g_w = 0.3$, $1.32814$ ($0.8252\times$) at $g_w = 0.6535$; C-symmetry singlet decoupling verified to $|\mathcal{I}_{\mathrm{singlet}}/\mathcal{I}_{\mathrm{triplet}}| = 1.92\times 10^{-5}\text{--}1.01\times 10^{-4}$ (`assert < 1e-3`).
   - Infrared power-law scaling check ($g_w = 0.05, 0.10, 0.20$): normalized soft-$W^\pm$ rates scale as $1.0000 : 0.2474 : 0.0603$, giving fitted exponent $a = 2.026$ (asymptotic leading-power value $2.00$, matching `arXiv:2510.27691` Fig. 4 left $a = 1.98$).
3. **`BM:xSM2` Effective Potential & Hydrodynamics (`Check 3`, ~2.5 s)**:
   - On-shell xSM effective potential (`arXiv:2411.04970` Eqs. (6.1)–(6.3)) and hydrodynamics reproduce published $(\alpha_n, v_w^{\mathrm{LTE}})$ of `arXiv:2510.27691` Fig. 2 left across all five benchmark points to $< 2.1 \times 10^{-4}$ in $v_w^{\mathrm{LTE}}$ (`assert < 3e-4`), and reproduce the LTE runaway threshold between $\lambda_{hs} = 0.79$ ($v_w^{\mathrm{LTE}} = 0.652281$ vs published $0.652295$) and $\lambda_{hs} = 0.80$ ($1.000000$).
4. **Boltzmann GMRES PDE Residual, History Independence & $\lambda_{hs} = 0.72\text{--}0.80$ Stale-Grid Diagnostic (`Check 4 & Check 5–6`)**:
   - Matrix-free GMRES matches the Cardinal-basis PDE operator to relative residual $6.492 \times 10^{-9}$ (`assert < 1e-7`).
   - Fixed-point `Grid3Scales` update ensures history-independent `wall_pressure` at $v_w = 0.335$: $P_{\mathrm{cold}} = -55750.08$ vs $P_{\mathrm{warm}} = -55734.56$ (relative difference $2.78 \times 10^{-4}$, `assert < 1e-3`).
   - **`WallGo` `AUTO`-truncation check at $\lambda_{hs} = 0.72$ (`t_QCD`, $M=30, N=11$)**: Replicating `WallGo v1.1.1`'s Chebyshev spectral-tail slope rule (`boltzmann.py` lines 386–441, `polynomial.py` lines 1008–1017) on our converged $M=30$ solution ($v_w = 0.27315$) yields strictly negative log-slopes along all three axes ($\chi: -0.2340$, $p_z: -0.3415$, $p_\perp: -0.6702$), confirming `AUTO` does **not** trigger and does not alter $v_w$.
   - **Spatial continuum convergence at $\lambda_{hs} = 0.72$ (`t_QCD`, $N=11$, updated grid)**: $M=20 \to 0.27215$, $M=24 \to 0.27351$, $M=30 \to 0.27315$, $M=40 \to 0.27307$, $M=60 \to 0.27307$ (`|v_w(40) - v_w(60)| < 2e-4`), establishing $0.2731$ as the converged continuum wall velocity.
   - **Standalone reproduction of the `WallGo v1.1.1` stale-grid warm-start bug across all five `BM:xSM2` points**: Freezing `Grid3Scales` at entry to `wall_pressure` with `WallGo`'s linear endpoint interpolation (`equationOfMotion.py` lines 578, 909, and 1466) reproduces every published `t_QCD` point in `arXiv:2510.27691` Fig. 2 left to $0.0001\text{--}0.0011$ ($0.01\text{--}0.38\sigma$) and explains why the severe downward drop occurs specifically at $\lambda_{hs} = 0.72$:
     - $\lambda_{hs} = 0.72$: $T_+(v_J) = 119.77\text{ GeV}$, $T_-(v_J) = 115.69\text{ GeV} > T_c = 113.44\text{ GeV}$ ($+2.25\text{ GeV}$) inflates $L_{h,s}(v_J) T_n = [79.5, 69.9]$ (`t_QCD`), $[50.4, 44.2]$ (`t_EW`), and $[56.7, 49.8]$ (`tb_EW`), freezing `grid_wT = 38.59–41.89` and shifting the dense-node center to `grid_cT = -22.97 to -24.74` ($> 3$ physical wall widths into the broken phase!). At $M=30$: `t_QCD` drops $0.2731 \to 0.2281$ (published $0.2272 \pm 0.0041$; increasing only $M$ to $50$ on the same stale grid recovers $0.2721$), `t_EW` (`wgBug`) drops $0.3534 \to 0.3367$ (published $0.3305 \pm 0.0084$), and `tb_EW` (`wgBug`) drops $0.3361 \to 0.3070$ (published $0.2994 \pm 0.0069$).
     - $\lambda_{hs} = 0.74, 0.76$: $T_-(v_J) - T_c = +1.89, +1.18\text{ GeV}$ inflates `grid_wT = 37.83, 24.42` (`grid_cT = -21.40, -13.32`), producing mild $+0.004\text{--}0.005$ upward shifts in `t_QCD` ($0.2758 \to 0.2792$ vs published $0.2803 \pm 0.0029$; $0.2967 \to 0.3014$ vs published $0.3010 \pm 0.0093$).
     - $\lambda_{hs} = 0.78, 0.80$: $T_-(v_J) - T_c = -0.72, -5.02\text{ GeV} < 0$ keeps `grid_wT = 14.99, 8.81` (`grid_cT = -7.77, -4.25`) compact so $M=30$ agrees with the updated-grid continuum limit (`t_QCD`: $0.3711$ vs $0.3707$, published $0.3710 \pm 0.0114$; $0.5177$ vs $0.5177$, published $0.5169 \pm 0.0092$).
   - **Independent external cross-check with installed `WallGo v1.1.1`** (run in an isolated environment outside `verify.py` so `verify.py` stays stdlib+numpy+scipy only, using `arXiv:2510.27691` Eq. (2.2) asymptotic QCD propagator masses and `arXiv:2411.04970` Eqs. (6.1)–(6.3) on-shell xSM potential): stock `WallGo v1.1.1` ($M=30, N=11$) gives `t_QCD` $= 0.2290 \pm 0.0040$ (`AUTO`, `grid_wT = 41.83, grid_cT = -24.70`) vs $0.2281 \pm 0.0041$ (`NONE`), `0.2809 \pm 0.0028` ($\lambda_{hs}=0.74$), `0.3006 \pm 0.0092` ($0.76$), `0.3711 \pm 0.0112` ($0.78$), and `0.5178 \pm 0.0095` ($0.80$), along with `t_EW` $= 0.3374 \pm 0.0090$ and `tb_EW` $= 0.3077 \pm 0.0068$ at $\lambda_{hs} = 0.72$; stock `WallGo v1.1.1` at finer spatial grids recovers `t_QCD` $= 0.2722 \pm 0.0086$ ($M=50$) and $0.2743 \pm 0.0108$ ($M=70$) at $\lambda_{hs} = 0.72$; and fixing only the grid update inside `WallGo v1.1.1` at $M=30$ gives `t_QCD` $= 0.2731$, `t_EW` $= 0.3532$, and `tb_EW` $= 0.3361$ at $\lambda_{hs}=0.72$ (and `t_QCD` $= 0.2751, 0.2957, 0.3694, 0.5176$ for $\lambda_{hs}=0.74\text{--}0.80$), agreeing with our standalone $M=30$ solver ($0.27315, 0.3534, 0.3361$ at $\lambda_{hs}=0.72$) to $0.00003\text{--}0.0002$.
5. **Full `BM:xSM2` Scan, Ablations, Spectral Convergence & Headline Range Checks (`Check 5 & 6`, 138 solves in ~95–115 s)**:
   - All 138 wall-velocity solves pass assertions on benchmark reproduction (`wgBug` within $1\sigma$ of published Fig. 2 left for $\lambda_{hs} \in [0.74, 0.80]$; stale-grid `t_QCD` within $1\sigma$ across all five $\lambda_{hs} \in [0.72, 0.80]$), strict monotonicity in $c_M$, isospin-singlet screening ($|\Delta v_w^{tb}| < |\Delta v_w^{t}|$ for $\lambda_{hs} \ge 0.74$), Method 1 vs Method 2 agreement ($|\Delta v_w^{\mathrm{AMY2}} - \Delta v_w^{\mathrm{AGZ}}| < 0.0015$), ablation ordering, headline central range ($-1.52\%$ to $+0.01\%$), and sign reversal across $c_M \in [0.25, 1.0]$ at $\lambda_{hs} \in \{0.72, 0.74\}$ vs strictly negative shifts at $\lambda_{hs} \in \{0.76, 0.78, 0.80\}$.
   - Spectral convergence at $\lambda_{hs} = 0.74$, `tb_EW`, $c_M = 0.5$:
     - $(M=20, N=11)$: $v_w^{\mathrm{base}} = 0.33723$, $\Delta v_w^{\mathrm{AGZ}} = -0.00206$, $\Delta v_w^{\mathrm{AMY2}} = -0.00148$.
     - $(M=24, N=11)$: $v_w^{\mathrm{base}} = 0.33920$, $\Delta v_w^{\mathrm{AGZ}} = -0.00204$, $\Delta v_w^{\mathrm{AMY2}} = -0.00146$.
     - $(M=30, N=11)$: $v_w^{\mathrm{base}} = 0.33853$, $\Delta v_w^{\mathrm{AGZ}} = -0.00202$, $\Delta v_w^{\mathrm{AMY2}} = -0.00144$.
     - $(M=24, N=9)$: $v_w^{\mathrm{base}} = 0.34196$, $\Delta v_w^{\mathrm{AGZ}} = -0.00205$.
     - Discretization uncertainty on $\Delta v_w$ across $M \in \{20, 24, 30\}$ and $N \in \{9, 11\}$ is $\le 2 \times 10^{-5}$ (`assert < 1e-4`).

## Sources

1. J. van de Vis, P. Schicho, L. Niemi, B. Laurent, J. Hirvonen, O. Gould, *WallGo investigates: Theoretical uncertainties in the bubble wall velocity*, JHEP **04** (2026) 041, `arXiv:2510.27691` ([https://arxiv.org/abs/2510.27691](https://arxiv.org/abs/2510.27691)); accompanying Zenodo dataset `doi:10.5281/zenodo.16761243` ([https://doi.org/10.5281/zenodo.16761243](https://doi.org/10.5281/zenodo.16761243)).
2. C. Branchina, S. De Curtis, L. Delle Rose, A. Notari, G. Panico, M. Starbuck, *Thermal Masses and Bubble-Wall Friction in Cosmological Phase Transitions*, `arXiv:2607.14867` ([https://arxiv.org/abs/2607.14867](https://arxiv.org/abs/2607.14867)).
3. A. Ekstedt, O. Gould, J. Hirvonen, B. Laurent, L. Niemi, P. Schicho, J. van de Vis, *How fast does the WallGo? A package for computing wall velocities in first-order phase transitions*, JHEP **04** (2025) 101, `arXiv:2411.04970` ([https://arxiv.org/abs/2411.04970](https://arxiv.org/abs/2411.04970)); public repositories `WallGo v1.1.1` ([https://github.com/Wall-Go/WallGo](https://github.com/Wall-Go/WallGo)), `WallGoMatrix v1.1.0` ([https://github.com/Wall-Go/WallGoMatrix](https://github.com/Wall-Go/WallGoMatrix)), and `WallGoCollision v1.1.0` ([https://github.com/Wall-Go/WallGoCollision](https://github.com/Wall-Go/WallGoCollision)).
4. B. Laurent, J. M. Cline, *First principles determination of bubble wall velocity*, Phys. Rev. D **106** (2022) 023501, `arXiv:2204.13120` ([https://arxiv.org/abs/2204.13120](https://arxiv.org/abs/2204.13120)), `doi:10.1103/PhysRevD.106.023501`.
5. J. Ghiglieri, M. Laine, *Neutrino dynamics below the electroweak crossover*, JCAP **07** (2016) 015, `arXiv:1605.07720` ([https://arxiv.org/abs/1605.07720](https://arxiv.org/abs/1605.07720)), `doi:10.1088/1475-7516/2016/07/015`.
6. S. Biondini, M. Eriksson, M. Laine, *Computing singlet scalar freeze-out with plasmon and plasmino states*, JHEP **08** (2025) 197, `arXiv:2505.05206` ([https://arxiv.org/abs/2505.05206](https://arxiv.org/abs/2505.05206)), `doi:10.1007/JHEP08(2025)197`.
7. P. Aurenche, F. Gelis, H. Zaraket, *A simple sum rule for the thermal gluon spectral function and applications*, JHEP **05** (2002) 043, `hep-ph/0204146` ([https://arxiv.org/abs/hep-ph/0204146](https://arxiv.org/abs/hep-ph/0204146)).
8. P. B. Arnold, G. D. Moore, L. G. Yaffe, *Transport coefficients in high temperature gauge theories. 1. Leading log results*, JHEP **11** (2000) 001, `hep-ph/0010177` ([https://arxiv.org/abs/hep-ph/0010177](https://arxiv.org/abs/hep-ph/0010177)), and *Transport coefficients in high temperature gauge theories. 2. Beyond leading log*, JHEP **05** (2003) 051, `hep-ph/0302165` ([https://arxiv.org/abs/hep-ph/0302165](https://arxiv.org/abs/hep-ph/0302165)).

## Comparison with known results

1. **Contrast with the `collisionMultiplier` uncertainty estimate of `arXiv:2510.27691` (Sec. 3.3, Fig. 5 left & Table 3)**:
   In `arXiv:2510.27691`, the impact of missing HTL and background-field screening in power-enhanced channels was proxied by rescaling the *entire* collision operator (including all QCD processes) by a constant `collisionMultiplier` $\in [10^{-1/2}, 10^{1/2}]$ (shown on `BM:xSM1` top-only QCD in Fig. 5 left), yielding a $90\%$ median wall-velocity uncertainty in the xSM (`Table 3`). Our direct calculation of the broken-phase HTL + Higgs-mass soft-$W^\pm$ operator in `BM:xSM2` shows that the leading-order shift $\Delta v_w / v_w$ from the power-enhanced channels alone is far smaller—**$-1.52\%$ to $+0.01\%$** centrally at $c_M = 0.5$ (`-1.11%` to `-0.08%` for `tb_EW`; `-1.52%` to `+0.01%` for `t_EW`, with `+0.01%` at `t_EW` AMY2, $\lambda_{hs} = 0.72$), where **the sign of the shift at the weaker transitions ($\lambda_{hs} = 0.72, 0.74$) depends on the chosen magnetic screening scale $c_M$** (spanning $[-2.18\%, +0.54\%]$ for `tb_EW` and $[-3.63\%, +1.26\%]$ for `t_EW` across $c_M \in [0.25, 1.0]$)—for three quantitative reasons:
   - The electroweak sector as a whole raises $v_w$ over `t_QCD` by $+8\%$ to $+24\%$ for `tb_EW` ($+9\%$ to $+31\%$ for `t_EW`) across `BM:xSM2`, bounding the leverage of soft-$W^\pm$ rates when QCD collisions are held fixed.
   - Treating $b_L$ out of equilibrium (`tb_EW`) screens the soft-$W^\pm$ sensitivity by $\sim 1.3\text{--}1.6\times$ (for $\lambda_{hs} \ge 0.74$) because the leading-power operator decouples identically from the isospin-singlet mode $\chi^{t_L} + \chi^{b_L}$.
   - Across the physical wall profile, symmetric-phase HTL magnetic enhancement ($+2.5\%$ to $+6.4\%$ alone) and broken-phase Higgs-mass suppression ($-2.2\%$ to $-3.7\%$ alone) act with opposite signs and substantially cancel.
2. **Comparison with `arXiv:2607.14867` (Branchina et al., 2026)**:
   Branchina et al. retained constant symmetric-phase propagator regulators (`Eq. (2.16)`) and omitted the $t_L b_L$ power-enhanced channels (`Table 1`), reporting shifts exclusively from constant symmetric-phase external thermal masses (`Eq. (2.28)`) in the equilibrium distributions. Our calculation is directly complementary: holding external collision kinematics massless as in `arXiv:2510.27691`, we supply the missing momentum-dependent HTL self-energies and field-dependent propagator masses $m_W(z)$ in the power-enhanced weak channels.
3. **Relation to broken-phase neutrino and freeze-out HTL literature (`arXiv:1605.07720`, `arXiv:2505.05206`)**:
   Our analytical broken-phase soft-$W^\pm$ operator is an application and extension of the broken-phase soft $2\to 2$ gauge-exchange rate derived by Ghiglieri and Laine (`arXiv:1605.07720`, Eqs. (3.17), (5.32), and (5.33); with Debye masses in Eq. (3.4), full 2D integral in Eq. (5.27), and HTL spectral functions in App. B Eqs. (B.4)–(B.7)) together with the gauge-invariant transverse/electric broken-phase $W^\pm$ propagator decomposition of Biondini, Eriksson, and Laine (`arXiv:2505.05206`, Eqs. (3.9)–(3.18)). Specifically, we apply Ghiglieri and Laine's broken-phase rate $\frac{g_w^2 p_1 T}{8\pi}\ln(1 + m_{D,W}^2 / m_W^2(z))$ to the $(t_L, b_L)$ bubble-wall weak-isospin collision matrix, extend it smoothly across $h(z) \to 0$ by retaining separate transverse ($\mathcal{I}_T$) and electric ($\mathcal{I}_E$) AGZ sum-rule pieces (`hep-ph/0204146` Sec. 2, Eq. (17)) regularized by $m_{\mathrm{mag}} = c_M g_w^2 T$, and verify it numerically via full 5D covariant AMY2 HTL kinetic integrals (`hep-ph/0302165` App. A).
4. **Reproducibility findings in the published `WallGo` ecosystem**:
   - **`WallGo v1.1.1` stale-grid warm-start bug explaining the $\lambda_{hs} = 0.72$ mismatch (retracting our earlier `AUTO`-truncation claim)**: Our previous submission erroneously attributed the discrepancy at $\lambda_{hs} = 0.72$ (`t_QCD` $0.2735$ vs published $0.2272 \pm 0.0041$) to `WallGo`'s `truncationOption=AUTO`. We withdraw that claim: `AUTO` never triggers on the properly updated $M=30$ grid (all three Chebyshev tail slopes are strictly negative), and running `WallGo v1.1.1` directly confirms `AUTO` ($0.2290 \pm 0.0040$) and `NONE` ($0.2281 \pm 0.0041$) differ by only $+0.0009$. Instead, both direct `WallGo v1.1.1` runs and our standalone 5-point reproduction in `verify.py` demonstrate that the mismatch comes from `EOM.solveWall()` (`equationOfMotion.py` line 578) linearly interpolating wall widths from $v_{\max} = v_J$ into `EOM.wallPressure()`, which calls `_updateGrid()` only once at entry (line 909) and never updates `Grid3Scales` during its fixed-point iterations. At $\lambda_{hs} = 0.72$, shock heating pushes $T_+, T_- > T_c$ ($T_- - T_c = +2.25\text{ GeV}$), inflating $L_{h,s}(v_J) T_n \approx 50\text{--}80$, freezing `grid_wT ~ 39–42` ($\sim 6\text{--}8\times$ wider than the physical wall), and shifting the grid center to `grid_cT ~ -23 to -25` (`equationOfMotion.py` line 1466). At $M=30$, this pulls `t_QCD`, `t_EW`, and `tb_EW` down to $0.2281$, $0.3367$, and $0.3070$ in standalone `verify.py` ($0.2290$, $0.3374$, and $0.3077$ in stock `WallGo v1.1.1`), while milder $T_- > T_c$ at $\lambda_{hs}=0.74, 0.76$ produces small $+0.004\text{--}0.005$ shifts in `t_QCD` (matching published $0.2803$ and $0.3010$) and $T_- < T_c$ at $\lambda_{hs}=0.78, 0.80$ leaves the grid compact and unaffected. Increasing $M$ to $50\text{--}70$ in stock `WallGo v1.1.1` or updating the grid at $M=30$ restores full agreement at $\lambda_{hs} = 0.72$ ($0.2731$, $0.3532$, $0.3361$ vs our $M=30$ values $0.27315$, $0.3534$, $0.3361$).
   - **`WallGoMatrix v1.1.0` C-symmetry bug**: Our `wgBug` baseline reproduces the published `arXiv:2510.27691` Fig. 2 left `t_EW` and `tb_EW` curves to $0.02\text{--}0.62\sigma$ for $\lambda_{hs} \in [0.74, 0.80]$, whereas restoring C-symmetry increases $v_w^{\mathrm{const}}$ by $+0.0021\text{--}0.0058$ (`t_EW`) and $+0.0014\text{--}0.0032$ (`tb_EW`).
   - **Zenodo `xSMBM2.csv` column-label discrepancy**: In `doi:10.5281/zenodo.16761243`, the column labeled `Tn` in `xSMBM2.csv` ($116.55\text{--}97.04\text{ GeV}$) actually stores $T_c$ rather than $T_n$; inverting the published $\alpha_n$ of `Fig2Left_xSM_BM1_OutofEq.csv` recovers the true nucleation temperatures ($T_n = 108.92\text{--}84.92\text{ GeV}$ for $\lambda_{hs} = 0.72\text{--}0.80$), upon which the independent published `vwLTE` column matches to $< 2.1 \times 10^{-4}$ across all points.
5. **Earlier Physics Commons submissions & scope of new contributions**: Search of `OpenRSI-Foundation/physics-commons` for `PC-6483` / `PC-006483` found only the earlier revision of this submission (`#12969`). Relative to the published literature, the analytical broken-phase HTL sum-rule rate itself builds directly upon Ghiglieri and Laine (`arXiv:1605.07720` Eqs. (3.17), (5.32), (5.33)), AGZ (`hep-ph/0204146` Sec. 2, Eq. (17)), AMY2 (`hep-ph/0302165` App. A), and Biondini, Eriksson, and Laine (`arXiv:2505.05206` Eqs. (3.9)–(3.18)), and the xSM potential, hydrodynamics, and spectral Boltzmann formulation follow `arXiv:2204.13120` and `arXiv:2411.04970`. What is new in this work is: (i) the application of the broken-phase soft-$W^\pm$ HTL rate to the $(t_L, b_L)$ bubble-wall collision matrix with C-symmetry cancellation of the leading-power nonlocal recoil and smooth extension across $h(z) \to 0$ via separate $\mathcal{I}_T + \mathcal{I}_E$ with $m_{\mathrm{mag}} = c_M g_w^2 T$; (ii) the 5D covariant AMY2 HTL kinetic verification across the wall; (iii) the coupled `BM:xSM2` bubble-wall velocity shift quantification ($\Delta v_w / v_w \in [-1.52\%, +0.01\%]$ centrally, with $c_M$-dependent sign at $\lambda_{hs} = 0.72, 0.74$) and mechanism ablations; and (iv) the identification and reproduction of the `WallGoMatrix v1.1.0` C-symmetry bug and the `WallGo v1.1.1` stale-grid warm-start bug across `BM:xSM2`.
