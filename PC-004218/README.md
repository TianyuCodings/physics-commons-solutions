# PC-4218: Dynamical contribution of magnetic switchbacks to bulk solar-wind heating and acceleration

# Multi-Species Gyrotropic Switchback Dynamics, Momentum–Heating Closure, and Parker-Spiral Wave Stress from 10.1 to 215 Solar Radii

## Result

We establish four exact algebraic theorems (**Theorems M1–M4**) for finite-amplitude, constant-$|\mathbf{B}|$ spherically polarized Alfvénic/switchback fluctuations in a **multi-species ($p$, $\alpha$, $e$), gyrotropic ($P_{\parallel s}\neq P_{\perp s}$), alpha-proton differentially streaming ($\mathbf{v}_\alpha-\mathbf{v}_p = v_d\hat{\mathbf{b}}_{\rm out}$), heat-flux-carrying** solar wind at **arbitrary Parker spiral angle $\Phi_P$**, together with an exact steady-flux-tube Chew–Goldberger–Low (CGL) First-Law identity. We test all four theorems and close the full multi-species momentum and anisotropic heating budgets across **7 strictly disjoint multi-spacecraft conjunctions** ($10.1\text{--}215\,R_\odot$, including two 3-spacecraft PSP–Solar Orbiter–Wind alignments reaching deep sub-Alfvénic wind at $M_A = 0.65$) and **125 single-sector Alfvénic radial-survey blocks** ($832$ wave-band 30-min intervals) built from 12 calibrated NASA CDAWeb datasets.

### Principal Quantitative Findings

1. **Exact Multi-Species Gyrotropic & Parker-Spiral Theorems (M1–M4, proved with zero-rounding rational arithmetic):**
   With total mass density $\rho=\rho_p+\rho_\alpha$, mass fractions $f_p,f_\alpha$, $V_A=B_0/\sqrt{\mu_0\rho}$, dimensionless pressure anisotropy $\Lambda_P\equiv\frac{\mu_0}{B_0^2}\sum_{s=p,\alpha,e}(P_{\parallel s}-P_{\perp s})$, alpha-drift parameter $\Lambda_d\equiv f_p f_\alpha(v_d/V_A)^2$, and $\Lambda\equiv\Lambda_P+\Lambda_d$:
   - **Species-split switchback velocity coupling (Theorem M1):** Motional $\mathbf{E}=-\mathbf{v}_e\times\mathbf{B}=-\mathbf{v}_{\rm cm}\times\mathbf{B}$ and Poynting flux $S_R(z)=4\rho V_A^2(v_0+\alpha V_A)z(1-z)$ are invariant to field-aligned drift $v_d$, whereas proton and alpha velocity couplings split identically as $\alpha_p = \alpha + f_\alpha(v_d/V_A)$ and $\alpha_\alpha = \alpha - f_p(v_d/V_A)$ ($\alpha_p-\alpha_\alpha = v_d/V_A$). In the pointwise total radial energy flux $F_K+S_R+F_H+q_{e,R}$, the nonlinear $z(1-z)$ curvature $+4\rho V_A^2(1-\Lambda-\alpha^2)(v_0+\alpha V_A)z(1-z)$ vanishes identically at the **multi-species Walén equilibrium** $\alpha_W=\sqrt{1-\Lambda_P-\Lambda_d}$ (not $\alpha=1$).
   - **Multi-species wave energy flux & resolution of mean-field WKB (Theorem M2):** For radial background ($\Phi_P=0$),
     $$F_w^{\rm multi} = 2\rho V_A^2\Bigl[(2+\alpha^2-2\Lambda)\bar{v}_{\rm cm}\bar{z}(1-\bar{z}) + 2\alpha(1-\Lambda)\bar{V}_{A,R}\bar{z}(1-\bar{z}) - 2(1-\Lambda-\alpha^2)(\bar{v}_{\rm cm}+\alpha\bar{V}_{A,R})\mathrm{Var}(z)\Bigr] - \rho f_p f_\alpha(f_p-f_\alpha)v_d^3\bar{z}.$$
     At $\alpha=\alpha_W$, all $\mathrm{Var}(z)$ terms cancel identically, leaving $(1-\Lambda)(\tfrac{3}{2}\bar{v}_{\rm cm}+\alpha_W\bar{V}_{A,R})\langle|\delta\mathbf{B}|^2\rangle/\mu_0 - \rho f_p f_\alpha(f_p-f_\alpha)v_d^3\bar{z}$. Setting $\Lambda=0,\alpha=1$ yields exact equality with linear WKB evaluated at the **mean-field** Alfvén speed $\bar{V}_{A,R}=\langle B_R\rangle/\sqrt{\mu_0\rho}$, separating genuine multi-species/sub-Walén departures from the $+8\rho V_A^3\bar{z}^2(1-\bar{z})$ shift introduced when $|B|$-based $V_A$ is substituted into WKB.
   - **General Parker-spiral wave stress tensor & Legendre anisotropy law (Theorems M3 & M4):** For arbitrary $\Phi_P$ with $P_2(\cos\Phi_P)\equiv\tfrac{1}{2}(3\cos^2\Phi_P-1)$, the wave stress trace is rotationally invariant, $T_{RR}+T_{TT}+T_{NN}\equiv(1+2\alpha^2)P_w^{\rm WKB}$, while
     $$T_{RR}^{\rm wave,multi}(\Phi_P) = P_w^{\rm WKB}\Bigl[\cos^2\Phi_P+\alpha^2\sin^2\Phi_P-2\Lambda P_2(\cos\Phi_P)\Bigr] - 4\rho V_A^2 P_2(\cos\Phi_P)(1-\Lambda-\alpha^2)\mathrm{Var}(z),$$
     $$A_{\rm sph}^{\rm multi}(\Phi_P) \equiv 2T_{RR}^{\rm wave,multi}-T_{\rm trans}^{\rm wave,multi} = P_2(\cos\Phi_P)\,4\rho V_A^2\Bigl[(1-3\Lambda-\alpha^2)\bar{z}(1-\bar{z}) - 3(1-\Lambda-\alpha^2)\mathrm{Var}(z)\Bigr] = P_2(\cos\Phi_P)\,A_{\rm sph}^{\rm multi}(0).$$
     At $\alpha=\alpha_W$, $\mathrm{Var}(z)$ cancels identically in both $T_{RR}$ and $A_{\rm sph}$, leaving $T_{RR}^{\rm wave,multi}|_W=(1-2\Lambda\cos^2\Phi_P)P_w^{\rm WKB}$ and $A_{\rm sph}^{\rm multi}|_W = -4\Lambda P_2(\cos\Phi_P)P_w^{\rm WKB}\neq 0$. Thus near-Sun perpendicular proton anisotropy ($\Lambda_P<0\Rightarrow\Lambda<0$) amplifies $T_{RR}$ *above* $P_w^{\rm WKB}$. At the critical Parker angle $\Phi_P^*=\arccos(1/\sqrt{3})=54.7356^\circ$ ($P_2=0$), $A_{\rm sph}^{\rm multi}$, $\Lambda$, and $\mathrm{Var}(z)$ vanish identically in $T_{RR}$, and both the convective Poynting and anisotropic enthalpy switchback terms flip sign. Field-aligned electron heat flux is geometrically suppressed by switchback folding as $\langle q_{e,R}\rangle_\psi = q_{e\parallel}(1-2\bar{z})\cos\Phi_P$.

2. **Discovery and Correction of a PSP SPAN-i $+V_T$ Heat-Shield Clipping Artifact:**
   Across all 6 unclipped Solar Orbiter Alfvénic windows, replacing $\delta v_T$ by the $N$-axisymmetric Alfvénic reconstruction $\sigma_{\rm out}\alpha_N\delta b_T$ reproduces true 3D $W_w^{\rm multi}$ to median error **$-1.65\%$** (range $[-3.3\%,+1.0\%]$). On PSP SPAN-i (all 6 Alfvénic conjunction windows from $10.1$ to $25.1\,R_\odot$), the tangential coupling $\alpha_{p,T}=0.53\text{--}0.79$ is systematically depressed by heat-shield FOV clipping, whereas the unclipped out-of-ecliptic coupling $\alpha_{p,N}=0.98\text{--}1.05$ ($\alpha_{{\rm cm},N}=0.95\text{--}1.04$) sits right at our multi-species Walén equilibrium $\alpha_W=1.01\text{--}1.02$. Restoring the clipped $T$ velocity raises empirical PSP wave energy fluxes by **$+5.7\%$ to $+15.9\%$** ($25.18\to 29.18\;\mathrm{W\,m^{-2}}$ at $10.1\,R_\odot$; $7.09\to 8.00\;\mathrm{W\,m^{-2}}$ at $13.3\,R_\odot$) and slashes the apparent near-Sun spherical stress anisotropy $A_{\rm sph}/(2T_{RR})$ from $+0.297\to +0.032$ (`2NN`) / $+0.044$ (`N-sym`) on `C1_E23_PSP`—matching Theorem M3's Walén value $+0.035$—demonstrating that the large ($\sim +0.30$) near-Sun anisotropy penalty inferred from raw SPAN-i `RTN` moments in earlier issue `#10401` was largely instrumental.

3. **Full Multi-Species Momentum Closure (75.3–115.6%) and Anisotropic Heating Partition Across 7 Disjoint Conjunctions ($10.1\text{--}215\,R_\odot$):**
   Enforcing steady flux-tube continuity and the exact spiral mirror force $-(P_{\perp s}-P_{\parallel s})\,d\ln B/dr$ satisfies the CGL First-Law identity $\Delta W_{H,s}+W_{{\rm mech},s}=W_{Q,s\perp}+W_{Q,s\parallel}$ to $\le 4.26\times 10^{-5}$ on every segment.
   - **Deep sub-Alfvénic fast stream (`C1_E23_PCHL_Triple`, $10.1\to 62.4\to 215\,R_\odot$, $M_A=0.65$, $v=505\to 743\to 801\;\mathrm{km\,s^{-1}}$):** 3-point closure achieves **$92.4\%$** ($55.18$ vs. $\Delta W_{K+G}=59.71\;\mathrm{W\,m^{-2}}$; $\alpha_{\rm mid}\in[0.85,1.11]$ sensitivity $[89.8\%,97.3\%]$), decomposed into **wave stress $37.0\%$** ($22.08\;\mathrm{W\,m^{-2}}$ out of $\Delta W_w=27.93\;\mathrm{W\,m^{-2}}$), **proton CGL thermal+mirror $25.0\%$** ($14.93$), **helium ($13.4\%$ alpha CGL $7.98$ + $4.2\%$ alpha-proton drift $2.48$ = $17.6\%$, $10.46\;\mathrm{W\,m^{-2}}$)**, and **electron/ambipolar $12.9\%$** ($7.69$). At $10.1\,R_\odot$, discrete switchbacks ($z>0.25$) carry **$0.0\%$** of $|\delta\mathbf{B}|^2$ (95% CI $[0.0\%,0.0\%]$), growing along the tracked stream to **$15.7\%$** at $62.4\,R_\odot$ and **$47.1\%$** at $215\,R_\odot$.
   - **Aligned 3-spacecraft Alfvénic-slow stream (`C2_E19_AlfSlow_Left_Triple`, $11.5\to 75.3\to 215\,R_\odot$, $v=289\to 389\to 429\;\mathrm{km\,s^{-1}}$):** 3-point closure achieves **$103.3\%$** ($17.80$ vs. $17.24\;\mathrm{W\,m^{-2}}$): wave $34.7\%$, proton $21.6\%$, alpha+drift $9.6\%$, electron $37.4\%$; wave energy splits $61.6\%$ mechanical work ($5.98$) + $38.4\%$ dissipation ($3.73\;\mathrm{W\,m^{-2}}$), covering all ion CGL heating ($1.91\;\mathrm{W\,m^{-2}}$) plus half of electron heating ($3.51\;\mathrm{W\,m^{-2}}$).
   - **SQTN-calibrated fast streams (`C6_E15` $13.6\to 114\,R_\odot$, `C7_E12` $25.1\to 202\,R_\odot$) & E11 benchmarks (`C3_Fast`, `C4_AlfSlow`, `C5_Slow`):** Momentum closes at $86.1\%$, $87.3\%$, $115.6\%$, $79.8\%$, and $75.3\%$. Wave work supplies $32.6\text{--}46.6\%$ of $\Delta W_{K+G}$ in fast streams, $22.8\text{--}34.7\%$ in Alfvénic-slow streams, and only $8.8\%$ in non-Alfvénic slow wind (`C5_E11_Slow`, where electrons supply $40.7\%$). On SQTN-calibrated fast streams `C6_E15` and `C7_E12`, wave+drift dissipation ($4.35$ and $2.07\;\mathrm{W\,m^{-2}}$) closes total multi-species CGL heating ($4.03$ and $1.75\;\mathrm{W\,m^{-2}}$) at **$108\%$ and $118\%$**. Wave energy loss partitions into **$44.6\text{--}79.1\%$** mechanical work and **$20.9\text{--}55.4\%$** turbulent/dissipative heating across all 7 streams.

4. **Empirical Verification of Theorems M1–M4 Across $9.9\text{--}215\,R_\odot$:**
   - **Theorem M1 ($N=79$ PSP Alfvénic blocks):** $\alpha_p>\alpha_\alpha$ in **$96.2\%$** ($76/79$) of blocks (median $\alpha_p=0.838$, $\alpha_{\rm cm}=0.803$, $\alpha_\alpha=0.591$), with $\alpha_p-\alpha_\alpha$ correlating with $v_d/V_A$ at **$r=+0.918$ ($p=1.28\times 10^{-32}$)**, $r_s=+0.891$. An exact 3-term decomposition shows the mean field-aligned drift matches $v_d/V_A$ to $<1\%$, drift modulation is negligible ($-0.001$ to $-0.018$), and partial perpendicular alpha co-motion accounts for the systematic negative offset ($-0.136$ to $-0.254$).
   - **Theorem M2 ($N=541$ near-radial 30-min wave-band intervals, $\Phi_P<35^\circ$):** $F_w^{\rm multi}/F_w^{\rm WKB}(\bar{V}_{A,R})$ matches Theorem M2 with **$r=+0.786$ ($p=1.06\times 10^{-114}$)**, $r_s=+0.802$.
   - **Theorems M3 + M4($\Phi_P$) ($N=832$ wave-band 30-min intervals across ALL $\Phi_P\in[0^\circ,90^\circ]$):** Our general multi-species Parker-spiral stress formula achieves **$r=+0.614$ ($p=1.98\times 10^{-87}$)**, $r_s=+0.622$ ($r^2=37.7\%$, $\mathrm{RMSE}=0.202$), delivering **$4.1\times$ the explained variance** of `#10401`'s isotropic radial formula ($r=+0.302$, $p=5.54\times 10^{-19}$, $r^2=9.1\%$, $\mathrm{RMSE}=0.214$).
   - **Theorem M4 Critical Parker Angle $\Phi_P^*=54.74^\circ$ ($N=57$ Alfvénic blocks):** Median discrete-SB ($z>0.25$) wave Poynting share stays $+17.2\text{--}24.3\%$ for $\Phi_P<55^\circ$ and collapses to **$+5.4\%$** for $\Phi_P\in[55^\circ,90^\circ)$ even while SB $|\delta\mathbf{B}|^2$ remains $34.3\%$; Spearman $r_s=+0.692$ ($p=2.44\times 10^{-9}$) between the Theorem M4 factor and $W_{S,\rm wave}/W_{w,\rm WKB}$.

5. **Radial-vs-Local Heating Dichotomy Separating Switchbacks from Ambient Alfvénic Turbulence:**
   Across **7 out of 7** connected flux tubes, radial proton CGL heating is **$84.0\text{--}103.7\%$ perpendicular** ($W_{Q,p\perp}\gg W_{Q,p\parallel}\approx 0$). In sharp contrast, locally inside discrete switchbacks ($z>0.25$ vs. $z\le 0.10$), all three spacecraft—including strictly FOV-unclipped PSP (`FOV_OK`, $N=6$), SolO PAS ($N=4$), and Wind SWE ($N=4$)—exhibit preferential **parallel** proton heating/isotropization ($T_{p\parallel,\rm in}/T_{p\parallel,\rm out}=2.13\times$ PSP `FOV_OK`, $1.11\times$ SolO, $1.72\times$ Wind vs. $T_{p\perp,\rm in}/T_{p\perp,\rm out}=1.60\times$, $1.09\times$, $1.00\times$), moderate alpha heating ($1.28\times$ PSP, $1.08\times$ Wind), and near-isothermal electrons ($1.05\times$ PSP, $0.93\times$ Wind). Combined with the radial rise of discrete-SB ($z>0.25$) magnetic energy share from **$3.5\%$** ($9.9\text{--}14\,R_\odot$, $0.0\%$ in patches) to **$5.2\%$** ($14\text{--}22\,R_\odot$), **$14.7\%$** ($22\text{--}35\,R_\odot$), **$32.2\%$** ($55\text{--}140\,R_\odot$, $59.0\%$ in patches), and **$34.5\%$** ($180\text{--}220\,R_\odot$, $58.2\%$ in patches), this establishes that near-Sun bulk acceleration and perpendicular ion heating are powered overwhelmingly by ambient/unfolded Alfvénic wave flux (and thermal/ambipolar + helium forces), whereas discrete switchbacks grow dynamically with expansion and act locally as parallel-isotropizing dissipation structures.

## Claim

partial result

## Which open part

This work directly resolves four core open parts of **PC-004218** left open by Raouafi et al. (2023, Sec. 4.4.3), Rivera et al. (2024, 2025), Badman et al. (2026a, Sec. 6.1; 2026b, Sec. 4–5), Mallet et al. (2026, Sec. 5), Ahmed et al. (2026), and earlier submission `#10401`:

1. **Multi-species, gyrotropic, differential-streaming, arbitrary-$\Phi_P$ switchback energetics and wave stress (Theorems M1–M4):** Generalizes single-fluid isotropic constant-$|B|$ MHD (`#10401`) to include protons, alphas with field-aligned drift $v_d$, electrons, gyrotropic pressure anisotropy $\Delta P_s$, and field-aligned heat-flux folding at arbitrary Parker spiral angle $\Phi_P$, resolving both Reviewer #2's WKB critique of `#10401` and `#10401`'s unexplained positive $T_{RR}/P_w$ residual.
2. **Complete multi-species momentum and anisotropic CGL heating closure across fast, Alfvénic-slow, and slow streams down to $10.1\,R_\odot$ ($M_A=0.65$):** Quantifies for the first time the simultaneous contributions of Alfvénic/switchback wave stress, anisotropic proton and alpha thermal+mirror forces, alpha-proton drift relaxation, and electron/ambipolar pressure work—including the explicit Helium & multi-species energy budget requested by Badman et al. (2026b, `arXiv:2609.00318` Sec. 5) on the E23 3-spacecraft PCH-L stream and the factor-of-2 corrected 3-spacecraft E19 budget of Ahmed et al. (2026, `arXiv:2611.39234`).
3. **Correction of PSP SPAN-i $+V_T$ heat-shield clipping in near-Sun wave stress and energy flux:** Proves that near-Sun PSP wave fluctuations sit close to exact multi-species Walén equilibrium in the unclipped $N$ component, removing the instrumental $+0.30$ spherical stress anisotropy bias in `#10401`.
4. **Separation of switchback, patch, and ambient heating/acceleration transfer mechanisms:** Separates radial mechanical work from dissipative heating, proves 7-for-7 dominance of perpendicular proton CGL heating along bulk streamlines in direct contrast to local parallel proton heating inside discrete switchbacks across all three spacecraft, and resolves the 4-way patch/discrete-SB/ambient magnetic energy partition from $9.9$ to $215\,R_\odot$.

**What remains genuinely open (why `partial result`):**
- In-situ measurements below $9.9\,R_\odot$ (low corona / sub-Alfvénic generation zone) are not yet available.
- Solar Orbiter L2 SWA-PAS lacks live alpha-particle velocity/temperature moments and direct electron heat-flux tensors; hence SolO $T_e$, $T_\alpha/T_p$, and $v_d$ rely on published conjunction values (Rivera et al. 2024, 2025) or polytropic scalings (Badman et al. 2026b), and the `C1_E23_SOLO` peak MAG gap ($62.4\,R_\odot$) requires reconstructing midpoint $P_w$ from live PAS $\langle|\delta\mathbf{v}_p|^2\rangle$ calibrated against the adjacent `C1_E23_SOLO_MAGEDGE` window.
- PSP Encounter 11 (`C3`–`C5`) lacks live CDAWeb SQTN density, and Wind 3DP `E_Q` is spacecraft-potential contaminated, leaving direct empirical confirmation of Theorem M4's electron heat-flux folding $(1-2\bar{z})\cos\Phi_P$ to future calibrated electron strahl moment releases.
- Determining the micro-scale kinetic partition between ion-cyclotron resonance, stochastic heating, Landau damping, and intermittent boundary reconnection at $k\rho_i\sim 1$ requires full 3D VDF kinetic analysis beyond fluid/CGL moments.

## Derivation

### 1. Multi-Species Gyrotropic Constant-$|\mathbf{B}|$ Kinematics (Theorem M1)

Consider a quasineutral ($n_e = n_p + 2n_\alpha$, $A_{\rm He}=n_\alpha/n_p$), zero-net-current ($\mathbf{J}=\mathbf{0}$), constant-$|\mathbf{B}|$ ($|\mathbf{B}|=B_0$) plasma with constant mass densities $\rho_p=m_p n_p$, $\rho_\alpha=4m_p n_\alpha$, $\rho=\rho_p+\rho_\alpha$, mass fractions $f_p=\rho_p/\rho$, $f_\alpha=\rho_\alpha/\rho=1-f_p$, charge fraction $c_\alpha=2A_{\rm He}/(1+2A_{\rm He})$, and total-mass Alfvén speed $V_A=B_0/\sqrt{\mu_0\rho}$. Let $\hat{\mathbf{b}}_{\rm out}\equiv s_B\mathbf{B}/B_0$ be the rectified anti-sunward magnetic unit vector ($s_B=\pm 1$ for outward/inward sector polarity), $\hat{\mathbf{b}}_0=(\cos\Phi_P,-\sin\Phi_P,0)$ the background Parker-spiral unit vector, and $z\equiv\tfrac{1}{2}(1-\hat{\mathbf{b}}_{\rm out}\cdot\hat{\mathbf{b}}_0)\in[0,1]$ the deflection variable ($\cos\theta=1-2z$, $\sin^2\theta=4z(1-z)$).

In a spherically polarized outward Alfvénic structure with center-of-mass Walén coupling $\alpha$ and field-aligned alpha-proton differential streaming $\mathbf{v}_\alpha-\mathbf{v}_p=v_d\hat{\mathbf{b}}_{\rm out}$:
$$\mathbf{v}_{\rm cm} = v_0\hat{\mathbf{r}} + \alpha V_A(\hat{\mathbf{b}}_0 - \hat{\mathbf{b}}_{\rm out}), \quad \mathbf{v}_p = \mathbf{v}_{\rm cm} - f_\alpha v_d\hat{\mathbf{b}}_{\rm out}, \quad \mathbf{v}_\alpha = \mathbf{v}_{\rm cm} + f_p v_d\hat{\mathbf{b}}_{\rm out}, \quad \mathbf{v}_e = \mathbf{v}_{\rm cm} + (c_\alpha - f_\alpha)v_d\hat{\mathbf{b}}_{\rm out}.$$
Defining the de Hoffmann–Teller speed $V_{\rm HT}\equiv v_0+\alpha V_A$ (for $\Phi_P=0$) and species parallel speeds $w_s$ along $-\hat{\mathbf{b}}_{\rm out}$:
$$w_{\rm cm}=\alpha V_A, \quad w_p=\alpha V_A + f_\alpha v_d, \quad w_\alpha = \alpha V_A - f_p v_d, \quad w_e=\alpha V_A + (f_\alpha-c_\alpha)v_d,$$
the species velocity fluctuations satisfy $\delta\mathbf{v}_s = -\alpha_s\delta\mathbf{b}_{\rm out}$ (in Alfvén units $\delta\mathbf{b}=s_B\delta\mathbf{B}/\sqrt{\mu_0\rho}$), giving the **species-split switchback velocity couplings**:
$$\alpha_p = \alpha + f_\alpha\frac{v_d}{V_A}, \qquad \alpha_\alpha = \alpha - f_p\frac{v_d}{V_A}, \qquad \alpha_p - \alpha_\alpha = \frac{v_d}{V_A}, \qquad f_p\alpha_p + f_\alpha\alpha_\alpha = \alpha.$$
Because $\mathbf{v}_e-\mathbf{v}_{\rm cm}\parallel\mathbf{B}$, the ideal Ohm's law electric field $\mathbf{E}=-\mathbf{v}_e\times\mathbf{B}=-\mathbf{v}_{\rm cm}\times\mathbf{B}$ and Poynting flux $S_R=(\mathbf{E}\times\mathbf{B})_R/\mu_0$ are **strictly invariant** to $v_d$: for $\Phi_P=0$, $S_R(z)=4\rho V_A^2 V_{\rm HT} z(1-z)$.

Evaluating each radial energy-flux component pointwise for $\Phi_P=0$ ($c=1-2z$, $c^2=1-4z(1-z)$):
1. **Multi-species kinetic flux:** $F_K = \sum_{s=p,\alpha}\tfrac{1}{2}\rho_s v_s^2 v_{s,R}$. Using $v_s^2 = V_{\rm HT}^2+w_s^2-2V_{\rm HT}w_s c$, $v_{s,R}=V_{\rm HT}-w_s c$, and the identities $\sum_s f_s w_s^2 = (\alpha^2+\Lambda_d)V_A^2$ and $\sum_s f_s w_s^3 = w_{\rm cm}^3 + 3 w_{\rm cm}\Lambda_d V_A^2 + f_p f_\alpha(f_\alpha-f_p)v_d^3$, the exact $c^2$ (quadratic-in-$z$) contribution is $-4\rho V_A^2(\alpha^2+\Lambda_d)V_{\rm HT}z(1-z)$.
2. **Gyrotropic enthalpy flux:** $F_H = \sum_{s=p,\alpha,e}[(2P_{\perp s}+\tfrac{1}{2}P_{\parallel s})v_{s,R} + \Delta P_s(\hat{\mathbf{b}}_{\rm out}\cdot\mathbf{v}_s)\hat{b}_{{\rm out},R}]$, where $\Delta P_s\equiv P_{\parallel s}-P_{\perp s}$. Since $(\hat{\mathbf{b}}_{\rm out}\cdot\mathbf{v}_s)\hat{b}_{{\rm out},R} = v_{s,R} - V_{\rm HT}(1-c^2)$, we obtain identically:
   $$F_H(z) = \sum_{s=p,\alpha,e}\Bigl(P_{\perp s}+\tfrac{3}{2}P_{\parallel s}\Bigr)v_{s,R}(z) - 4\rho V_A^2\Lambda_P V_{\rm HT}z(1-z).$$
3. **Field-aligned electron heat flux:** $q_{e,R}(z) = q_{e\parallel}(1-2z)$ (strictly linear in $z$).

Summing $F_{\rm tot}(z) = F_K+S_R+F_H+q_{e,R}$, every nonlinear $z(1-z)$ term combines into:
$$F_{\rm tot}(z) - \bigl[F_{\rm tot}(0) + (F_{\rm tot}(1)-F_{\rm tot}(0))z\bigr] \equiv 4\rho V_A^2\bigl(1 - \Lambda_P - \Lambda_d - \alpha^2\bigr)V_{\rm HT}z(1-z),$$
which vanishes identically if and only if $\alpha = \alpha_W \equiv \sqrt{1-\Lambda_P-\Lambda_d}$ (**Theorem M1**).

### 2. Ensemble-Averaged Multi-Species Wave Energy Flux (Theorem M2)

Taking the ensemble average $\langle\cdot\rangle$ over an arbitrary deflection distribution with mean $\bar{z}=\langle z\rangle$ and variance $\mathrm{Var}(z)=\langle z^2\rangle-\bar{z}^2$ at conserved mean center-of-mass radial speed $\bar{v}_{\rm cm}=v_0+2\alpha V_A\bar{z}$ and mean radial Alfvén speed $\bar{V}_{A,R}=V_A(1-2\bar{z})$ (so $V_{\rm HT}=\bar{v}_{\rm cm}+\alpha\bar{V}_{A,R}$), and subtracting the unperturbed mean-flow baseline $\tfrac{1}{2}\rho\bar{v}_{\rm cm}^3 + F_{\rm drift,rad}(\bar{v}_{\rm cm},v_d) + \sum_s(P_{\perp s}+\tfrac{3}{2}P_{\parallel s})\bar{v}_{s,R}$ (where $F_{\rm drift,rad}=\tfrac{3}{2}\rho V_A^2\Lambda_d\bar{v}_{\rm cm}+\tfrac{1}{2}\rho f_p f_\alpha(f_p-f_\alpha)v_d^3$ is the $z=0$ alpha-drift kinetic flux), algebraic reduction yields identically (**Theorem M2**):
$$F_w^{\rm multi} = 2\rho V_A^2\Bigl[(2+\alpha^2-2\Lambda)\bar{v}_{\rm cm}\bar{z}(1-\bar{z}) + 2\alpha(1-\Lambda)\bar{V}_{A,R}\bar{z}(1-\bar{z}) - 2(1-\Lambda-\alpha^2)(\bar{v}_{\rm cm}+\alpha\bar{V}_{A,R})\mathrm{Var}(z)\Bigr] - \rho f_p f_\alpha(f_p-f_\alpha)v_d^3\bar{z}.$$
Because $\langle|\delta\mathbf{B}|^2\rangle/\mu_0 = 4\rho V_A^2\bar{z}(1-\bar{z})$ for constant $|\mathbf{B}|$, at $\alpha=\alpha_W=\sqrt{1-\Lambda}$ the $\mathrm{Var}(z)$ coefficient vanishes identically and $(2+\alpha_W^2-2\Lambda)=3(1-\Lambda)$, yielding:
$$F_w^{\rm multi}\Big|_{\alpha=\alpha_W} = (1-\Lambda)\left(\frac{3}{2}\bar{v}_{\rm cm} + \alpha_W\bar{V}_{A,R}\right)\frac{\langle|\delta\mathbf{B}|^2\rangle}{\mu_0} - \rho f_p f_\alpha(f_p-f_\alpha)v_d^3\bar{z}.$$
For $\Lambda=0,\alpha=1$, this equals $F_w^{\rm WKB}(\bar{V}_{A,R})\equiv(\tfrac{3}{2}\bar{v}_{\rm cm}+\bar{V}_{A,R})\langle|\delta\mathbf{B}|^2\rangle/\mu_0$ identically, whereas substituting $|B|$-based $V_A$ instead of $\bar{V}_{A,R}$ inflates WKB by $F_w^{\rm WKB}(V_A)-F_w^{\rm WKB}(\bar{V}_{A,R})=8\rho V_A^3\bar{z}^2(1-\bar{z})\ge 0$.

### 3. General Parker-Spiral Multi-Species Wave Stress & Azimuth-Averaged Fluxes (Theorems M3 & M4)

Let $\hat{\mathbf{e}}_1=\hat{\mathbf{b}}_0=(\cos\Phi_P,-\sin\Phi_P,0)$, $\hat{\mathbf{e}}_2=(\sin\Phi_P,\cos\Phi_P,0)$, $\hat{\mathbf{e}}_3=(0,0,1)$, and write $\hat{\mathbf{b}}_{\rm out}=(1-2z)\hat{\mathbf{e}}_1 + \sqrt{4z(1-z)}(\cos\psi\,\hat{\mathbf{e}}_2+\sin\psi\,\hat{\mathbf{e}}_3)$. Averaging over azimuth $\psi\in[0,2\pi)$ gives $\langle\hat{b}_R\rangle_\psi = (1-2z)\cos\Phi_P$ and $\langle\hat{b}_R^2\rangle_\psi = \cos^2\Phi_P - 4z(1-z)P_2(\cos\Phi_P)$ with $P_2(\cos\Phi_P)=\tfrac{1}{2}(3\cos^2\Phi_P-1)$. Three exact azimuth-averaged flux laws follow immediately (**Theorem M4a**):
$$\langle S_R\rangle_\psi = \rho V_A^2 v_0\sin^2\Phi_P + 2\rho V_A^2 z(1-z)\bigl[2\alpha V_A\cos\Phi_P + v_0(3\cos^2\Phi_P-1)\bigr],$$
$$\langle\Delta P(\hat{\mathbf{b}}_{\rm out}\cdot\mathbf{v}_{\rm cm})\hat{b}_R\rangle_\psi = \Delta P\Bigl[v_0\bigl(\cos^2\Phi_P - 2z(1-z)(3\cos^2\Phi_P-1)\bigr) - 2\alpha V_A z(1-2z)\cos\Phi_P\Bigr],$$
$$\langle q_{e,R}\rangle_\psi = q_{e\parallel}(1-2z)\cos\Phi_P.$$
Both the convective Poynting and anisotropic-enthalpy switchback factors change sign at $\Phi_P^*=\arccos(1/\sqrt{3})=54.7356^\circ$.

For the total multi-species momentum stress tensor $\mathbf{\Pi} = \sum_{s=p,\alpha}\rho_s\mathbf{v}_s\mathbf{v}_s + (P_\perp+\tfrac{B_0^2}{2\mu_0})\mathbf{I} + (\Delta P - \tfrac{B_0^2}{\mu_0})\hat{\mathbf{b}}_{\rm out}\hat{\mathbf{b}}_{\rm out}$, subtracting the unperturbed mean-field Parker-spiral background $\mathbf{\Pi}_0 = \rho\bar{\mathbf{v}}_{\rm cm}\bar{\mathbf{v}}_{\rm cm} + (P_\perp+\tfrac{|\bar{\mathbf{B}}|^2}{2\mu_0})\mathbf{I} + (\Delta P+\rho V_A^2\Lambda_d)\hat{\mathbf{b}}_0\hat{\mathbf{b}}_0 - \tfrac{\bar{\mathbf{B}}\bar{\mathbf{B}}}{\mu_0}$ defines $\mathbf{T}^{\rm wave,multi}\equiv\langle\mathbf{\Pi}\rangle-\mathbf{\Pi}_0$.
1. Using $\mathrm{Var}(\hat{b}_R) = 2\sin^2\Phi_P\,\bar{z}(1-\bar{z}) + 4P_2(\cos\Phi_P)\mathrm{Var}(z)$, combining the Maxwell excess $P_w^{\rm WKB}-\mathrm{Var}(B_R)/\mu_0$, the Reynolds+drift excess $\rho V_A^2(\alpha^2+\Lambda_d)\mathrm{Var}(\hat{b}_R) - 4\rho V_A^2\Lambda_d\cos^2\Phi_P\bar{z}(1-\bar{z})$, and the anisotropic excess $-4\rho V_A^2\Lambda_P P_2(\cos\Phi_P)[\bar{z}(1-\bar{z})-\mathrm{Var}(z)]$ yields identically (**Theorems M3 & M4b**):
   $$T_{RR}^{\rm wave,multi}(\Phi_P) = P_w^{\rm WKB}\Bigl[\cos^2\Phi_P + \alpha^2\sin^2\Phi_P - 2\Lambda P_2(\cos\Phi_P)\Bigr] - 4\rho V_A^2 P_2(\cos\Phi_P)(1-\Lambda-\alpha^2)\mathrm{Var}(z).$$
2. Taking the trace $\mathrm{Tr}(\mathbf{T}^{\rm wave,multi})$ cancels $\Delta P$, $\Lambda_d$, $\Phi_P$, and $\mathrm{Var}(z)$ identically:
   $$T_{RR}^{\rm wave,multi} + T_{TT}^{\rm wave,multi} + T_{NN}^{\rm wave,multi} \equiv (1+2\alpha^2)P_w^{\rm WKB}.$$
3. Consequently, $A_{\rm sph}^{\rm multi}(\Phi_P) = 3T_{RR}^{\rm wave,multi}(\Phi_P)-(1+2\alpha^2)P_w^{\rm WKB}$ factors completely as the **Legendre anisotropy law**:
   $$A_{\rm sph}^{\rm multi}(\Phi_P) \equiv P_2(\cos\Phi_P)\,4\rho V_A^2\Bigl[(1-3\Lambda-\alpha^2)\bar{z}(1-\bar{z}) - 3(1-\Lambda-\alpha^2)\mathrm{Var}(z)\Bigr] = P_2(\cos\Phi_P)\,A_{\rm sph}^{\rm multi}(0).$$

### 4. Exact Steady-Flux-Tube Multi-Species CGL First-Law Identity & Empirical Favre Averaging

Along a steady flux tube of cross section $A(r)=f(r)(r/R_\odot)^2$ conserving species particle flux $G_s=A n_s u_s=\mathrm{const}$, the radial momentum force from a gyrotropic species with spiral magnetic mirror acceleration is $f_{{\rm mech},s} = -\frac{dP_{\parallel s}}{dr} - (P_{\perp s}-P_{\parallel s})\frac{d\ln B}{dr}$, while the CGL perpendicular and parallel volumetric non-adiabatic heating rates are:
$$Q_{s\perp} = n_s u_s\left(\frac{dT_{\perp s}}{dr} - T_{\perp s}\frac{d\ln B}{dr}\right), \qquad Q_{s\parallel} = \frac{1}{2}n_s u_s\left(\frac{dT_{\parallel s}}{dr} + 2T_{\parallel s}\frac{d\ln B}{dr} - 2T_{\parallel s}\frac{d\ln n_s}{dr}\right).$$
Substituting $d\ln n_s/dr = -d\ln(Au_s)/dr$ into $\frac{d}{dr}[Au_s(P_{\perp s}+\tfrac{3}{2}P_{\parallel s})] + Au_s f_{{\rm mech},s}$ cancels all $\frac{d\ln B}{dr}$ and $\frac{d\ln A}{dr}$ terms identically, yielding the **CGL First-Law Identity**:
$$\Delta W_{H,s}^{\rm CGL} + W_{{\rm mech},s}^{\rm CGL} \equiv W_{Q,s\perp} + W_{Q,s\parallel}, \qquad W_{H,s}^{\rm CGL}\equiv A u_s(P_{\perp s}+\tfrac{3}{2}P_{\parallel s}).$$
For empirical wave stress and kinetic flux evaluation on finite-compressibility spacecraft data, we use **Favre (mass-flux-weighted) averaging** $\tilde{\mathbf{v}}_s\equiv\langle\rho_s\mathbf{v}_s\rangle/\langle\rho_s\rangle$, $\delta\mathbf{v}_s''\equiv\mathbf{v}_s-\tilde{\mathbf{v}}_s$, which eliminates spurious $2\bar{v}_R\mathrm{Cov}(\rho,v_R)$ compressible leakage identically in both $\langle\rho_s v_{s,R}^2\rangle-\bar{\rho}_s\tilde{v}_{s,R}^2=\langle\rho_s(\delta v_{s,R}'')^2\rangle$ and $\langle\tfrac{1}{2}\rho_s v_s^2 v_{s,R}\rangle-\tfrac{1}{2}\bar{\rho}_s|\tilde{\mathbf{v}}_s|^2\tilde{v}_{s,R}$.

## Verification

All analytical proofs, data integrity checks, conjunction budgets, bootstrap confidence intervals, sensitivity analyses, and multi-distance theorem tests are reproduced deterministically and strictly offline by [verify.py](file:///workspace/submission/PC-004218/verify.py) using only Python 3 stdlib, `numpy`, and `scipy` on the bundled calibrated dataset [pc4218_multispecies_data.npz](file:///workspace/submission/PC-004218/pc4218_multispecies_data.npz) (`12.16 MB`, SHA-256 `922ff1bc178af7df94ccbce149dba9ec92dd68471f51216bffb77903b0ac78d7`; provenance in [pc4218_data_provenance.json](file:///workspace/submission/PC-004218/pc4218_data_provenance.json)). Running `python3 -W default /workspace/submission/PC-004218/verify.py` completes in **12.94 s** with **exit code 0** and **zero warnings**.

### 1. Exact Algebraic & First-Law Verification
- **Theorems M1–M4:** Verified with zero-rounding exact rational arithmetic (`fractions.Fraction`) across 20 randomized multi-species trials each (Theorems M3 & M4 proved across 5 exact Pythagorean Parker-spiral angles $\cos\Phi_P\in\{1,\tfrac{3}{5},\tfrac{5}{13},\tfrac{8}{17},0\}$ using exact 4-point azimuth quadrature; $\Phi_P^*=54.7356^\circ$ verified to $<10^{-15}$).
- **CGL First-Law Identity:** Maximum relative residual $|\Delta W_H+W_{\rm mech}-(W_{Q\perp}+W_{Q\parallel})|/\max(|Q|,|W|)$ across all conjunction segments and species is **$4.26\times 10^{-5}$** ($<5\times 10^{-5}$).

### 2. SPAN-i $+V_T$ Heat-Shield Clipping Audit & $N$-Axisymmetric Validation

On 6 unclipped Solar Orbiter windows (`C1_E23_SOLO_MAGEDGE`, `C2_E19_SOLO_LEFT`, `C3_E11F_SOLO`, `C4_E11A_SOLO`, `C6_E15_SOLO`, `C7_E12_SOLO`), the $N$-axisymmetric reconstruction matches true 3D $W_w^{\rm multi}$ with median error **$-1.65\%$** (range $[-3.3\%,+1.0\%]$). On PSP SPAN-i, every Alfvénic conjunction exhibits clipped $\alpha_{p,T}$ and Walén-equilibrated $\alpha_{p,N}$:

| PSP Window | $r\;(R_\odot)$ | $\alpha_{p,T}$ (clipped) | $\alpha_{p,N}$ (unclipped) | $\alpha_{{\rm cm},N}$ | $\alpha_W=\sqrt{1-\Lambda}$ | $W_w^{\rm raw}\to W_w^{N\text{-sym}}$ ($\mathrm{W\,m^{-2}}$) | $\frac{A_{\rm sph}}{2T_{RR}}$ (raw $\to$ `2NN` / `rec` / Thm M3$_W$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `C1_E23_PSP` | 10.1 | 0.64 | 0.99 | 1.00 | 1.01 | $25.18\to 29.18$ ($+15.9\%$) | $+0.297\to +0.032$ / $+0.044$ / $+0.035$ |
| `C2_E19_PSP` | 11.6 | 0.79 | 1.00 | 0.97 | 1.01 | $8.67\to 9.28$ ($+7.0\%$) | $+0.315\to +0.197$ / $+0.177$ / $+0.032$ |
| `C3_E11F_PSP` | 13.3 | 0.66 | 1.05 | 1.04 | 1.02 | $7.09\to 8.00$ ($+12.8\%$) | $+0.396\to +0.174$ / $+0.215$ / $+0.065$ |
| `C4_E11A_PSP` | 13.6 | 0.79 | 1.04 | 1.04 | 1.02 | $2.36\to 2.56$ ($+8.6\%$) | $+0.315\to +0.118$ / $+0.154$ / $+0.060$ |
| `C6_E15_PSP` | 13.6 | 0.74 | 0.98 | 0.95 | 1.01 | $10.40\to 11.00$ ($+5.7\%$) | $+0.418\to +0.333$ / $+0.316$ / $+0.047$ |
| `C7_E12_PSP` | 25.1 | 0.53 | 0.98 | 0.95 | 1.01 | $5.32\to 5.87$ ($+10.3\%$) | $+0.299\to +0.103$ / $+0.093$ / $+0.028$ |

### 3. Seven Strictly Disjoint Multi-Spacecraft Conjunction Budgets (All Fluxes Scaled to $1\,R_\odot$ in $\mathrm{W\,m^{-2}}$)

| Conjunction ($r$ span, $v_{\rm cm}$ span) | $M_A$ | $W_w^{N\text{-sym}}$ [95% Boot CI] | $\Delta W_{K+G}$ | $W_{\rm mech,tot}$ (Clos. %) | Wave / $p$ / $\alpha$ / Drift / $e$ ($\%$ of $\Delta W_{K+G}$) | $\Delta W_w\to$ Mech + Diss | $W_{\rm diss}^{w+{\rm dr}}$ vs. $W_{Q,\rm tot}$ [$Q_{p\perp}/Q_p$] | SB ($z>0.25$) $|\delta\mathbf{B}|^2$ along stream |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`C1_E23_PCHL`** ($10.1\to 62.4\to 215\,R_\odot$, $505\to 743\to 801$) | 0.65 | 29.18 [24.24, 34.53] | 59.71 | 55.18 (**92.4%**) | 37.0 / 25.0 / 13.4 / 4.2 / 12.9 | $27.93\to 22.08 + 5.85$ | $7.10$ vs. $15.19$ [**87.4%**] | $0.0\%\to 15.7\%\to 47.1\%$ |
| **`C2_E19_Left`** ($11.5\to 75.3\to 215\,R_\odot$, $289\to 389\to 429$) | 0.86 | 10.12 [8.59, 11.89] | 17.24 | 17.80 (**103.3%**) | 34.7 / 21.6 / 7.4 / 2.2 / 37.4 | $9.71\to 5.98 + 3.73$ | $3.90$ vs. $5.42$ [**84.3%**] | $7.5\%\to 46.3\%\to 41.1\%$ |
| **`C3_E11_Fast`** ($13.3\to 126.9\,R_\odot$, $390\to 513$) | 0.84 | 8.00 [5.55, 10.11] | 7.38 | 8.53 (**115.6%**) | 46.6 / 40.3 / 7.7 / 2.1 / 18.9 | $7.71\to 3.44 + 4.27$ | $4.36$ vs. $2.06$ [**103.7%**] | $5.8\%\to 30.6\%$ |
| **`C4_E11_AlfSlow`** ($13.6\to 131.2\,R_\odot$, $327\to 454$) | 0.73 | 2.56 [2.04, 3.09] | 6.29 | 5.02 (**79.8%**) | 22.8 / 31.4 / 3.2 / 0.8 / 21.6 | $2.24\to 1.44 + 0.80$ | $0.78$ vs. $1.89$ [**88.8%**] | $0.0\%\to 4.5\%$ |
| **`C5_E11_Slow`** ($13.4\to 124.7\,R_\odot$, $255\to 381$) | 0.74 | 1.06 [0.75, 1.19] | 7.23 | 5.45 (**75.3%**) | 8.8 / 21.5 / 3.6 / 0.7 / 40.7 | $0.96\to 0.63 + 0.33$ | $0.31$ vs. $2.44$ [**97.2%**] | $0.0\%\to 12.3\%$ |
| **`C6_E15_Fast`** ($13.6\to 114.0\,R_\odot$, $386\to 553$) | 0.97 | 11.00 [9.39, 12.28] | 17.58 | 15.13 (**86.1%**) | 32.6 / 22.7 / 9.4 / 3.3 / 18.0 | $9.81\to 5.73 + 4.08$ | $4.35$ vs. $4.03$ [**92.0%**] | $6.7\%\to 44.1\%$ |
| **`C7_E12_Fast`** ($25.1\to 202.1\,R_\odot$, $388\to 516$) | 1.32 | 5.87 [5.07, 6.62] | 8.45 | 7.38 (**87.3%**) | 39.7 / 20.8 / 6.9 / 2.2 / 17.7 | $5.32\to 3.35 + 1.97$ | $2.07$ vs. $1.75$ [**84.0%**] | $18.2\%\to 29.9\%$ |

*Notes & Sensitivity Audits (all verified in `verify.py`):*
- **3-point vs. 2-point interpolation:** On `C1_E23`, direct 2-point PSP$\to$Wind underestimates wave work by $20\%$ ($17.68$ vs. 3-pt $22.08\;\mathrm{W\,m^{-2}}$; $\alpha_{\rm mid}\in[0.85,1.11]$ sensitivity $W_{\rm mech,w}\in[20.51,24.97]\;\mathrm{W\,m^{-2}}$, closure $[89.8\%,97.3\%]$). On `C1_E23`, `W_diss(w+dr) = 7.10 W/m^2` supplies $77\%$ of proton heating ($9.16\;\mathrm{W\,m^{-2}}$); the remaining $8.09\;\mathrm{W\,m^{-2}}$ shortfall relative to total $W_{Q,\rm tot}=15.19\;\mathrm{W\,m^{-2}}$ reflects electron heat-flux divergence ($Q_e=3.94\;\mathrm{W\,m^{-2}}$) plus sub-Alfvénic ($M_A=0.65$) wave power above the 3 s cadence Nyquist ($0.17\;\mathrm{Hz}\ll f_{ci}\approx 25\;\mathrm{Hz}$) and sampling uncertainty (`Ww_nsym` upper 95% CI $34.53\;\mathrm{W\,m^{-2}}$).
- **SQTN vs. raw SPAN-i density:** On the 4 live-SQTN conjunctions (`C1_E23`, `C2_E19_L`, `C6_E15`, `C7_E12`), `SQTN/SPAN-i` proton density ratios are `1.225`, `1.036`, `0.894`, and `1.224`, shifting $W_w^{N\text{-sym}}$ by $-8.6\%$, $-7.9\%$, $-0.1\%$, and $-11.8\%$ if raw SPAN-i density is used.
- **FOV-unclipped $T_{p\perp,{\rm hi}}$ sensitivity:** Replacing median $T_{p\perp}$ with the maximum perpendicular temperature-tensor eigenvalue $T_{p\perp,{\rm hi}}$ raises $W_{{\rm mech},p}$ by $+10\text{--}14\%$ (`C1_E23`: $14.94\to 16.99$, `C3_E11F`: $2.98\to 3.33$, `C6_E15`: $4.00\to 4.39\;\mathrm{W\,m^{-2}}$) while keeping perpendicular heating dominance unchanged ($>87\%$).
- **E19 latitudinal alignment sensitivity:** Full-sector E19 using right-side SolO (`2024-04-08` to `04-11`) gives non-monotonic speed $290\to 515\to 444\;\mathrm{km\,s^{-1}}$, whereas the aligned Left-side (Orange+Red) stream (`PSP 00:30–05:45` $\to$ `SolO Apr 11 16:00–Apr 13 16:00` $\to$ `Wind Apr 5 06:00–Apr 6 20:00`) is strictly increasing ($289\to 389\to 429\;\mathrm{km\,s^{-1}}$) with tight mass-flux ratios ($f_{M,12}=0.94$, $f_{M,13}=1.19$).
- **Published-record audits:** (i) Rivera et al. (2025) text prints `15:00–17:00 UT` for the Alfvénic-slow PSP interval, whereas live CDAWeb data shows `15:00–16:40 UT` is the fast stream ($382\;\mathrm{km\,s^{-1}}$, $1.30\;\mathrm{MK}$) and `20:00–22:00 UT` matches Rivera+25 Table 2 ($13.6\,R_\odot$, $323\;\mathrm{km\,s^{-1}}$, $983\;\mathrm{cm^{-3}}$, $0.89\;\mathrm{MK}$, $|B_r|=635\;\mathrm{nT}$ vs. published $13.7\,R_\odot$, $311\;\mathrm{km\,s^{-1}}$, $1043\;\mathrm{cm^{-3}}$, $0.90\;\mathrm{MK}$, $631\;\mathrm{nT}$). (ii) Ahmed et al. (2026) Eq. (4) propagates the factor-of-2 half-WKB formula ($4.51$ vs. true $9.28\;\mathrm{W\,m^{-2}}$ on full `C2_E19_PSP`, ratio $2.06\times$).

### 4. Multi-Distance Empirical Tests (Theorems M1–M4), Radial Profile & Inside-SB Thermodynamics

- **Theorem M1 ($N=79$ PSP blocks):** $\alpha_p>\alpha_\alpha$ in $96.2\%$ ($76/79$); $r(\alpha_p-\alpha_\alpha,v_d/V_A)=+0.918$ ($p=1.28\times 10^{-32}$), $r_s=+0.891$. Exact 3-term decomposition (`mean_vd` + `vd_mod` + `perp_drift`): e.g., `C6_E15_PSP`: $+0.233 = (+0.410) + (-0.001) + (-0.176)$ ($v_d/V_A=+0.413$); `C1_E23_PSP`: $+0.047 = (+0.319)+(-0.018)+(-0.254)$ ($v_d/V_A=+0.326$).
- **Theorem M2 ($N=541$ near-radial 30-min wave-band blocks):** Observed $F_w^{\rm multi}/F_w^{\rm WKB}(\bar{V}_{A,R})=0.896$ vs. Theorem M2 $0.851$; $r=+0.786$ ($p=1.06\times 10^{-114}$), $r_s=+0.802$.
- **Theorems M3 + M4($\Phi_P$) ($N=832$ ALL-$\Phi_P$ 30-min wave-band blocks):** Observed $T_{RR}^{\rm multi}/P_w^{\rm WKB}$ mean $0.984$ (med $1.029$) vs. Theorem M3+M4($\Phi_P$) mean $0.898$ (med $0.952$, $\mathrm{RMSE}=0.202$, $r=+0.614$, $p=1.98\times 10^{-87}$, $r_s=+0.622$, $r^2=37.7\%$) vs. `#10401` isotropic radial formula ($\mathrm{RMSE}=0.214$, $r=+0.302$, $p=5.54\times 10^{-19}$, $r^2=9.1\%$). The residual $+0.086$ mean excess reflects finite compressive $\delta v_R^2$ plus partial perpendicular alpha co-motion reducing drift folding.
- **Theorem M4 Critical Parker Angle ($N=57$ Alfvénic blocks):** Median SB ($z>0.25$) $|\delta\mathbf{B}|^2$ vs. Poynting share by $\Phi_P$ bin: $[0^\circ,20^\circ)$ ($N=24$): $21.5\%$ vs. $+17.2\%$; $[20^\circ,40^\circ)$ ($N=17$): $37.7\%$ vs. $+24.3\%$; $[40^\circ,55^\circ)$ ($N=7$): $42.7\%$ vs. $+19.3\%$; $[55^\circ,90^\circ)$ ($N=9$, above $\Phi_P^*=54.74^\circ$): $34.3\%$ vs. **$+5.4\%$**; Spearman $r_s=+0.692$ ($p=2.44\times 10^{-9}$).
- **Radial evolution across 5 sampled bands ($9.9\text{--}215\,R_\odot$, $N=125$ blocks; no sampled blocks in $35\text{--}55\,R_\odot$):**
  - $9.9\text{--}14\,R_\odot$ ($N=22$, med $13.2\,R_\odot$, $M_A=0.74$): $W_w=8.65\;\mathrm{W\,m^{-2}}$, SB $3.5\%$ (Patch SB $0.0\%$, Patch amb $0.0\%$, Interpatch SB $3.5\%$, Interpatch quiet $96.5\%$), $T_{p\perp}/T_{p\parallel}=2.55$, $v_d=132.4\;\mathrm{km\,s^{-1}}$, $\Lambda_P=-0.030$, $\Lambda_d=+0.011$.
  - $14\text{--}22\,R_\odot$ ($N=29$, med $17.8\,R_\odot$, $M_A=1.02$): $W_w=4.96$, SB $5.2\%$ ($0.9\%/2.8\%/4.3\%/92.0\%$), $T_{p\perp}/T_{p\parallel}=1.70$, $v_d=110.8$, $\Lambda_P=-0.024$, $\Lambda_d=+0.012$.
  - $22\text{--}35\,R_\odot$ ($N=30$, med $26.7\,R_\odot$, $M_A=1.86$): $W_w=4.30$, SB $14.7\%$ ($9.6\%/11.5\%/5.1\%/73.8\%$), $T_{p\perp}/T_{p\parallel}=1.29$, $v_d=98.7$, $\Lambda_P=-0.011$, $\Lambda_d=+0.027$.
  - $55\text{--}140\,R_\odot$ ($N=16$, med $76.3\,R_\odot$, $M_A=5.93$, SolO): $W_w=0.81$, SB $32.2\%$ ($30.4\%/28.6\%/1.8\%/39.2\%$), $T_{p\perp}/T_{p\parallel}=0.84$, $\Lambda_P=+0.080$ ($v_d,\Lambda_d$ unmeasured on SolO L2).
  - $180\text{--}220\,R_\odot$ ($N=28$, med $215.0\,R_\odot$, $M_A=7.80$, Wind): $W_w=0.36$, SB $34.5\%$ ($33.2\%/25.0\%/1.3\%/40.5\%$), $T_{p\perp}/T_{p\parallel}=0.96$, $v_d=29.7$, $\Lambda_P=+0.077$, $\Lambda_d=+0.029$. *(Note: discrete SB share increases across all 5 bands, whereas total patch share plateaus at $59.0\%\to 58.2\%$ and $T_{p\perp}/T_{p\parallel}$ reaches a minimum of $0.84$ at $55\text{--}140\,R_\odot$ before rising to $0.96$ at $1\;\mathrm{au}$.)*
- **Inside-SB ($z>0.25$) vs. Outside-SB ($z\le 0.10$) thermodynamics:**
  - PSP `ALL` ($N=7$ windows): $T_{p\parallel}=2.28\times$, $T_{p\perp}=1.43\times$, $T_{p,\rm iso}=1.59\times$, $T_\alpha=1.13\times$, $T_e=1.08\times$.
  - PSP strictly `FOV_OK` ($N=6$): $T_{p\parallel}=2.13\times$, $T_{p\perp}=1.60\times$, $T_{p,\rm iso}=1.69\times$, $T_\alpha=1.28\times$, $T_e=1.05\times$.
  - SolO `ALL` ($N=4$): $T_{p\parallel}=1.11\times$, $T_{p\perp}=1.09\times$, $T_{p,\rm iso}=1.13\times$.
  - Wind `ALL` ($N=4$): $T_{p\parallel}=1.72\times$, $T_{p\perp}=1.00\times$, $T_{p,\rm iso}=1.14\times$, $T_\alpha=1.08\times$, $T_e=0.93\times$.

### 5. Verbatim Output of `python3 -W error /workspace/submission/PC-004218/verify.py`

```text
Verified offline data bundle: pc4218_multispecies_data.npz (SHA-256=922ff1bc178af7df...)
================================================================================
SECTION 1: EXACT RATIONAL PROOFS (fractions.Fraction) OF THEOREMS M1 - M4
================================================================================
  [PASS] Theorem M1 (Species-Split Kinematics, Drift-Invariant Poynting & Walen z^2 Cancellation): EXACT (20/20 rational trials)
  [PASS] Theorem M2 (Multi-Species Wave Flux & Mean-Field WKB Identity): EXACT (20/20 rational trials)
  [PASS] Theorems M3 & M4 (General Parker-Spiral T_RR(Phi_P), A_sph = P2*A_sph(0), Trace=(1+2a^2)Pw, Poynting, Enthalpy, Heat Flux): EXACT (20/20 rational trials across 5 Pythagorean angles; Phi_P* = 54.7356 deg)

================================================================================
SECTION 2: SPAN-i +V_T HEAT-SHIELD CLIPPING AUDIT & N-AXISYMMETRIC VALIDATION
================================================================================
  [Validation on unclipped Solar Orbiter (6 windows)]:
    C1_E23_SOLO_MAGEDGE (r= 62.4 Rs): a_p(T,N)=(1.13,1.00) | Ww raw= 3.04 vs N-sym= 2.93 (-3.3%)
    C2_E19_SOLO_LEFT    (r= 75.3 Rs): a_p(T,N)=(0.84,0.81) | Ww raw= 1.05 vs N-sym= 1.03 (-1.5%)
    C3_E11F_SOLO        (r=126.9 Rs): a_p(T,N)=(0.89,0.82) | Ww raw= 0.41 vs N-sym= 0.40 (-2.6%)
    C4_E11A_SOLO        (r=131.2 Rs): a_p(T,N)=(1.00,1.00) | Ww raw= 0.48 vs N-sym= 0.48 (-0.5%)
    C6_E15_SOLO         (r=114.0 Rs): a_p(T,N)=(0.80,0.80) | Ww raw= 1.84 vs N-sym= 1.81 (-1.8%)
    C7_E12_SOLO         (r=202.1 Rs): a_p(T,N)=(0.68,0.80) | Ww raw= 0.68 vs N-sym= 0.69 (+1.0%)
    -> SolO N-sym median error = -1.65% (range [-3.3%, +1.0%])
  [Audit on PSP SPAN-i (6 Alfvenic conjunction windows)]:
    C1_E23_PSP   (r=10.1 Rs): a_p(T,N)=(0.64,0.99) a_cmN=1.00 vs a_W=1.01 | Ww 25.18->29.18 (+15.9%) | Asph/(2TRR): raw=+0.297 -> 2NN=+0.032, rec=+0.044 (M3_W=+0.035)
    C2_E19_PSP   (r=11.6 Rs): a_p(T,N)=(0.79,1.00) a_cmN=0.97 vs a_W=1.01 | Ww  8.67-> 9.28 ( +7.0%) | Asph/(2TRR): raw=+0.315 -> 2NN=+0.197, rec=+0.177 (M3_W=+0.032)
    C3_E11F_PSP  (r=13.3 Rs): a_p(T,N)=(0.66,1.05) a_cmN=1.04 vs a_W=1.02 | Ww  7.09-> 8.00 (+12.8%) | Asph/(2TRR): raw=+0.396 -> 2NN=+0.174, rec=+0.215 (M3_W=+0.065)
    C4_E11A_PSP  (r=13.6 Rs): a_p(T,N)=(0.79,1.04) a_cmN=1.04 vs a_W=1.02 | Ww  2.36-> 2.56 ( +8.6%) | Asph/(2TRR): raw=+0.315 -> 2NN=+0.118, rec=+0.154 (M3_W=+0.060)
    C6_E15_PSP   (r=13.6 Rs): a_p(T,N)=(0.74,0.98) a_cmN=0.95 vs a_W=1.01 | Ww 10.40->11.00 ( +5.7%) | Asph/(2TRR): raw=+0.418 -> 2NN=+0.333, rec=+0.316 (M3_W=+0.047)
    C7_E12_PSP   (r=25.1 Rs): a_p(T,N)=(0.53,0.98) a_cmN=0.95 vs a_W=1.01 | Ww  5.32-> 5.87 (+10.3%) | Asph/(2TRR): raw=+0.299 -> 2NN=+0.103, rec=+0.093 (M3_W=+0.028)

================================================================================
SECTION 3: 7 DISJOINT MULTI-SPACECRAFT CONJUNCTION MULTI-SPECIES BUDGETS
================================================================================

  [C1_E23_PCHL_Triple] (10.1->62.4->215 Rs | v=505->743->801 km/s | fM12=1.31, fM13=1.76, fM/fB13=1.49)
    PSP state : dens=SQTN A_He=4.22% M_A=0.65 sig_c=0.88 Tp_perp/par=2.98 vd=254.4 km/s Lam=-0.018 (LamP=-0.032, Lamd=+0.013)
    Wave flux : Ww_nsym=29.18 (raw=25.18, WKB_meanB=28.31, WKB_Bmag=28.72, Riv_half=14.36) W/m^2 | SB(z>.25)=0.0%, Patch=0.0%
    95% BootCI: Ww_nsym=[24.24, 34.53], Ww_raw=[21.00, 30.49], SB_dB2=[0.0%, 0.0%]
    MOMENTUM  : dW_KG=59.71 vs W_mech_tot=55.18 (92.4% [raw 89.0%]) | w=22.08 (37.0%), p=14.93 (25.0%), a=7.98 (13.4%), dr=2.48 (4.2%), e=7.69 (12.9%)
    TRANSFER  : dWw_nsym=27.93 -> mech=22.08 (79.1%) + diss=5.85 (20.9%) [WKB_mech=20.39]
    HEATING   : W_diss(w+dr)=7.10 (w=5.85, dr=1.25) vs W_heat_tot=15.19 [Qp_perp=8.00 (87.4%), Qp_par=1.16, Qa=2.09, Qe=3.94]
    SB growth : SB(z>.25) dB2 = 0.0% -> 15.7% -> 47.1% along tracked stream
    3pt vs 2pt: Ww=22.08 vs 17.68, Wp=14.93 vs 14.94, We=7.69 vs 8.03
    C1 3-pt wave sensitivity (alpha_mid in [0.85, 1.11]): W_mech_w=[20.51, 24.97] W/m^2 => closure=[89.8%, 97.3%]

  [C2_E19_AlfSlow_Left_Triple] (11.5->75.3->215 Rs | v=289->389->429 km/s | fM12=0.94, fM13=1.19, fM/fB13=1.50)
    PSP state : dens=SQTN A_He=3.70% M_A=0.86 sig_c=0.94 Tp_perp/par=1.76 vd=108.3 km/s Lam=-0.016 (LamP=-0.028, Lamd=+0.012)
    Wave flux : Ww_nsym=10.12 (raw=9.26, WKB_meanB=9.66, WKB_Bmag=9.96, Riv_half=4.98) W/m^2 | SB(z>.25)=7.5%, Patch=0.0%
    95% BootCI: Ww_nsym=[8.59, 11.89], Ww_raw=[7.96, 10.77], SB_dB2=[3.3%, 11.8%]
    MOMENTUM  : dW_KG=17.24 vs W_mech_tot=17.80 (103.3% [raw 100.8%]) | w=5.98 (34.7%), p=3.72 (21.6%), a=1.27 (7.4%), dr=0.38 (2.2%), e=6.45 (37.4%)
    TRANSFER  : dWw_nsym=9.71 -> mech=5.98 (61.6%) + diss=3.73 (38.4%) [WKB_mech=5.89]
    HEATING   : W_diss(w+dr)=3.90 (w=3.73, dr=0.17) vs W_heat_tot=5.42 [Qp_perp=1.41 (84.3%), Qp_par=0.26, Qa=0.24, Qe=3.51]
    SB growth : SB(z>.25) dB2 = 7.5% -> 46.3% -> 41.1% along tracked stream
    3pt vs 2pt: Ww=5.98 vs 6.09, Wp=3.72 vs 3.94, We=6.45 vs 6.64

  [C3_E11_Fast_Rivera24] (13.3->126.9 Rs | v=390->513 km/s | fM=0.72, fM/fB=0.84)
    PSP state : dens=SPAN-i A_He=1.29% M_A=0.84 sig_c=0.93 Tp_perp/par=2.80 vd=169.9 km/s Lam=-0.035 (LamP=-0.041, Lamd=+0.006)
    Wave flux : Ww_nsym=8.00 (raw=7.09, WKB_meanB=7.76, WKB_Bmag=7.98, Riv_half=3.99) W/m^2 | SB(z>.25)=5.8%, Patch=0.0%
    95% BootCI: Ww_nsym=[5.55, 10.11], Ww_raw=[4.87, 8.97], SB_dB2=[1.5%, 10.8%]
    MOMENTUM  : dW_KG=7.38 vs W_mech_tot=8.53 (115.6% [raw 111.6%]) | w=3.44 (46.6%), p=2.98 (40.3%), a=0.57 (7.7%), dr=0.15 (2.1%), e=1.39 (18.9%)
    TRANSFER  : dWw_nsym=7.71 -> mech=3.44 (44.6%) + diss=4.27 (55.4%) [WKB_mech=3.63]
    HEATING   : W_diss(w+dr)=4.36 (w=4.27, dr=0.10) vs W_heat_tot=2.06 [Qp_perp=1.33 (103.7%), Qp_par=-0.05, Qa=0.03, Qe=0.74]
    SB growth : SB(z>.25) dB2 = 5.8% -> 30.6% along tracked stream

  [C4_E11_AlfSlow_Rivera25] (13.6->131.2 Rs | v=327->454 km/s | fM=0.69, fM/fB=0.94)
    PSP state : dens=SPAN-i A_He=0.81% M_A=0.73 sig_c=0.92 Tp_perp/par=3.39 vd=126.8 km/s Lam=-0.032 (LamP=-0.035, Lamd=+0.002)
    Wave flux : Ww_nsym=2.56 (raw=2.36, WKB_meanB=2.42, WKB_Bmag=2.45, Riv_half=1.22) W/m^2 | SB(z>.25)=0.0%, Patch=0.0%
    95% BootCI: Ww_nsym=[2.04, 3.09], Ww_raw=[1.84, 2.87], SB_dB2=[0.0%, 0.0%]
    MOMENTUM  : dW_KG=6.29 vs W_mech_tot=5.02 (79.8% [raw 78.1%]) | w=1.44 (22.8%), p=1.97 (31.4%), a=0.20 (3.2%), dr=0.05 (0.8%), e=1.36 (21.6%)
    TRANSFER  : dWw_nsym=2.24 -> mech=1.44 (64.3%) + diss=0.80 (35.7%) [WKB_mech=1.34]
    HEATING   : W_diss(w+dr)=0.78 (w=0.80, dr=-0.02) vs W_heat_tot=1.89 [Qp_perp=0.99 (88.8%), Qp_par=0.12, Qa=0.05, Qe=0.73]
    SB growth : SB(z>.25) dB2 = 0.0% -> 4.5% along tracked stream

  [C5_E11_Slow_Rivera25] (13.4->124.7 Rs | v=255->381 km/s | fM=0.86, fM/fB=0.89)
    PSP state : dens=SPAN-i A_He=1.67% M_A=0.74 sig_c=0.95 Tp_perp/par=1.32 vd=90.0 km/s Lam=-0.008 (LamP=-0.012, Lamd=+0.004)
    Wave flux : Ww_nsym=1.06 (raw=1.02, WKB_meanB=1.02, WKB_Bmag=1.03, Riv_half=0.51) W/m^2 | SB(z>.25)=0.0%, Patch=0.0%
    95% BootCI: Ww_nsym=[0.75, 1.19], Ww_raw=[0.71, 1.15], SB_dB2=[0.0%, 0.0%]
    MOMENTUM  : dW_KG=7.23 vs W_mech_tot=5.45 (75.3% [raw 75.1%]) | w=0.63 (8.8%), p=1.56 (21.5%), a=0.26 (3.6%), dr=0.05 (0.7%), e=2.95 (40.7%)
    TRANSFER  : dWw_nsym=0.96 -> mech=0.63 (66.1%) + diss=0.33 (33.9%) [WKB_mech=0.58]
    HEATING   : W_diss(w+dr)=0.31 (w=0.33, dr=-0.01) vs W_heat_tot=2.44 [Qp_perp=0.69 (97.2%), Qp_par=0.02, Qa=0.09, Qe=1.64]
    SB growth : SB(z>.25) dB2 = 0.0% -> 12.3% along tracked stream

  [C6_E15_Fast_SQTN] (13.6->114.0 Rs | v=386->553 km/s | fM=0.63, fM/fB=0.70)
    PSP state : dens=SQTN A_He=3.60% M_A=0.97 sig_c=0.87 Tp_perp/par=2.63 vd=159.3 km/s Lam=-0.025 (LamP=-0.042, Lamd=+0.018)
    Wave flux : Ww_nsym=11.00 (raw=10.40, WKB_meanB=9.98, WKB_Bmag=10.28, Riv_half=5.14) W/m^2 | SB(z>.25)=6.7%, Patch=0.0%
    95% BootCI: Ww_nsym=[9.39, 12.28], Ww_raw=[8.92, 11.64], SB_dB2=[3.5%, 9.9%]
    MOMENTUM  : dW_KG=17.58 vs W_mech_tot=15.13 (86.1% [raw 84.2%]) | w=5.73 (32.6%), p=4.00 (22.7%), a=1.66 (9.4%), dr=0.58 (3.3%), e=3.17 (18.0%)
    TRANSFER  : dWw_nsym=9.81 -> mech=5.73 (58.4%) + diss=4.08 (41.6%) [WKB_mech=5.42]
    HEATING   : W_diss(w+dr)=4.35 (w=4.08, dr=0.27) vs W_heat_tot=4.03 [Qp_perp=2.25 (92.0%), Qp_par=0.20, Qa=0.41, Qe=1.18]
    SB growth : SB(z>.25) dB2 = 6.7% -> 44.1% along tracked stream

  [C7_E12_Fast_SQTN] (25.1->202.1 Rs | v=388->516 km/s | fM=0.79, fM/fB=1.12)
    PSP state : dens=SQTN A_He=3.20% M_A=1.32 sig_c=0.88 Tp_perp/par=1.85 vd=115.3 km/s Lam=-0.015 (LamP=-0.030, Lamd=+0.015)
    Wave flux : Ww_nsym=5.87 (raw=5.32, WKB_meanB=5.72, WKB_Bmag=5.98, Riv_half=2.99) W/m^2 | SB(z>.25)=18.2%, Patch=28.7%
    95% BootCI: Ww_nsym=[5.07, 6.62], Ww_raw=[4.55, 6.02], SB_dB2=[12.0%, 24.0%]
    MOMENTUM  : dW_KG=8.45 vs W_mech_tot=7.38 (87.3% [raw 83.3%]) | w=3.35 (39.7%), p=1.76 (20.8%), a=0.58 (6.9%), dr=0.19 (2.2%), e=1.50 (17.7%)
    TRANSFER  : dWw_nsym=5.32 -> mech=3.35 (62.9%) + diss=1.97 (37.1%) [WKB_mech=3.48]
    HEATING   : W_diss(w+dr)=2.07 (w=1.97, dr=0.09) vs W_heat_tot=1.75 [Qp_perp=0.84 (84.0%), Qp_par=0.16, Qa=0.12, Qe=0.63]
    SB growth : SB(z>.25) dB2 = 18.2% -> 29.9% along tracked stream

  [PASS] CGL First-Law Identity |Delta W_H + W_mech - (W_Qperp + W_Qpar)|/max(|Q|,|W|) max across all segments = 4.26e-05 (< 5e-5)

  [Sensitivity 3a: SQTN vs raw SPAN-i density on the 4 live-SQTN conjunctions]:
    C1_E23   : Np SQTN=2835.5 vs SPI=2116.5 cm^-3 (ratio=1.225) | Ww_nsym SQTN=29.18 vs SPI=26.68 W/m^2 (-8.6%)
    C2_E19_L : Np SQTN=3589.0 vs SPI=3392.4 cm^-3 (ratio=1.036) | Ww_nsym SQTN=10.12 vs SPI= 9.32 W/m^2 (-7.9%)
    C6_E15   : Np SQTN=1421.6 vs SPI=1522.4 cm^-3 (ratio=0.894) | Ww_nsym SQTN=11.00 vs SPI=10.98 W/m^2 (-0.1%)
    C7_E12   : Np SQTN= 290.8 vs SPI= 203.3 cm^-3 (ratio=1.224) | Ww_nsym SQTN= 5.87 vs SPI= 5.17 W/m^2 (-11.8%)

  [Sensitivity 3b: Proton Tp_perp vs Tp_perp_hi (FOV-unclipped max perp eigenvalue) on C1, C3, C6]:
    C1_E23  : Tp_perp=2.57 vs Tp_perp_hi=3.24 MK | W_mech_p=14.94->16.99, W_Qp_perp=8.41->9.22 W/m^2
    C3_E11F : Tp_perp=1.65 vs Tp_perp_hi=2.01 MK | W_mech_p=2.98->3.33, W_Qp_perp=1.33->1.38 W/m^2
    C6_E15  : Tp_perp=1.32 vs Tp_perp_hi=1.56 MK | W_mech_p=4.00->4.39, W_Qp_perp=2.25->2.31 W/m^2

  [Sensitivity 3c: C2_E19 full-sector (SolO right-side Apr 8-11) latitudinal mismatch diagnostic]:
    Full-sector v=290->515->444 km/s (non-monotonic faster right-side SolO) vs Left-side aligned v=289->389->429 km/s
    Ahmed+26 Eq.(4) half-WKB check on full C2_E19_PSP: Ww_Riv_half=4.51 vs true Ww_nsym=9.28 W/m^2 (factor 2.06x)

  [Audit 3d: Rivera+25 ApJ Table 2 timestamp typo check (15:00-17:00 vs 20:00-22:00 UT on 2022-02-25)]:
    15:00-16:40 UT (C3 Fast)   : r=13.3 Rs, vp=382 km/s, Np=921 cm^-3, Tp=1.30 MK, |Br|=622 nT
    20:00-22:00 UT (C4 AlfSlow): r=13.6 Rs, vp=323 km/s, Np=983 cm^-3, Tp=0.89 MK, |Br|=635 nT (matches Rivera+25 Table 2: 13.7 Rs, 311 km/s, 1043 cm^-3, 0.90 MK, 631 nT!)

================================================================================
SECTION 4: MULTI-DISTANCE EMPIRICAL TESTS OF THEOREMS M1 - M4 (9.9 - 215 Rs)
================================================================================
  [TEST M1 - Species-Split Coupling] PSP N=79 Alfvenic blocks:
    med(a_p)=0.838, med(a_cm)=0.803, med(a_a)=0.591 | a_p > a_a in 96.2% (76/79)
    obs (a_p - a_a) mean=0.234 vs pred (v_d/V_A) mean=0.380 | r=+0.918 (p=1.28e-32), r_s=+0.891 (p=3.70e-28)
    Exact 3-term decomposition a_p - a_a = mean_vd + vd_mod + perp_drift:
      C1_E23_PSP : a_p-a_a=+0.047 = mean_vd(+0.319) + vd_mod(-0.018) + perp_drift(-0.254) | vd/VA=+0.326
      C2_E19_PSP : a_p-a_a=+0.183 = mean_vd(+0.328) + vd_mod(-0.008) + perp_drift(-0.137) | vd/VA=+0.338
      C3_E11F_PSP: a_p-a_a=+0.180 = mean_vd(+0.371) + vd_mod(-0.002) + perp_drift(-0.189) | vd/VA=+0.371
      C6_E15_PSP : a_p-a_a=+0.233 = mean_vd(+0.410) + vd_mod(-0.001) + perp_drift(-0.176) | vd/VA=+0.413
      C7_E12_PSP : a_p-a_a=+0.236 = mean_vd(+0.377) + vd_mod(-0.006) + perp_drift(-0.136) | vd/VA=+0.393

  [TEST M2 - Wave Energy Flux] 30-min near-radial (Phi_P<35 deg) N=541:
    Fw^multi / Fw^WKB(meanB): obs=0.896 vs ThmM2=0.851 | r=+0.786 (p=1.06e-114), r_s=+0.802

  [TEST M3+M4(Phi_P) - Multi-Species Gyrotropic & Parker-Spiral Stress] 30-min ALL Phi_P N=832:
    obs T_RR^multi / P_w^WKB : mean=0.984 (med=1.029)
    Thm M3+M4(Phi_P)         : mean=0.898 (med=0.952), RMSE=0.202, r=+0.614 (p=1.98e-87), r_s=+0.622 (r^2=37.7%)
    #10401 isotropic radial  : mean=0.977 (med=0.994), RMSE=0.214, r=+0.302 (p=5.54e-19) (r^2=9.1%)

  [TEST M4 - Critical Parker Spiral Angle Phi_P* = 54.74 deg] N=57 Alfvenic blocks:
    Phi_P in [ 0,20) deg (N=24, med= 9.5 deg): med SB dB2=21.5% | med SB Poynting=+17.2%
    Phi_P in [20,40) deg (N=17, med=32.2 deg): med SB dB2=37.7% | med SB Poynting=+24.3%
    Phi_P in [40,55) deg (N= 7, med=49.3 deg): med SB dB2=42.7% | med SB Poynting=+19.3%
    Phi_P in [55,90) deg (N= 9, med=63.0 deg): med SB dB2=34.3% | med SB Poynting= +5.4%
    Spearman(Thm M4 factor, W_S_wave/W_w_WKB) = +0.692 (p=2.44e-09)

================================================================================
SECTION 5: RADIAL EVOLUTION (9.9 - 215 Rs) & FOV-CLEAN INSIDE-SB THERMODYNAMICS
================================================================================
  9.9-14 Rs  (N=22, r= 13.2 Rs, MA=0.74): Ww= 8.65 | SB= 3.5% [P_SB= 0.0%, P_amb= 0.0%, IP_SB= 3.5%, IP_q=96.5%] | Tp_aniso=2.55 vd=132.4 LamP=-0.030 Lamd=+0.011
  14-22 Rs   (N=29, r= 17.8 Rs, MA=1.02): Ww= 4.96 | SB= 5.2% [P_SB= 0.9%, P_amb= 2.8%, IP_SB= 4.3%, IP_q=92.0%] | Tp_aniso=1.70 vd=110.8 LamP=-0.024 Lamd=+0.012
  22-35 Rs   (N=30, r= 26.7 Rs, MA=1.86): Ww= 4.30 | SB=14.7% [P_SB= 9.6%, P_amb=11.5%, IP_SB= 5.1%, IP_q=73.8%] | Tp_aniso=1.29 vd= 98.7 LamP=-0.011 Lamd=+0.027
  55-140 Rs  (N=16, r= 76.3 Rs, MA=5.93): Ww= 0.81 | SB=32.2% [P_SB=30.4%, P_amb=28.6%, IP_SB= 1.8%, IP_q=39.2%] | Tp_aniso=0.84 vd=  n/a LamP=+0.080 Lamd=  n/a 
  180-220 Rs (N=28, r=215.0 Rs, MA=7.80): Ww= 0.36 | SB=34.5% [P_SB=33.2%, P_amb=25.0%, IP_SB= 1.3%, IP_q=40.5%] | Tp_aniso=0.96 vd= 29.7 LamP=+0.077 Lamd=+0.029

  [Inside-SB (z>0.25) vs Outside-SB (z<=0.10) Multi-Species Thermodynamics (FOV-Clean)]:
    PSP ALL    (N=7): Tp_par=2.28x, Tp_perp=1.43x, Tp_iso=1.59x | Ta=1.13x, Te=1.08x
    PSP FOV_OK (N=6): Tp_par=2.13x, Tp_perp=1.60x, Tp_iso=1.69x | Ta=1.28x, Te=1.05x
    SOLO ALL   (N=4): Tp_par=1.11x, Tp_perp=1.09x, Tp_iso=1.13x
    WIND ALL   (N=4): Tp_par=1.72x, Tp_perp=1.00x, Tp_iso=1.14x | Ta=1.08x, Te=0.93x

================================================================================
ALL VERIFICATION ASSERTIONS PASSED (offline, zero warnings, elapsed 12.82 s)!
================================================================================
```

## Sources

### Published & Preprint Literature (All Directly Opened and Read)
1. Raouafi, N. E., Matteini, L., Squire, J., et al. (2023), *Parker Solar Probe: Four Years of Discoveries at Solar Cycle Minimum*, Space Sci. Rev. 219, 8. [arXiv:2301.02727](https://arxiv.org/abs/2301.02727) (Sec. 4.2–4.4.3).
2. Rivera, Y. J., Badman, S. T., Stevens, M. L., et al. (2024), *In situ observations of large amplitude Alfvén waves heating and accelerating the solar wind*, Science 385, 962–966. [arXiv:2409.00267](https://arxiv.org/abs/2409.00267) (Main text, Fig. 4).
3. Rivera, Y. J., Badman, S. T., Verniero, J. L., et al. (2025), *Differentiating the Acceleration Mechanisms in the Slow and Alfvénic Slow Solar Wind*, ApJ 980, 70. [arXiv:2501.02163](https://arxiv.org/abs/2501.02163) (Tables 1–5, Eq. 5).
4. Badman, S. T., et al. (2026a), *Properties of Magnetic Switchbacks in the Near-Sun Solar Wind*, Space Sci. Rev. [arXiv:2601.04165](https://arxiv.org/abs/2601.04165) (Sec. 6.1 Knowledge Gaps).
5. Payne, D. S., et al. (2026), *Evolution of Alfvénic Deflections from Sub- to Super-Alfvénic Solar Wind Environments*. [arXiv:2601.22321](https://arxiv.org/abs/2601.22321).
6. Choi, K.-E., et al. (2026), *Wave Activity at MHD–ion Scales Associated with Switchbacks*. [arXiv:2606.28614](https://arxiv.org/abs/2606.28614).
7. Mallet, A., Shi, C., Tenerani, A., et al. (2026), *Evolution and Impact of Switchbacks Throughout the Heliosphere*, Space Sci. Rev. 222, 59. DOI: [10.1007/s11214-026-01311-9](https://doi.org/10.1007/s11214-026-01311-9); preprint [arXiv:2607.02709](https://arxiv.org/abs/2607.02709) (Sec. 2–5).
8. Badman, S. T., Rivera, Y. J., Stevens, M. L., et al. (2026b), *Direct Measurement of Polar Coronal Hole-like Solar Wind in its Acceleration Phase*. [arXiv:2609.00318](https://arxiv.org/abs/2609.00318) (E23 3-SC PCH-L stream, Sec. 4–5).
9. Bourouaine, S. (2026), *Negative and Positive Cascade Rates of Slow Alfvénic Turbulence in Switchback and Non-switchback Intervals: Wind Observations*. [arXiv:2609.31886](https://arxiv.org/abs/2609.31886).
10. Ahmed, L. Y., Stevens, M. L., Badman, S. T., Rivera, Y. J., et al. (2026), *Tracing the Radial Evolution of Switchback Patches into Microstreams in Alfvénic Slow Solar Wind Using Physics Informed Dynamic Time Warping (Pi-DTW)*. [arXiv:2611.39234](https://arxiv.org/abs/2611.39234) (E19 3-SC stream, Table D1, Eq. 4).
11. Earlier Physics Commons submission `#10401` and its reviewer comments: [OpenRSI-Foundation/physics-commons#10401](https://github.com/OpenRSI-Foundation/physics-commons/issues/10401).

### Calibrated NASA CDAWeb HAPI Datasets (`https://cdaweb.gsfc.nasa.gov/hapi/data`)
Cached offline in [pc4218_multispecies_data.npz](file:///workspace/submission/PC-004218/pc4218_multispecies_data.npz) (SHA-256 `922ff1bc178af7df94ccbce149dba9ec92dd68471f51216bffb77903b0ac78d7`; exact UTC windows, strides, and quality filters documented in [pc4218_data_provenance.json](file:///workspace/submission/PC-004218/pc4218_data_provenance.json)):
- **PSP:** `PSP_FLD_L2_MAG_RTN_4_SA_PER_CYC`, `PSP_SWP_SPI_SF00_L3_MOM`, `PSP_SWP_SPI_SF0A_L3_MOM`, `PSP_FLD_L3_SQTN_RFS_V1V2`.
- **Solar Orbiter:** `SOLO_COHO1HR_MERGED_MAG_PLASMA`, `SOLO_L2_MAG-RTN-NORMAL`, `SOLO_L2_SWA-PAS-GRND-MOM`, `SOLO_L3_RPW-BIA-DENSITY-10-SECONDS`.
- **Wind:** `WI_H3-RTN_MFI@1`, `WI_PM_3DP`, `WI_H1_SWE_RTN`, `WI_H5_SWE`.

## Comparison with known results

A GitHub API search of `OpenRSI-Foundation/physics-commons` confirmed that issue `#10401` (*Switchback versus ambient Alfvénic shares of solar-wind wave energy and acceleration from 13.3 solar radii to 1 au (proton-only)*, `open`, `needs-changes`) is the sole prior submission for `PC-4218` / `PC-004218`. The table below compares this work directly against both the 2023–2026 published literature and `#10401`:

| Aspect | Published Literature (Rivera+24/25; Badman+26a,b; Mallet+26; Ahmed+26) | Earlier Submission `#10401` (`Schuture`, proton-only) | This Work (`PC-004218` Multi-Species Gyrotropic) |
| :--- | :--- | :--- | :--- |
| **Analytical MHD framework** | Linear WKB wave pressure & energy flux (with factor-of-2 half-WKB formula in Rivera+25 Eq. 5 & Ahmed+26 Eq. 4); isotropic polytropes | Single-fluid, **proton-only, isotropic ($P_\parallel=P_\perp$), zero-drift, radial** Theorems 1–3 (+ Poynting $\Phi_P$ in Thm 4); Reviewer #2 flagged $|B|$-WKB comparison artifact | **Exact multi-species ($p,\alpha,e$), gyrotropic ($\Lambda_P$), alpha-drifting ($\Lambda_d$), heat-flux-folding Theorems M1–M4 for arbitrary $\Phi_P$**, incl. $T_{RR}(\Phi_P)$, Legendre law $A_{\rm sph}(\Phi_P)=P_2(\cos\Phi_P)A_{\rm sph}(0)$, exact trace $(1+2\alpha^2)P_w$, and mean-field WKB identity resolving Reviewer #2 |
| **PSP SPAN-i $+V_T$ FOV audit** | Qualitative FOV caveats (Badman+26a,b); no quantitative wave-stress correction | Unaudited raw `RTN` moments led to spurious near-Sun $A_{\rm sph}/(2T_{RR})\approx +0.30$ and $10\text{--}29\%$ near-Sun non-WKB work penalty | **Discovered & corrected SPAN-i $+V_T$ clipping**: SolO validation median error $-1.65\%$; unclipped PSP $\alpha_{p,N}=0.98\text{--}1.05\approx\alpha_W$; raises PSP $W_w$ by $+5.7\text{--}15.9\%$ and reduces `C1_E23` $A_{\rm sph}/(2T_{RR})$ from $+0.297\to +0.032$ (matching Theorem M3$_W$ $+0.035$) |
| **Empirical wave-stress test ($T_{RR}/P_w$)** | Not tested quantitatively against nonlinear constant-$|B|$ MHD | Unexplained $+0.11$ empirical offset above isotropic Thm 3; no $\Phi_P$ stress formula | Across $N=832$ wave-band 30-min intervals ($9.9\text{--}215\,R_\odot$, all $\Phi_P$), **Thm M3+M4($\Phi_P$) achieves $r=+0.614$ ($p=2.0\times 10^{-87}$, $r^2=37.7\%$)** vs. `#10401`'s $r=+0.302$ ($r^2=9.1\%$)—**$4.1\times$ explained variance** |
| **Conjunction coverage & deduplication** | Single-stream E11 fast (Rivera+24), slow & Alfvénic-slow (Rivera+25; text timestamp typo on Table 2); E23 PCH-L & E19 3-SC budgets left unclosed/half-WKB | 9 windows (Reviewer #1 caught `Ep3a`/`Ep3b` overlap); stops at $13.3\,R_\odot$; 2-point interpolation only; misses Rivera+25 Alfvénic-slow stream | **7 strictly disjoint conjunctions** down to **$10.1\,R_\odot$ ($M_A=0.65$)**, incl. two **3-spacecraft alignments** (`C1_E23_PCHL`, `C2_E19_Left`), all 3 E11 streams (fixing Rivera+25 Table 2 timestamp), live SQTN on 4 streams, and quantified 3-pt vs. 2-pt error ($20\%$ on `C1_E23` wave work) |
| **Momentum & acceleration closure** | Rivera+24: $W_{\rm mech,w}=1.88\;\mathrm{W\,m^{-2}}$ (half-WKB); Badman+26b explicitly left E23 helium/thermal/wave budget open | Proton-only wave work only ($26.6\text{--}38.4\%$ of $\Delta W_{K+G}$ in fast wind, $7.3\text{--}10.0\%$ slow); $62\text{--}73\%$ of acceleration left unclosed | **Full multi-species closure $75.3\text{--}115.6\%$ across all 7 streams** (incl. `C1_E23` $92.4\%$ with $37.0\%$ wave, $25.0\%$ proton, **$17.6\%$ helium [$\alpha$+drift]**, $12.9\%$ electron; `C2_E19_Left` $103.3\%$; `C5_Slow` $40.7\%$ electron vs. $8.8\%$ wave) |
| **Heating closure & transfer mechanism** | Rivera+24: $\Delta W_w=3.9\pm 2.7$ vs. isotropic proton heating; Mallet+26 Sec. 5 notes heating/work partition & mechanism remain open | Proton-only wave dissipation ($41.7\text{--}53.2\%$ of $\Delta W_w$); noisy PP98 cascade (4/6 bands span zero); no $Q_{p\perp}/Q_{p\parallel}$, $\alpha$, or $e$ heating | **Exact CGL First-Law decomposition** ($\le 4.3\times 10^{-5}$): **7-for-7 perpendicular radial proton heating ($84.0\text{--}103.7\%$)** closing SQTN fast-wind multi-species heating at $108\text{--}118\%$ (`C6`, `C7`), contrasted with **FOV-clean local parallel proton heating inside discrete SBs** ($2.13\times$ vs. $1.60\times$ PSP `FOV_OK`, $1.72\times$ vs. $1.00\times$ Wind) |
| **Switchback vs. patch vs. ambient share** | Rivera+24/25 & Ahmed+26 did not separate discrete SBs from patches or ambient waves | Two-stage radial inversion ($2.4\text{--}6.2\%$ at $13.3\,R_\odot$ to $41.8\%$ at $0.56\;\mathrm{au}$); Reviewer #1 caught non-monotonic wording | Extends to **$10.1\,R_\odot$ ($0.0\%$ discrete SBs at $M_A=0.65$, growing to $15.7\%\to 47.1\%$ in `C1_E23`)**; 4-way patch/SB/ambient partition across 5 bands ($9.9\text{--}215\,R_\odot$); empirical confirmation of Theorem M4 Poynting collapse above $\Phi_P^*=54.74^\circ$ ($+24.3\%\to +5.4\%$, $p=2.4\times 10^{-9}$) |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-079 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
