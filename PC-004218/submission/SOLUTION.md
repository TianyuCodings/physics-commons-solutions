# Multi-Species Gyrotropic Switchback Dynamics, Arbitrary-Azimuth Parker-Spiral Wave Stress, Sub-Population Work Partition, and Momentum–Heating Closure from 10.1 to 215 Solar Radii

## Result

We establish four exact algebraic theorems (**Theorems M1–M4**) for finite-amplitude, constant-$|\mathbf{B}|$ spherically polarized Alfvénic/switchback fluctuations in a **multi-species ($p$, $\alpha$, $e$), gyrotropic ($P_{\parallel s}\neq P_{\perp s}$), alpha-proton differentially streaming ($\mathbf{v}_\alpha-\mathbf{v}_p = v_d\hat{\mathbf{b}}_{\rm out}$), heat-flux-carrying** solar wind at **arbitrary Parker spiral angle $\Phi_P$ and arbitrary azimuthal deflection distribution** (parameterized exactly by the azimuthal polarization anisotropy $\eta\in[-1,+1]$ and in-plane tangential skewness covariance $C_{12}\equiv\mathrm{Cov}(b_1,b_2)$ about the mean-field unit vector $\hat{\mathbf{e}}_1=\langle\hat{\mathbf{b}}_{\rm out}\rangle/|\langle\hat{\mathbf{b}}_{\rm out}\rangle|$), together with an exact steady-flux-tube Chew–Goldberger–Low (CGL) First-Law identity and an exact additive sub-population energy–momentum decomposition separating discrete switchbacks and switchback patches from surrounding fluctuations. We test all four theorems, audit PSP SPAN-i $+V_T$ heat-shield clipping and stress anisotropy, and close the multi-species momentum and anisotropic heating budgets across **7 strictly disjoint multi-spacecraft conjunctions** ($10.1\text{--}215\,R_\odot$, including two 3-spacecraft PSP–Solar Orbiter–Wind alignments reaching deep sub-Alfvénic wind at $M_A = 0.65$) and **125 single-sector Alfvénic radial-survey blocks** ($832$ wave-band 30-min intervals) built from 12 calibrated NASA CDAWeb datasets.

### Principal Quantitative Findings

1. **Exact Multi-Species Gyrotropic & Arbitrary-Azimuth Parker-Spiral Theorems (M1–M4, proved with zero-rounding rational arithmetic):**
   With total mass density $\rho=\rho_p+\rho_\alpha$, mass fractions $f_p,f_\alpha$, $V_A=B_0/\sqrt{\mu_0\rho}$, dimensionless pressure anisotropy $\Lambda_P\equiv\frac{\mu_0}{B_0^2}\sum_{s=p,\alpha,e}(P_{\parallel s}-P_{\perp s})$, alpha-drift parameter $\Lambda_d\equiv f_p f_\alpha(v_d/V_A)^2$, and $\Lambda\equiv\Lambda_P+\Lambda_d$:
   - **Species-split switchback velocity coupling (Theorem M1):** Motional $\mathbf{E}=-\mathbf{v}_e\times\mathbf{B}=-\mathbf{v}_{\rm cm}\times\mathbf{B}$ and Poynting flux $S_R(z)=4\rho V_A^2(v_0+\alpha V_A)z(1-z)$ are invariant to field-aligned drift $v_d$, whereas proton and alpha velocity couplings split identically as $\alpha_p = \alpha + f_\alpha(v_d/V_A)$ and $\alpha_\alpha = \alpha - f_p(v_d/V_A)$ ($\alpha_p-\alpha_\alpha = v_d/V_A$). In the pointwise total radial energy flux $F_K+S_R+F_H+q_{e,R}$, the nonlinear $z(1-z)$ curvature $+4\rho V_A^2(1-\Lambda-\alpha^2)(v_0+\alpha V_A)z(1-z)$ vanishes identically at the **multi-species Walén equilibrium** $\alpha_W=\sqrt{1-\Lambda_P-\Lambda_d}$.
   - **Multi-species wave energy flux & resolution of mean-field WKB (Theorem M2):** For radial background ($\Phi_P=0$),
     $$F_w^{\rm multi} = 2\rho V_A^2\Bigl[(2+\alpha^2-2\Lambda)\bar{v}_{\rm cm}\bar{z}(1-\bar{z}) + 2\alpha(1-\Lambda)\bar{V}_{A,R}\bar{z}(1-\bar{z}) - 2(1-\Lambda-\alpha^2)(\bar{v}_{\rm cm}+\alpha\bar{V}_{A,R})\mathrm{Var}(z)\Bigr] - \rho f_p f_\alpha(f_p-f_\alpha)v_d^3\bar{z}.$$
     At $\alpha=\alpha_W$, all $\mathrm{Var}(z)$ terms cancel identically, leaving $(1-\Lambda)(\tfrac{3}{2}\bar{v}_{\rm cm}+\alpha_W\bar{V}_{A,R})\langle|\delta\mathbf{B}|^2\rangle/\mu_0 - \rho f_p f_\alpha(f_p-f_\alpha)v_d^3\bar{z}$. Setting $\Lambda=0,\alpha=1$ yields exact equality with linear WKB evaluated at the **mean-field** Alfvén speed $\bar{V}_{A,R}=\langle B_R\rangle/\sqrt{\mu_0\rho}$, separating genuine multi-species/sub-Walén departures from the $+8\rho V_A^3\bar{z}^2(1-\bar{z})$ shift introduced when $|B|$-based $V_A$ is substituted into WKB.
   - **Generalized arbitrary-azimuth Parker-spiral wave stress tensor & anisotropy law (Theorem M3):** In the mean-field meridian orthonormal basis $(\hat{\mathbf{e}}_1,\hat{\mathbf{e}}_2,\hat{\mathbf{e}}_3)$ with $\hat{\mathbf{e}}_1=\langle\hat{\mathbf{b}}_{\rm out}\rangle/|\langle\hat{\mathbf{b}}_{\rm out}\rangle|$ (automatically enforcing balanced transverse deflections $\langle b_2\rangle=\langle b_3\rangle=0$), $\hat{\mathbf{R}}=\cos\Phi_P\,\hat{\mathbf{e}}_1+\sin\Phi_P\,\hat{\mathbf{e}}_2$ ($\hat{\mathbf{e}}_2$ in the $(\hat{\mathbf{R}},\hat{\mathbf{e}}_1)$ Parker-spiral plane, $\hat{\mathbf{e}}_3\perp\hat{\mathbf{R}}$ normal to it), azimuthal polarization anisotropy $\eta\equiv\langle b_2^2-b_3^2\rangle/\langle b_2^2+b_3^2\rangle\in[-1,+1]$ ($\eta=+1$ purely in-plane, $\eta=0$ azimuthally uniform, $\eta=-1$ purely normal), and in-plane tangential skewness $C_{12}\equiv\mathrm{Cov}(b_1,b_2)=-2\,\mathrm{Cov}(z,b_2)$, the exact 3D wave stress tensor is:
     $$\mathbf{T}^{\rm wave,multi} = P_w^{\rm WKB}\bigl(\mathbf{I}-2\Lambda\,\hat{\mathbf{e}}_1\hat{\mathbf{e}}_1\bigr) - \rho V_A^2\bigl(1-\Lambda-\alpha^2\bigr)\,\mathrm{Cov}(\hat{\mathbf{b}}_{\rm out},\hat{\mathbf{b}}_{\rm out}).$$
     Its trace $\mathrm{Tr}(\mathbf{T}^{\rm wave,multi})\equiv(1+2\alpha^2)P_w^{\rm WKB}$ is strictly invariant to $(\Phi_P,\eta,C_{12},\Lambda,\mathrm{Var}(z))$, while its radial component and spherical anisotropy generalize the axisymmetric ($\eta=C_{12}=0$) formulas identically to:
     $$T_{RR}^{\rm wave,multi}(\Phi_P,\eta,C_{12}) = T_{RR}^{\rm axi}(\Phi_P) - \rho V_A^2\bigl(1-\Lambda-\alpha^2\bigr)\Bigl[\tfrac{1}{2}\eta\sin^2\Phi_P\,\langle\sin^2\theta\rangle + C_{12}\sin(2\Phi_P)\Bigr],$$
     $$A_{\rm sph}^{\rm multi}(\Phi_P,\eta,C_{12}) = P_2(\cos\Phi_P)\,A_{\rm sph}^{\rm axi}(0) - \tfrac{3}{2}\rho V_A^2\bigl(1-\Lambda-\alpha^2\bigr)\Bigl[\eta\sin^2\Phi_P\,\langle\sin^2\theta\rangle + 2C_{12}\sin(2\Phi_P)\Bigr],$$
     where $\langle\sin^2\theta\rangle=4[\bar{z}(1-\bar{z})-\mathrm{Var}(z)]$. The Legendre scaling $A_{\rm sph}^{\rm axi}(\Phi_P)=P_2(\cos\Phi_P)A_{\rm sph}^{\rm axi}(0)$ holds **either** for azimuthally uniform/symmetric deflections ($\eta=C_{12}=0$) **or** at multi-species Walén equilibrium ($\alpha=\alpha_W$, where all $\mathrm{Var}(z)$, $\eta$, and $C_{12}$ terms cancel identically, leaving $T_{RR}|_W=(1-2\Lambda\cos^2\Phi_P)P_w^{\rm WKB}$ and $A_{\rm sph}|_W=-4\Lambda P_2(\cos\Phi_P)P_w^{\rm WKB}$). For sub-Walénic deflections ($\alpha\neq\alpha_W$), azimuthal polarization strongly modulates $T_{RR}/P_w^{\rm WKB}$: at $V_A=1, \alpha=0.8, \Lambda=0, \Phi_P=1.2\;\mathrm{rad}, C_{12}=0$, $T_{RR}/P_w^{\rm WKB}$ spans **$0.375$** (in-plane, $\eta=+1$) to **$1.000$** (normal, $\eta=-1$) around $0.687$ (axisymmetric, $\eta=0$) at $r_v\equiv\mathrm{Var}(z)/[\bar{z}(1-\bar{z})]=0$, and **$0.454$** (in-plane), **$0.720$** (axisymmetric), **$0.986$** (normal) at $r_v=0.15$.
   - **Generalized arbitrary-azimuth Poynting, anisotropic enthalpy, and electron heat-flux laws (Theorem M4):** For any balanced distribution ($\langle b_2\rangle=\langle b_3\rangle=0$),
     $$\langle S_R\rangle = \rho V_A^2 v_0\sin^2\Phi_P + \tfrac{1}{2}\rho V_A^2\langle\sin^2\theta\rangle\Bigl[2\alpha V_A\cos\Phi_P + v_0\bigl((3+\eta)\cos^2\Phi_P-(1+\eta)\bigr)\Bigr] - \rho V_A^2 C_{12}\sin\Phi_P(2v_0\cos\Phi_P+\alpha V_A),$$
     with the exact opposite sign on the $v_0$-convective and $C_{12}$ switchback terms in $\langle\Delta P(\hat{\mathbf{b}}_{\rm out}\cdot\mathbf{v}_{\rm cm})\hat{b}_R\rangle$, and $\langle q_{e,R}\rangle = q_{e\parallel}(1-2\bar{z})\cos\Phi_P$ (exact for arbitrary $\eta,C_{12}$). The convective switchback Poynting and anisotropic-enthalpy terms flip sign at the **polarization-dependent critical Parker angle**:
     $$\Phi_P^*(\eta) = \arccos\!\sqrt{\frac{1+\eta}{3+\eta}} \in [45^\circ, 90^\circ],$$
     yielding $54.7356^\circ$ for uniform azimuth ($\eta=0$), **$45.00^\circ$** for purely in-plane Parker-spiral deflections ($\eta=+1$, the limit favored by expanding-box theory; Squire et al. 2022, `arXiv:2205.09455`), and **$90.00^\circ$** for purely normal deflections ($\eta=-1$).

2. **PSP SPAN-i $+V_T$ Heat-Shield Clipping Audit & Exact Zero-Residual Stress-Anisotropy Decomposition:**
   Across 6 unclipped Solar Orbiter windows, $N$-axisymmetric velocity reconstruction reproduces true 3D $W_w^{\rm multi}$ to median error **$-1.65\%$** (range $[-3.3\%,+1.0\%]$). On all 6 PSP Alfvénic conjunction windows ($10.1\text{--}25.1\,R_\odot$), tangential coupling $\alpha_{p,T}=0.53\text{--}0.79$ is systematically clipped by the heat-shield FOV whereas out-of-ecliptic $\alpha_{p,N}=0.98\text{--}1.05$ ($\alpha_{{\rm cm},N}=0.95\text{--}1.04$) lies close to $\alpha_W=1.01\text{--}1.02$, raising empirical PSP wave energy fluxes by **$+5.7\%$ to $+15.9\%$** ($25.18\to 29.18\;\mathrm{W\,m^{-2}}$ at $10.1\,R_\odot$; $7.09\to 8.00\;\mathrm{W\,m^{-2}}$ at $13.3\,R_\odot$). However, correcting $+V_T$ clipping **reduces but does not eliminate** the spherical stress anisotropy $A_{\rm sph}/(2T_{RR})$ in general: it removes $24\%\text{--}85\%$ of the raw value (dropping `+0.297..+0.418` to `+0.032..+0.333`), agreeing with the Walén prediction `M3_W` ($+0.028\text{--}+0.064$) **only on `C1_E23_PSP`** (`+0.032` `2NN` / `+0.044` `rec` vs. `+0.035`), while remaining at **`+0.093` to `+0.333`** on the other five PSP windows. An exact zero-residual decomposition identifies three distinct causes of this remaining $+0.093\text{--}+0.333$:
   - **(i) Finite sub-Walénic $\alpha_{{\rm cm},N}<\alpha_W$ in Generalized Theorem M3:** On `C7_E12_PSP` (SQTN, $25.1\,R_\odot$), $\alpha_{{\rm cm},N}=0.95<\alpha_W=1.01$ raises the theoretical prediction from `M3_W=+0.028` to `M3_gen=+0.111` (scaled `+0.098`), matching the corrected observation (`rec=+0.093`, `2NN=+0.103`).
   - **(ii) Genuine physical non-Alfvénic radial velocity variance** ($2\rho(\langle\delta v_R^2\rangle-\alpha_N^2\langle\delta b_R^2\rangle)/(2T_{RR})$): On the SQTN-calibrated multi-hour windows `C2_E19_PSP` (10.5 h) and `C6_E15_PSP` (8.0 h), real non-Alfvénic radial speed variations contribute **`+0.114`** and **`+0.216`** above `M3_gen` (`+0.074` and `+0.109`), just as unclipped Solar Orbiter PAS windows exhibit real non-Alfvénic radial terms of `+0.052` to `+0.529`.
   - **(iii) Secondary SPAN-i density-FOV anti-correlation on non-SQTN E11 (`C3_E11F`, `C4_E11A`):** Without live SQTN density, raw SPAN-i `Np_spi` drops during large transverse deflections (`r(Np, dv_N^2) = -0.365` on `C3_E11F`), injecting a spurious density–$v^2$ covariance of **`+0.167`** (`C3_E11F`) and **`+0.074`** (`C4_E11A`) (reproduced directly when the 4 SQTN windows are downgraded to raw SPAN-i density, whereas SQTN windows have negligible covariance `-0.028` to `-0.006`).

3. **Full Multi-Species Momentum Closure (75.3–115.6%) and Anisotropic Heating Partition Across 7 Disjoint Conjunctions ($10.1\text{--}215\,R_\odot$):**
   Enforcing steady flux-tube continuity and the exact spiral mirror force $-(P_{\perp s}-P_{\parallel s})\,d\ln B/dr$ satisfies the CGL First-Law identity $\Delta W_{H,s}+W_{{\rm mech},s}=W_{Q,s\perp}+W_{Q,s\parallel}$ to $\le 4.26\times 10^{-5}$ on every segment.
   - **Deep sub-Alfvénic fast stream (`C1_E23_PCHL_Triple`, $10.1\to 62.4\to 215\,R_\odot$, $M_A=0.65$, $v=505\to 743\to 801\;\mathrm{km\,s^{-1}}$):** 3-point closure achieves **$92.4\%$** ($55.18$ vs. $\Delta W_{K+G}=59.71\;\mathrm{W\,m^{-2}}$; $\alpha_{\rm mid}\in[0.85,1.11]$ sensitivity $[89.8\%,97.3\%]$): **wave stress $37.0\%$** ($22.08$ of $\Delta W_w=27.93\;\mathrm{W\,m^{-2}}$), **proton CGL $25.0\%$** ($14.93$), **helium ($13.4\%$ alpha CGL $7.98$ + $4.2\%$ drift $2.48$ = $17.6\%$, $10.46\;\mathrm{W\,m^{-2}}$)**, and **electron/ambipolar $12.9\%$** ($7.69$).
   - **Aligned 3-spacecraft Alfvénic-slow stream (`C2_E19_AlfSlow_Left_Triple`, $11.5\to 75.3\to 215\,R_\odot$, $v=289\to 389\to 429\;\mathrm{km\,s^{-1}}$):** 3-point closure achieves **$103.3\%$** ($17.80$ vs. $17.24\;\mathrm{W\,m^{-2}}$): wave $34.7\%$, proton $21.6\%$, alpha+drift $9.6\%$, electron $37.4\%$; total wave loss splits $61.6\%$ work ($5.98$) + $38.4\%$ dissipation ($3.73\;\mathrm{W\,m^{-2}}$).
   - **SQTN fast streams (`C6_E15`, `C7_E12`) & E11 benchmarks (`C3_Fast`, `C4_AlfSlow`, `C5_Slow`):** Momentum closes at $86.1\%$, $87.3\%$, $115.6\%$, $79.8\%$, and $75.3\%$. Total wave work supplies $32.6\text{--}46.6\%$ of $\Delta W_{K+G}$ in fast streams, $22.8\text{--}34.7\%$ in Alfvénic-slow streams, and $8.8\%$ in non-Alfvénic slow wind (`C5`, where electrons supply $40.7\%$). On SQTN fast streams `C6` and `C7`, total wave+drift dissipation ($4.35$ and $2.07\;\mathrm{W\,m^{-2}}$) closes total multi-species CGL heating ($4.03$ and $1.75\;\mathrm{W\,m^{-2}}$) at **$108\%$ and $118\%$**. Across all 7 streams, total radial proton CGL heating is **$84.0\text{--}103.7\%$ perpendicular** ($W_{Q,p\perp}\gg W_{Q,p\parallel}\approx 0$), and total wave energy loss splits into **$44.6\text{--}79.1\%$** mechanical work and **$20.9\text{--}55.4\%$** dissipation.

4. **Explicit Switchback / Patch vs. Ambient Partition of Wave Energy Flux, Acceleration Work, and Cross-Population Transfer (and Limits on Heating Attribution):**
   Using exact additive pointwise partitioning ($X \equiv X^{\rm sub} + X^{\rm comp}$ to $<10^{-9}$) for discrete switchbacks ($z>0.25$, plus threshold sensitivity $z>0.15$ and $z>0.50$) and 10-min switchback patches ($\langle z\rangle_{10\min}>0.10$) across all 7 conjunctions:
   - **Acceleration work ($W_{\rm mech,w}^{\rm sub}$):**
     - On the **six streams starting inside/near the Alfvén surface** ($10.1\text{--}13.6\,R_\odot$, `C1`–`C6`), even though discrete-SB magnetic energy grows to $4.5\text{--}47.1\%$ downstream ($T_{RR}^{\rm SB}/T_{RR}=3.7\text{--}68.2\%$ downstream), radial wave stress $T_{RR}(r)$ is steeply concentrated at small $r$ where discrete SBs carry $0.0\text{--}8.5\%$ of $W_w$ ($0.0\text{--}14.3\%$ of $T_{RR}$) and patches carry $0.0\%$. Explicitly integrating the sub-population stress yields local force-weighted shares of **$1.3\text{--}18.4\%$** of $W_{\rm mech,w}$ for discrete SBs ($z>0.25$; conservative divergence **$0.4\text{--}13.4\%$**; step-function interpolation upper envelope up to **$3.6\text{--}37.6\%$**; **$0.3\text{--}6.4\%$** of total $\Delta W_{K+G}$) and **$8.4\text{--}29.9\%$** of $W_{\rm mech,w}$ for 10-min patches (div **$1.5\text{--}16.8\%$**; envelope up to **$22.7\text{--}75.0\%$**; **$1.4\text{--}10.4\%$** of $\Delta W_{K+G}$). Specifically, on `C1_E23` ($10.1\to 215\,R_\odot$, downstream SB $|\delta\mathbf{B}|^2=47.1\%$), discrete SBs supply **$8.4\%$** ($1.86\;\mathrm{W\,m^{-2}}$, envelope $[3.1\%,16.4\%]$; div $1.8\%$) and patches supply **$15.2\%$** ($3.35\;\mathrm{W\,m^{-2}}$, envelope $[5.7\%,28.9\%]$; div $5.5\%$) of $W_{\rm mech,w}=22.08\;\mathrm{W\,m^{-2}}$.
     - On the **super-Alfvénic stream starting at $25.1\,R_\odot$ (`C7_E12`, $M_A=1.32$)**, where switchbacks ($19.8\%$ of $W_w$, $30.9\%$ of $T_{RR}$) and patches ($30.6\%$ of $W_w$, $37.8\%$ of $T_{RR}$) are already mature upstream, discrete SBs supply **$14.8\%$** ($0.50\;\mathrm{W\,m^{-2}}$, tight envelope $[12.0\%,16.3\%]$; div **$18.5\%$**) and patches supply **$31.9\%$** ($1.07\;\mathrm{W\,m^{-2}}$, envelope $[29.0\%,37.2\%]$; div **$31.1\%$**) of $W_{\rm mech,w}=3.35\;\mathrm{W\,m^{-2}}$ ($5.9\%$ and $12.6\%$ of $\Delta W_{K+G}$), and **$20.6\%$** (SB) / **$29.7\%$** (patch) of $\Delta W_w=5.32\;\mathrm{W\,m^{-2}}$.
     - Across all 7 streams, threshold sensitivity shows full polarity reversals ($z>0.50$) contribute only **$0.0\text{--}4.0\%$** of local $W_{\rm mech,w}$ (div $0.0\text{--}3.3\%$), whereas lower-threshold deflections ($z>0.15$) contribute **$9.3\text{--}31.5\%$** (div $2.4\text{--}38.1\%$).
   - **Heating / dissipation & cross-population transfer degeneracy:** Because ambient Alfvénic waves dynamically steepen into switchbacks ($\mathcal{T}_{\rm amb\to SB}>0$) and switchbacks can erode back into ambient fluctuations ($\mathcal{T}_{\rm amb\to SB}<0$), two-/three-spacecraft flux-tube budgets determine **only the combined difference** $\Delta W_w^{\rm sub} - W_{\rm mech,w}^{\rm sub} \equiv W_{\rm diss,w}^{\rm sub} - \mathcal{T}_{\rm amb\to sub}$, **not** $W_{\rm diss,w}^{\rm sub}$ alone. On `C1`–`C6`, negative net residuals ($-2.45$ to $-0.03\;\mathrm{W\,m^{-2}}$ for SBs on 5/6 streams; $-4.22$ to $-0.15\;\mathrm{W\,m^{-2}}$ for patches on all 6) establish strictly positive lower bounds on net ambient$\to$switchback energy transfer (e.g. $\mathcal{T}_{\rm amb\to SB}\ge +2.45\;\mathrm{W\,m^{-2}}$ and $\mathcal{T}_{\rm amb\to patch}\ge +4.22\;\mathrm{W\,m^{-2}}$ on `C1_E23`), while leaving the direct in-SB vs. ambient dissipation split $W_{\rm diss,w}^{\rm SB}/W_{\rm diss,w}$ undetermined from endpoint budgets alone. Likewise, the observed inside-vs.-outside proton temperature enhancements ($T_{p\parallel,\rm in}/T_{p\parallel,\rm out}=2.13\times$ vs. $T_{p\perp,\rm in}/T_{p\perp,\rm out}=1.60\times$ on PSP `FOV_OK`, $1.11\times$ vs. $1.09\times$ on SolO, $1.72\times$ vs. $1.00\times$ on Wind) are **local thermodynamic contrasts**, not heating rates, and do not establish switchbacks as local dissipation structures.

5. **Multi-Distance Empirical Tests of Theorems M1–M4 & Squire+22 Azimuthal Polarization Audit ($9.9\text{--}215\,R_\odot$):**
   - **Theorem M1 ($N=79$ PSP blocks):** $\alpha_p>\alpha_\alpha$ in **$96.2\%$** ($76/79$) of blocks; $\alpha_p-\alpha_\alpha$ correlates with $v_d/V_A$ at **$r=+0.918$ ($p=1.28\times 10^{-32}$)**, $r_s=+0.891$.
   - **Theorem M2 ($N=541$ near-radial 30-min intervals, $\Phi_P<35^\circ$):** $F_w^{\rm multi}/F_w^{\rm WKB}(\bar{V}_{A,R})$ matches Theorem M2 at **$r=+0.786$ ($p=1.06\times 10^{-114}$)**, $r_s=+0.802$.
   - **Generalized Theorems M3 + M4($\Phi_P,\eta,C_{12}$) ($N=832$ ALL-$\Phi_P$ 30-min intervals):** Accounting for observed interval-by-interval azimuthal polarization ($\eta$ IQR $[-0.330,+0.248]$) and skewness ($C_{12}$) improves $T_{RR}^{\rm multi}/P_w^{\rm WKB}$ prediction from axisymmetric $r=+0.614$ ($r^2=37.7\%$, $\mathrm{RMSE}=0.202$) to **$r=+0.665$ ($p=3.59\times 10^{-107}$, $r_s=+0.647$, $r^2=44.2\%$, $\mathrm{RMSE}=0.192$)**—**$4.8\times$ the explained variance** of `#10401` ($r=+0.302$, $r^2=9.1\%$). In the high-spiral subset ($\Phi_{\rm mean}>30^\circ$, $N=326$) where $\sin^2\Phi_P$ amplifies azimuthal effects, generalized M3+M4 raises $r$ from $+0.450$ ($r^2=20.2\%$, $\mathrm{RMSE}=0.275$) to **$r=+0.569$ ($r^2=32.4\%$, $\mathrm{RMSE}=0.239$)**. The $+0.090$ mean excess (`obs 0.984` vs. `Gen 0.895`) is quantitatively accounted for by non-Alfvénic radial kinetic variance (`+0.087`, $r=+0.683$).
   - **Generalized Theorem M4 Wave Poynting ($N=57$ Alfvénic blocks):** Median discrete-SB wave Poynting share stays $+17.2\text{--}24.3\%$ for $\Phi_P<55^\circ$ and collapses to **$+5.4\%$** for $\Phi_P\in[55^\circ,90^\circ)$ even while SB $|\delta\mathbf{B}|^2$ remains $34.3\%$; including $(\eta,C_{12})$ raises Spearman correlation between the Theorem M4 factor and $W_{S,\rm wave}/W_{w,\rm WKB}$ from $+0.692$ ($p=2.44\times 10^{-9}$, med-$\Phi$ axisymmetric) and $+0.757$ ($p=9.38\times 10^{-12}$, mean-$\Phi$ axisymmetric) to **$r_s=+0.863$ ($p=6.08\times 10^{-18}$)**.
   - **Squire et al. (2022, `arXiv:2205.09455`) azimuthal polarization & tangential skewness audit ($N=125$ blocks):** Ensemble medians of $\eta$ are near zero across all three spacecraft (PSP $+0.029$, SolO $-0.023$, Wind $-0.005$) with broad interval-to-interval spread (IQRs $\sim[-0.37,+0.16]$); inside discrete switchbacks ($z>0.25$), PSP and SolO show positive tangential skewness toward $+\hat{\mathbf{R}}$ ($b_{T',\rm SB}=+0.177$ median / $+0.151$ mean on PSP; $+0.037$ median on SolO) and SolO shows modest in-plane preference ($\eta_{TN,\rm SB}=+0.085$ median / $+0.078$ mean), whereas at $1\;\mathrm{au}$ (Wind, $\Phi_{\rm mean}=44.5^\circ$) both disappear ($\eta_{TN,\rm SB}=-0.109$, $b_{T',\rm SB}=-0.017$), consistent with turbulent reflection weakening constant-$|B|$ skewness at large $\Phi_P$ (Squire et al. 2022, Sec. V.2).

## Claim

partial result

## Which open part

This work directly resolves four core open parts of **PC-004218** left open by Raouafi et al. (2023, Sec. 4.4.3), Rivera et al. (2024, 2025), Badman et al. (2026a, Sec. 6.1; 2026b, Sec. 4–5), Mallet et al. (2026, Sec. 5), Ahmed et al. (2026), and earlier submission `#10401`:

1. **Multi-species, gyrotropic, differential-streaming, arbitrary-$\Phi_P$ and arbitrary-azimuth switchback energetics and wave stress (Theorems M1–M4):** Generalizes single-fluid isotropic radial MHD (`#10401`) and axisymmetric Parker-spiral formulas to arbitrary azimuthal polarization $\eta\in[-1,+1]$ and tangential skewness $C_{12}$ about the mean field $\hat{\mathbf{e}}_1$, establishing exact 3D tensor stress, trace invariance, Walén azimuthal invariance, the generalized critical Parker angle $\Phi_P^*(\eta)=\arccos\sqrt{(1+\eta)/(3+\eta)}$, and empirical verification across $N=832$ wave-band intervals and $N=57$ Poynting blocks.
2. **Complete multi-species momentum and anisotropic CGL heating closure across fast, Alfvénic-slow, and slow streams down to $10.1\,R_\odot$ ($M_A=0.65$):** Quantifies simultaneously the contributions of Alfvénic wave stress, anisotropic proton and alpha thermal+mirror forces, alpha-proton drift relaxation, and electron/ambipolar pressure work—including the explicit Helium & multi-species energy budget left open by Badman et al. (2026b, `arXiv:2609.00318` Sec. 5) on the E23 3-spacecraft PCH-L stream and the factor-of-2 corrected 3-spacecraft E19 budget of Ahmed et al. (2026, `arXiv:2611.39234`).
3. **Explicit sub-population separation of wave energy flux, radial acceleration work, and cross-population transfer between discrete switchbacks, patches, and surrounding fluctuations:** Computes exact additive partitions ($z>0.25$, $z>0.15$, $z>0.50$, and 10-min patches) of $W_w$, $\Delta W_w$, and $W_{\rm mech,w}$ with conservative step-function interpolation envelopes, quantifying both the ambient dominance of near-Sun wave work on $10\text{--}14\,R_\odot$ starts ($81.6\text{--}98.7\%$ ambient vs. $1.3\text{--}18.4\%$ discrete SB; $8.4\text{--}29.9\%$ patch) and the substantial switchback/patch work share in mature super-Alfvénic wind (`C7_E12` from $25.1\,R_\odot$: $14.8\%$ SB, $31.9\%$ patch), while proving strictly positive ambient$\to$switchback cross-population energy transfer $\mathcal{T}_{\rm amb\to SB}$ along growing streams.
4. **Quantitative audit of PSP SPAN-i $+V_T$ heat-shield clipping and zero-residual decomposition of near-Sun wave-stress anisotropy:** Quantifies the $+5.7\text{--}15.9\%$ $+V_T$-clipping deficit in PSP $W_w$ and separates instrumental $+V_T$/density-FOV biases from genuine physical non-Alfvénic radial velocity variance and finite sub-Walénic departures in $A_{\rm sph}/(2T_{RR})$.

**What remains genuinely open (why `partial result`):**
- **Direct split of turbulent/dissipative heating $W_{\rm diss,w}$ between switchbacks and ambient fluctuations:** Two- and three-spacecraft endpoint budgets constrain only $W_{\rm diss,w}^{\rm sub}-\mathcal{T}_{\rm amb\to sub}$, leaving the direct in-SB dissipation rate entangled with unmeasured cross-population conversion $\mathcal{T}_{\rm amb\to SB}$. Resolving $W_{\rm diss,w}^{\rm SB}$ separately from $\mathcal{T}_{\rm amb\to SB}$ requires continuous radial tracking of switchback/ambient scale-to-scale cascade rates and local kinetic dissipation diagnostics.
- **Origin of local inside-SB temperature contrasts:** Inside-vs.-outside proton temperature ratios ($T_{p\parallel,\rm in}/T_{p\parallel,\rm out}=1.11\text{--}2.13\times$) are local thermodynamic contrasts, not heating rates; separating local dissipation from distinct coronal source plasma, velocity–temperature correlation, or shear modulation remains open (Badman et al. 2026a, Sec. 6.1).
- **Sub-$9.9\,R_\odot$ generation zone & missing multi-species moments:** In-situ measurements below $9.9\,R_\odot$ are not yet available; Solar Orbiter L2 SWA-PAS lacks live alpha moments and electron heat-flux tensors; PSP E11 (`C3`–`C5`) lacks live CDAWeb SQTN density; Wind 3DP `E_Q` is spacecraft-potential contaminated, deferring direct verification of Theorem M4's electron heat-flux folding $(1-2\bar{z})\cos\Phi_P$; and micro-scale kinetic partition among ion-cyclotron resonance, stochastic heating, Landau damping, and boundary reconnection requires full 3D VDF kinetic analysis.

## Derivation

### 1. Multi-Species Gyrotropic Constant-$|\mathbf{B}|$ Kinematics (Theorem M1)

Consider a quasineutral ($n_e = n_p + 2n_\alpha$, $A_{\rm He}=n_\alpha/n_p$), zero-net-current ($\mathbf{J}=\mathbf{0}$), constant-$|\mathbf{B}|$ ($|\mathbf{B}|=B_0$) plasma with constant mass densities $\rho_p=m_p n_p$, $\rho_\alpha=4m_p n_\alpha$, $\rho=\rho_p+\rho_\alpha$, mass fractions $f_p=\rho_p/\rho$, $f_\alpha=\rho_\alpha/\rho=1-f_p$, charge fraction $c_\alpha=2A_{\rm He}/(1+2A_{\rm He})$, and total-mass Alfvén speed $V_A=B_0/\sqrt{\mu_0\rho}$. Let $\hat{\mathbf{b}}_{\rm out}\equiv s_B\mathbf{B}/B_0$ be the rectified anti-sunward magnetic unit vector ($s_B=\pm 1$ for outward/inward sector polarity), $\hat{\mathbf{e}}_1$ the background mean-field unit vector, and $z\equiv\tfrac{1}{2}(1-\hat{\mathbf{b}}_{\rm out}\cdot\hat{\mathbf{e}}_1)\in[0,1]$ the deflection variable ($\cos\theta=1-2z$, $\sin^2\theta=4z(1-z)$).

In a spherically polarized outward Alfvénic structure with center-of-mass Walén coupling $\alpha$ and field-aligned alpha-proton differential streaming $\mathbf{v}_\alpha-\mathbf{v}_p=v_d\hat{\mathbf{b}}_{\rm out}$:
$$\mathbf{v}_{\rm cm} = v_0\hat{\mathbf{R}} + \alpha V_A(\hat{\mathbf{e}}_1 - \hat{\mathbf{b}}_{\rm out}), \quad \mathbf{v}_p = \mathbf{v}_{\rm cm} - f_\alpha v_d\hat{\mathbf{b}}_{\rm out}, \quad \mathbf{v}_\alpha = \mathbf{v}_{\rm cm} + f_p v_d\hat{\mathbf{b}}_{\rm out}, \quad \mathbf{v}_e = \mathbf{v}_{\rm cm} + (c_\alpha - f_\alpha)v_d\hat{\mathbf{b}}_{\rm out}.$$
Defining $V_{\rm HT}\equiv v_0+\alpha V_A$ (for $\Phi_P=0$) and species parallel speeds $w_{\rm cm}=\alpha V_A$, $w_p=\alpha V_A + f_\alpha v_d$, $w_\alpha = \alpha V_A - f_p v_d$, $w_e=\alpha V_A + (f_\alpha-c_\alpha)v_d$, the species velocity fluctuations satisfy $\delta\mathbf{v}_s = -\alpha_s\delta\mathbf{b}_{\rm out}$ (in Alfvén units $\delta\mathbf{b}=s_B\delta\mathbf{B}/\sqrt{\mu_0\rho}$), giving the **species-split couplings**:
$$\alpha_p = \alpha + f_\alpha\frac{v_d}{V_A}, \qquad \alpha_\alpha = \alpha - f_p\frac{v_d}{V_A}, \qquad \alpha_p - \alpha_\alpha = \frac{v_d}{V_A}, \qquad f_p\alpha_p + f_\alpha\alpha_\alpha = \alpha.$$
Because $\mathbf{v}_e-\mathbf{v}_{\rm cm}\parallel\mathbf{B}$, $\mathbf{E}=-\mathbf{v}_e\times\mathbf{B}=-\mathbf{v}_{\rm cm}\times\mathbf{B}$ and $S_R=(\mathbf{E}\times\mathbf{B})_R/\mu_0$ are strictly invariant to $v_d$: for $\Phi_P=0$, $S_R(z)=4\rho V_A^2 V_{\rm HT} z(1-z)$. Summing $F_{\rm tot}(z) = F_K+S_R+F_H+q_{e,R}$ (where $F_K=\sum_{s=p,\alpha}\tfrac{1}{2}\rho_s v_s^2 v_{s,R}$ contributes $-4\rho V_A^2(\alpha^2+\Lambda_d)V_{\rm HT}z(1-z)$, $F_H=\sum_{s=p,\alpha,e}[(2P_{\perp s}+\tfrac{1}{2}P_{\parallel s})v_{s,R}+\Delta P_s(\hat{\mathbf{b}}_{\rm out}\cdot\mathbf{v}_s)\hat{b}_{{\rm out},R}]$ contributes $-4\rho V_A^2\Lambda_P V_{\rm HT}z(1-z)$, and $q_{e,R}=q_{e\parallel}(1-2z)$ is linear in $z$), every nonlinear $z(1-z)$ term combines into:
$$F_{\rm tot}(z) - \bigl[F_{\rm tot}(0) + (F_{\rm tot}(1)-F_{\rm tot}(0))z\bigr] \equiv 4\rho V_A^2\bigl(1 - \Lambda_P - \Lambda_d - \alpha^2\bigr)V_{\rm HT}z(1-z),$$
which vanishes identically iff $\alpha = \alpha_W \equiv \sqrt{1-\Lambda_P-\Lambda_d}$ (**Theorem M1**).

### 2. Ensemble-Averaged Multi-Species Wave Energy Flux (Theorem M2)

Taking the ensemble average $\langle\cdot\rangle$ over an arbitrary deflection distribution ($\bar{z}=\langle z\rangle$, $\mathrm{Var}(z)=\langle z^2\rangle-\bar{z}^2$) at conserved mean radial speed $\bar{v}_{\rm cm}=v_0+2\alpha V_A\bar{z}$ and mean radial Alfvén speed $\bar{V}_{A,R}=V_A(1-2\bar{z})$ (so $V_{\rm HT}=\bar{v}_{\rm cm}+\alpha\bar{V}_{A,R}$), and subtracting the unperturbed mean-flow baseline $\tfrac{1}{2}\rho\bar{v}_{\rm cm}^3 + F_{\rm drift,rad}(\bar{v}_{\rm cm},v_d) + \sum_s(P_{\perp s}+\tfrac{3}{2}P_{\parallel s})\bar{v}_{s,R}$ (where $F_{\rm drift,rad}=\tfrac{3}{2}\rho V_A^2\Lambda_d\bar{v}_{\rm cm}+\tfrac{1}{2}\rho f_p f_\alpha(f_p-f_\alpha)v_d^3$), algebraic reduction yields identically (**Theorem M2**):
$$F_w^{\rm multi} = 2\rho V_A^2\Bigl[(2+\alpha^2-2\Lambda)\bar{v}_{\rm cm}\bar{z}(1-\bar{z}) + 2\alpha(1-\Lambda)\bar{V}_{A,R}\bar{z}(1-\bar{z}) - 2(1-\Lambda-\alpha^2)(\bar{v}_{\rm cm}+\alpha\bar{V}_{A,R})\mathrm{Var}(z)\Bigr] - \rho f_p f_\alpha(f_p-f_\alpha)v_d^3\bar{z}.$$
Using $\langle|\delta\mathbf{B}|^2\rangle/\mu_0 = 4\rho V_A^2\bar{z}(1-\bar{z})$, at $\alpha=\alpha_W$ all $\mathrm{Var}(z)$ terms cancel identically, giving $F_w^{\rm multi}|_W = (1-\Lambda)(\tfrac{3}{2}\bar{v}_{\rm cm}+\alpha_W\bar{V}_{A,R})\langle|\delta\mathbf{B}|^2\rangle/\mu_0 - \rho f_p f_\alpha(f_p-f_\alpha)v_d^3\bar{z}$. For $\Lambda=0,\alpha=1$, this equals $F_w^{\rm WKB}(\bar{V}_{A,R})$ identically, whereas substituting $|B|$-based $V_A$ inflates WKB by $F_w^{\rm WKB}(V_A)-F_w^{\rm WKB}(\bar{V}_{A,R})=8\rho V_A^3\bar{z}^2(1-\bar{z})\ge 0$.

### 3. Generalized Arbitrary-Azimuth Parker-Spiral Wave Stress & Fluxes (Theorems M3 & M4)

Choose $\hat{\mathbf{e}}_1\equiv\langle\hat{\mathbf{b}}_{\rm out}\rangle/|\langle\hat{\mathbf{b}}_{\rm out}\rangle|$ as the **mean-field unit vector** making angle $\Phi_P=\arccos(\hat{\mathbf{R}}\cdot\hat{\mathbf{e}}_1)$ with $\hat{\mathbf{R}}$ (note Squire et al. 2022, `arXiv:2205.09455` Sec. IV.2: the mean field, rather than the tangentially skewed mode, is the propagation axis). Construct the orthonormal meridian/Parker-spiral basis $(\hat{\mathbf{e}}_1,\hat{\mathbf{e}}_2,\hat{\mathbf{e}}_3)$ with $\hat{\mathbf{e}}_2=(\hat{\mathbf{R}}-\cos\Phi_P\,\hat{\mathbf{e}}_1)/\sin\Phi_P$ in the $(\hat{\mathbf{R}},\hat{\mathbf{e}}_1)$ plane oriented toward $+\hat{\mathbf{R}}$ and $\hat{\mathbf{e}}_3=\hat{\mathbf{e}}_1\times\hat{\mathbf{e}}_2\perp\hat{\mathbf{R}}$ (for an ecliptic Parker spiral $\hat{\mathbf{e}}_1=(\cos\Phi_P,-\sin\Phi_P,0)$, $\hat{\mathbf{e}}_2=(\sin\Phi_P,\cos\Phi_P,0)$ lies in the $R\text{--}T$ Parker-spiral plane and $\hat{\mathbf{e}}_3=(0,0,1)=\hat{\mathbf{N}}$ is normal to it). Decompose $\hat{\mathbf{b}}_{\rm out} = b_1\hat{\mathbf{e}}_1 + b_2\hat{\mathbf{e}}_2 + b_3\hat{\mathbf{e}}_3$ with $b_1 = 1-2z = \cos\theta$, $b_2=\sin\theta\cos\psi$, $b_3=\sin\theta\sin\psi$, and $\hat{b}_R = b_1\cos\Phi_P + b_2\sin\Phi_P$.

By definition of $\hat{\mathbf{e}}_1$, transverse deflections are **balanced**: $\langle b_2\rangle=\langle b_3\rangle=0$, $\langle b_1\rangle=1-2\bar{z}$, and $|\langle\hat{\mathbf{b}}_{\rm out}\rangle|^2=(1-2\bar{z})^2=1-4\bar{z}(1-\bar{z})$, so $P_w^{\rm WKB}=\tfrac{1}{2}\rho V_A^2\langle|\delta\hat{\mathbf{b}}|^2\rangle=2\rho V_A^2\bar{z}(1-\bar{z})$ holds without assuming azimuthal uniformity. Define the two exact azimuthal-distribution moments:
$$\eta \equiv \frac{\langle b_2^2 - b_3^2\rangle}{\langle b_2^2 + b_3^2\rangle} = \frac{\langle\sin^2\theta\cos 2\psi\rangle}{\langle\sin^2\theta\rangle}\in[-1,+1], \qquad C_{12} \equiv \mathrm{Cov}(b_1,b_2) = \langle b_1 b_2\rangle = -2\,\mathrm{Cov}(z,b_2),$$
where $\langle b_2^2+b_3^2\rangle = \langle\sin^2\theta\rangle = 4[\bar{z}(1-\bar{z})-\mathrm{Var}(z)]$, so $\langle b_2^2\rangle = \tfrac{1+\eta}{2}\langle\sin^2\theta\rangle$ and $\langle b_3^2\rangle = \tfrac{1-\eta}{2}\langle\sin^2\theta\rangle$ identically.

**Proof of Generalized Theorem M3 (Coordinate-Free 3D Wave Stress Tensor):**
Using $\sum_{s=p,\alpha}\rho_s\mathbf{v}_s\mathbf{v}_s = \rho\mathbf{v}_{\rm cm}\mathbf{v}_{\rm cm} + \rho V_A^2\Lambda_d\,\hat{\mathbf{b}}_{\rm out}\hat{\mathbf{b}}_{\rm out}$ and $\Delta P=\rho V_A^2\Lambda_P$, the total multi-species momentum flux tensor collapses to:
$$\mathbf{\Pi} = \rho\,\mathbf{v}_{\rm cm}\mathbf{v}_{\rm cm} + \left(P_\perp+\tfrac{1}{2}\rho V_A^2\right)\mathbf{I} - \rho V_A^2(1-\Lambda)\hat{\mathbf{b}}_{\rm out}\hat{\mathbf{b}}_{\rm out}.$$
Subtracting the unperturbed mean-field Parker-spiral background $\mathbf{\Pi}_0 = \rho\bar{\mathbf{v}}_{\rm cm}\bar{\mathbf{v}}_{\rm cm} + (P_\perp+\tfrac{1}{2}\rho V_A^2|\langle\hat{\mathbf{b}}\rangle|^2)\mathbf{I} + \rho V_A^2\Lambda\hat{\mathbf{e}}_1\hat{\mathbf{e}}_1 - \rho V_A^2\langle\hat{\mathbf{b}}\rangle\langle\hat{\mathbf{b}}\rangle$ and using $\delta\mathbf{v}_{\rm cm}=-\alpha V_A\delta\hat{\mathbf{b}}$, $\langle\hat{\mathbf{b}}\rangle\langle\hat{\mathbf{b}}\rangle-\hat{\mathbf{e}}_1\hat{\mathbf{e}}_1=-4\bar{z}(1-\bar{z})\hat{\mathbf{e}}_1\hat{\mathbf{e}}_1$, and $\mathbf{C}\equiv\mathrm{Cov}(\hat{\mathbf{b}}_{\rm out},\hat{\mathbf{b}}_{\rm out})$ yields the exact coordinate-free 3D tensor identity:
$$\mathbf{T}^{\rm wave,multi} \equiv \langle\mathbf{\Pi}\rangle-\mathbf{\Pi}_0 = P_w^{\rm WKB}\bigl(\mathbf{I}-2\Lambda\,\hat{\mathbf{e}}_1\hat{\mathbf{e}}_1\bigr) - \rho V_A^2\bigl(1-\Lambda-\alpha^2\bigr)\,\mathbf{C}.$$
Four immediate corollaries follow without approximation:
1. **Universal Trace Invariance:** Since $\mathrm{Tr}(\mathbf{C})=\langle|\delta\hat{\mathbf{b}}|^2\rangle=2P_w^{\rm WKB}/(\rho V_A^2)$,
   $$\mathrm{Tr}(\mathbf{T}^{\rm wave,multi}) = T_{RR}^{\rm wave,multi} + T_{TT}^{\rm wave,multi} + T_{NN}^{\rm wave,multi} \equiv (1+2\alpha^2)P_w^{\rm WKB}$$
   for **arbitrary** $(\Phi_P,\eta,C_{12},\Lambda,\mathrm{Var}(z))$.
2. **Exact Radial Wave Stress:** Projecting $C_{RR} = C_{11}\cos^2\Phi_P + C_{22}\sin^2\Phi_P + 2C_{12}\sin\Phi_P\cos\Phi_P$ with $C_{11}=4\,\mathrm{Var}(z)$ and $C_{22}=\tfrac{1+\eta}{2}\langle\sin^2\theta\rangle = 2(1+\eta)[\bar{z}(1-\bar{z})-\mathrm{Var}(z)]$ gives:
   $$C_{RR} = 2\sin^2\Phi_P\,\bar{z}(1-\bar{z}) + 4P_2(\cos\Phi_P)\mathrm{Var}(z) + \tfrac{1}{2}\eta\sin^2\Phi_P\,\langle\sin^2\theta\rangle + C_{12}\sin(2\Phi_P),$$
   and hence:
   $$T_{RR}^{\rm wave,multi}(\Phi_P,\eta,C_{12}) = T_{RR}^{\rm axi}(\Phi_P) - \rho V_A^2(1-\Lambda-\alpha^2)\Bigl[\tfrac{1}{2}\eta\sin^2\Phi_P\,\langle\sin^2\theta\rangle + C_{12}\sin(2\Phi_P)\Bigr],$$
   or equivalently, with $r_v\equiv\mathrm{Var}(z)/[\bar{z}(1-\bar{z})]$:
   $$\frac{T_{RR}^{\rm wave,multi}}{P_w^{\rm WKB}} = 1 - 2\Lambda\cos^2\Phi_P - (1-\Lambda-\alpha^2)\left[(1+\eta)\sin^2\Phi_P(1-r_v) + 2\cos^2\Phi_P\,r_v + \frac{C_{12}\sin(2\Phi_P)}{2\bar{z}(1-\bar{z})}\right].$$
3. **Generalized Spherical Stress Anisotropy:** Since $A_{\rm sph}^{\rm multi} = 3T_{RR}^{\rm wave,multi}-\mathrm{Tr}(\mathbf{T}^{\rm wave,multi})$,
   $$A_{\rm sph}^{\rm multi}(\Phi_P,\eta,C_{12}) = P_2(\cos\Phi_P)\,A_{\rm sph}^{\rm axi}(0) - \tfrac{3}{2}\rho V_A^2(1-\Lambda-\alpha^2)\Bigl[\eta\sin^2\Phi_P\,\langle\sin^2\theta\rangle + 2C_{12}\sin(2\Phi_P)\Bigr],$$
   where $A_{\rm sph}^{\rm axi}(0)=4\rho V_A^2[(1-3\Lambda-\alpha^2)\bar{z}(1-\bar{z})-3(1-\Lambda-\alpha^2)\mathrm{Var}(z)]$. The pure Legendre law $A_{\rm sph}=P_2(\cos\Phi_P)A_{\rm sph}(0)$ holds specifically when **either** $\eta=C_{12}=0$ (azimuthally symmetric deflections) **or** $\alpha=\alpha_W$ (Walén equilibrium).
4. **Walén-Equilibrium Azimuthal Invariance:** At $\alpha=\alpha_W=\sqrt{1-\Lambda}$, $(1-\Lambda-\alpha^2)\mathbf{C}=\mathbf{0}$, so $T_{RR}|_W = P_w^{\rm WKB}(1-2\Lambda\cos^2\Phi_P)$ and $A_{\rm sph}|_W = -4\Lambda P_2(\cos\Phi_P)P_w^{\rm WKB}$ hold for **arbitrary** $(\eta,C_{12},\mathrm{Var}(z))$.

**Proof of Generalized Theorem M4 (Arbitrary-Azimuth Poynting, Enthalpy, and Electron Heat Flux):**
From $\hat{\mathbf{b}}\cdot\mathbf{v}_{\rm cm} = v_0\hat{b}_R - 2\alpha V_A z$ and $v_{{\rm cm},R} = v_0 + \alpha V_A(\cos\Phi_P - \hat{b}_R)$, evaluating $\langle\hat{b}_R^2\rangle = \cos^2\Phi_P - \tfrac{1}{2}\langle\sin^2\theta\rangle[(3+\eta)\cos^2\Phi_P-(1+\eta)] + C_{12}\sin(2\Phi_P)$ and $\langle 2z\hat{b}_R\rangle = \langle 2z(1-2z)\rangle\cos\Phi_P - C_{12}\sin\Phi_P$ yields identically for any balanced ($\langle b_2\rangle=0$) distribution:
$$\langle S_R\rangle = \rho V_A^2 v_0\sin^2\Phi_P + \tfrac{1}{2}\rho V_A^2\langle\sin^2\theta\rangle\Bigl[2\alpha V_A\cos\Phi_P + v_0\bigl((3+\eta)\cos^2\Phi_P-(1+\eta)\bigr)\Bigr] - \rho V_A^2 C_{12}\sin\Phi_P(2v_0\cos\Phi_P+\alpha V_A),$$
$$\langle\Delta P(\hat{\mathbf{b}}_{\rm out}\cdot\mathbf{v}_{\rm cm})\hat{b}_R\rangle = \Delta P\left\{v_0\Bigl[\cos^2\Phi_P - \tfrac{1}{2}\langle\sin^2\theta\rangle\bigl((3+\eta)\cos^2\Phi_P-(1+\eta)\bigr)\Bigr] - 2\alpha V_A\langle z(1-2z)\rangle\cos\Phi_P + C_{12}\sin\Phi_P(2v_0\cos\Phi_P+\alpha V_A)\right\},$$
$$\langle q_{e,R}\rangle = q_{e\parallel}(1-2\bar{z})\cos\Phi_P.$$
Setting $(3+\eta)\cos^2\Phi_P^* - (1+\eta)=0$ yields the generalized critical Parker angle $\Phi_P^*(\eta)=\arccos\sqrt{(1+\eta)/(3+\eta)}$ ($45^\circ$ for $\eta=+1$, $54.7356^\circ$ for $\eta=0$, $90^\circ$ for $\eta=-1$).

### 4. Exact Steady-Flux-Tube CGL First-Law Identity, Favre Averaging, and Sub-Population Conservation Law

Along a steady flux tube of cross section $A(r)=f(r)(r/R_\odot)^2$ conserving species particle flux $G_s=A n_s u_s=\mathrm{const}$, the radial momentum force from a gyrotropic species with spiral magnetic mirror acceleration is $f_{{\rm mech},s} = -\frac{dP_{\parallel s}}{dr} - (P_{\perp s}-P_{\parallel s})\frac{d\ln B}{dr}$, while the CGL perpendicular and parallel volumetric heating rates are $Q_{s\perp} = n_s u_s(\frac{dT_{\perp s}}{dr} - T_{\perp s}\frac{d\ln B}{dr})$ and $Q_{s\parallel} = \tfrac{1}{2}n_s u_s(\frac{dT_{\parallel s}}{dr} + 2T_{\parallel s}\frac{d\ln B}{dr} - 2T_{\parallel s}\frac{d\ln n_s}{dr})$. Substituting $d\ln n_s/dr = -d\ln(Au_s)/dr$ cancels all $d\ln B/dr$ and $d\ln A/dr$ terms identically, yielding $\Delta W_{H,s}^{\rm CGL} + W_{{\rm mech},s}^{\rm CGL} \equiv W_{Q,s\perp} + W_{Q,s\parallel}$ with $W_{H,s}^{\rm CGL}\equiv A u_s(P_{\perp s}+\tfrac{3}{2}P_{\parallel s})$. Empirical fluxes and stresses use **Favre (mass-flux-weighted) averaging** $\tilde{\mathbf{v}}_s\equiv\langle\rho_s\mathbf{v}_s\rangle/\langle\rho_s\rangle$ to eliminate compressible $2\bar{v}_R\mathrm{Cov}(\rho,v_R)$ leakage.

**Exact Additive Sub-Population Decomposition & Cross-Population Transfer Identity:**
For any binary partition of samples into a target subset $M$ (discrete switchbacks $z>z_{\rm th}$ or 10-min switchback patches $\langle z\rangle_{10\min}>0.10$) and its complement $\bar{M}$, every ensemble-averaged pointwise flux or stress splits additively: $W_w \equiv W_w^M + W_w^{\bar M}$, $T_{RR} \equiv T_{RR}^M + T_{RR}^{\bar M}$, $A_{\rm sph} \equiv A_{\rm sph}^M + A_{\rm sph}^{\bar M}$, where $X^M \equiv \frac{1}{N}\sum_{i\in M} X_i$. Writing $T_{RR}^M(r) = \phi_T^M(r)\,T_{RR}(r)$, the linear wave-stress work integral separates into two exact, complementary partitions:
$$W_{\rm mech,w}^{M,\rm div} = \int_{r_1}^{r_2} A u_{\rm cm}\left(-\frac{d(\phi_T^M T_{RR})}{dr} - \frac{A_{\rm sph}^M}{2}\frac{d\ln A}{dr}\right)dr = \underbrace{\int_{r_1}^{r_2} A u_{\rm cm}\left(\phi_T^M\!\left(-\frac{dT_{RR}}{dr}\right) - \frac{A_{\rm sph}^M}{2}\frac{d\ln A}{dr}\right)dr}_{W_{\rm mech,w}^{M,\rm loc}\text{ (local force-weighted work share)}} - \int_{r_1}^{r_2} A u_{\rm cm} T_{RR}\frac{d\phi_T^M}{dr}\,dr,$$
both satisfying $W_{\rm mech,w}^M + W_{\rm mech,w}^{\bar M} \equiv W_{\rm mech,w}$ identically. Because ambient fluctuations dynamically convert into switchbacks (and vice versa) along the stream at integrated net rate $\mathcal{T}_{\bar M\to M}$, sub-population energy conservation reads:
$$\Delta W_w^M - W_{\rm mech,w}^M \equiv W_{\rm diss,w}^M - \mathcal{T}_{\bar M\to M}, \qquad \Delta W_w^{\bar M} - W_{\rm mech,w}^{\bar M} \equiv W_{\rm diss,w}^{\bar M} + \mathcal{T}_{\bar M\to M}.$$
Adding both cancels $\mathcal{T}_{\bar M\to M}$ identically to recover $\Delta W_w - W_{\rm mech,w} = W_{\rm diss,w}$. Whenever $\Delta W_w^M - W_{\rm mech,w}^M < 0$ (and $W_{\rm diss,w}^M \ge 0$), this establishes the exact lower bound $\mathcal{T}_{\bar M\to M} \ge W_{\rm mech,w}^M - \Delta W_w^M > 0$, while demonstrating why endpoint budgets alone cannot separate $W_{\rm diss,w}^M$ from $\mathcal{T}_{\bar M\to M}$.

## Verification

All analytical proofs, data integrity checks, SPAN-i stress-anisotropy decompositions, conjunction budgets, sub-population work partitions, bootstrap CIs, sensitivity analyses, and multi-distance theorem tests are reproduced deterministically and strictly offline by [verify.py](file:///workspace/submission/PC-004218/verify.py) using only Python 3 stdlib, `numpy`, and `scipy` on [pc4218_multispecies_data.npz](file:///workspace/submission/PC-004218/pc4218_multispecies_data.npz) (`12.16 MB`, SHA-256 `922ff1bc178af7df94ccbce149dba9ec92dd68471f51216bffb77903b0ac78d7`; provenance in [pc4218_data_provenance.json](file:///workspace/submission/PC-004218/pc4218_data_provenance.json)). Running `python3 -W error /workspace/submission/PC-004218/verify.py` completes in **14.81 s** with **exit code 0** and **zero warnings**.

### 1. Exact Rational Proofs & Reviewer 1 Benchmark
- **Theorems M1–M2:** Exact rational arithmetic (`fractions.Fraction`), 20/20 randomized multi-species trials each.
- **Generalized Theorems M3 & M4($\Phi_P,\eta,C_{12}$):** Exact rational arithmetic across **25/25 randomized non-axisymmetric, tangentially skewed 6-state trials** spanning 5 Pythagorean spiral angles ($\cos\Phi_P\in\{1,\tfrac{3}{5},\tfrac{5}{13},\tfrac{8}{17},0\}$), including purely in-plane ($\eta=+1, C_{12}\neq 0$), purely normal ($\eta=-1$), axisymmetric ($\eta=C_{12}=0$), general interior $(\eta,C_{12})$, and exact Walén equilibrium ($1-\Lambda-\alpha^2=0$, confirming exact azimuthal invariance at $\alpha=\alpha_W$).
- **Generalized Critical Parker Angle & Benchmark:** $\Phi_P^*(\eta)=\arccos\sqrt{(1+\eta)/(3+\eta)}$ gives $45.00^\circ$ ($\eta=+1$), $54.7356^\circ$ ($\eta=0$), and $90.00^\circ$ ($\eta=-1$). At $V_A=1,\alpha=0.8,\Lambda=0,\Phi_P=1.2\;\mathrm{rad}, C_{12}=0$, $T_{RR}/P_w^{\rm WKB}$ equals **`0.375` / `0.687` / `1.000`** ($r_v=0$) and **`0.454` / `0.720` / `0.986`** ($r_v=0.15$) for in-plane / axisymmetric / normal deflections.
- **CGL First-Law Identity:** Maximum relative residual across all segments and species is **$4.26\times 10^{-5}$** ($<5\times 10^{-5}$).

### 2. SPAN-i $+V_T$ Clipping Audit & Exact Zero-Residual Stress-Anisotropy Decomposition

On 6 unclipped Solar Orbiter windows, $N$-axisymmetric velocity reconstruction reproduces 3D $W_w^{\rm multi}$ with median error **$-1.65\%$** (range $[-3.3\%,+1.0\%]$), while unclipped SolO windows still show real non-Alfvénic radial terms `nonAlf_R = +0.052` to `+0.529`. On PSP SPAN-i, $+V_T$ clipping depresses $\alpha_{p,T}$ ($0.53\text{--}0.79$) and $W_w$ ($-5.7\%$ to $-15.9\%$) across all 6 Alfvénic windows, and accounts for $24\%\text{--}85\%$ of raw $A_{\rm sph}/(2T_{RR})$, leaving `+0.093` to `+0.333` on 5/6 windows explained with zero residual by finite-$\alpha$ `M3_gen`, real `nonAlf_R`, and E11 raw SPAN-i density covariance `Cov(rho,v^2)`:

| PSP Window (Dens.) | $r\;(R_\odot)$ | $\alpha_{p,T}\to\alpha_{p,N}$ ($\alpha_{{\rm cm},N}/\alpha_W$) | $W_w^{\rm raw}\to W_w^{N\text{-sym}}$ ($\mathrm{W\,m^{-2}}$) | $\frac{A_{\rm sph}}{2T_{RR}}$: `raw` $\to$ `2NN` / `rec` (drop) | `M3_W` / `M3_gen` (`sc`) | Exact `rec` residual: `nonAlf_R` / `Cov(rho,v^2)` / other |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `C1_E23_PSP` (SQTN) | 10.1 | $0.64\to 0.99$ ($1.00/1.01$) | $25.18\to 29.18$ ($+15.9\%$) | $+0.297\to +0.032$ / $+0.044$ ($85\%$) | $+0.035$ / $+0.059$ ($+0.054$) | $+0.027$ / $-0.016$ / $-0.021$ |
| `C2_E19_PSP` (SQTN) | 11.6 | $0.79\to 1.00$ ($0.97/1.01$) | $8.67\to 9.28$ ($+7.0\%$) | $+0.315\to +0.197$ / $+0.177$ ($44\%$) | $+0.032$ / $+0.088$ ($+0.074$) | **$+0.114$** / $-0.006$ / $-0.006$ |
| `C3_E11F_PSP` (SPAN-i) | 13.3 | $0.66\to 1.05$ ($1.04/1.02$) | $7.09\to 8.00$ ($+12.8\%$) | $+0.396\to +0.174$ / $+0.215$ ($46\%$) | $+0.064$ / $+0.025$ ($+0.025$) | $+0.025$ / **$+0.167$** / $-0.003$ |
| `C4_E11A_PSP` (SPAN-i) | 13.6 | $0.79\to 1.04$ ($1.04/1.02$) | $2.36\to 2.56$ ($+8.6\%$) | $+0.315\to +0.118$ / $+0.154$ ($51\%$) | $+0.060$ / $+0.021$ ($+0.019$) | **$+0.080$** / **$+0.074$** / $-0.018$ |
| `C6_E15_PSP` (SQTN) | 13.6 | $0.74\to 0.98$ ($0.95/1.01$) | $10.40\to 11.00$ ($+5.7\%$) | $+0.418\to +0.333$ / $+0.316$ ($24\%$) | $+0.046$ / $+0.141$ ($+0.109$) | **$+0.216$** / $-0.015$ / $+0.006$ |
| `C7_E12_PSP` (SQTN) | 25.1 | $0.53\to 0.98$ ($0.95/1.01$) | $5.32\to 5.87$ ($+10.3\%$) | $+0.299\to +0.103$ / $+0.093$ ($69\%$) | $+0.028$ / **$+0.111$** ($+0.098$) | $+0.032$ / $-0.028$ / $-0.009$ |

*SQTN vs. raw SPAN-i density test (Section 2c of `verify.py`):* Downgrading the 4 SQTN windows to raw SPAN-i density turns $r(N_p,\delta v_N^2)$ negative on every window and inflates `rec`: `C1_E23` $+0.044\to +0.345$ (`Cov` $-0.016\to +0.099$), `C2_E19` $+0.177\to +0.283$ (`Cov` $-0.006\to +0.072$), `C6_E15` $+0.316\to +0.361$ (`Cov` $-0.015\to +0.046$), `C7_E12` $+0.093\to +0.243$ (where the $-22.4\%$ density underestimate also shifts $V_A$ and lowers $\alpha_{{\rm cm},N}$), directly confirming the secondary SPAN-i density-FOV bias on non-SQTN E11.

### 3. Seven Strictly Disjoint Multi-Spacecraft Conjunction Budgets (Scaled to $1\,R_\odot$, $\mathrm{W\,m^{-2}}$)

| Conjunction ($r$ span, $v_{\rm cm}$ span) | $M_A$ | $W_w^{N\text{-sym}}$ [95% Boot CI] | $\Delta W_{K+G}$ | $W_{\rm mech,tot}$ (Clos. %) | Wave / $p$ / $\alpha$ / Drift / $e$ ($\%$ of $\Delta W_{K+G}$) | $\Delta W_w\to$ Mech + Diss | $W_{\rm diss}^{w+{\rm dr}}$ vs. $W_{Q,\rm tot}$ [$Q_{p\perp}/Q_p$] | SB ($z>0.25$) $|\delta\mathbf{B}|^2$ along stream |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`C1_E23_PCHL`** ($10.1\to 62.4\to 215\,R_\odot$, $505\to 743\to 801$) | 0.65 | 29.18 [24.24, 34.53] | 59.71 | 55.18 (**92.4%**) | 37.0 / 25.0 / 13.4 / 4.2 / 12.9 | $27.93\to 22.08 + 5.85$ | $7.10$ vs. $15.19$ [**87.4%**] | $0.0\%\to 15.7\%\to 47.1\%$ |
| **`C2_E19_Left`** ($11.5\to 75.3\to 215\,R_\odot$, $289\to 389\to 429$) | 0.86 | 10.12 [8.59, 11.89] | 17.24 | 17.80 (**103.3%**) | 34.7 / 21.6 / 7.4 / 2.2 / 37.4 | $9.71\to 5.98 + 3.73$ | $3.90$ vs. $5.42$ [**84.3%**] | $7.5\%\to 46.3\%\to 41.1\%$ |
| **`C3_E11_Fast`** ($13.3\to 126.9\,R_\odot$, $390\to 513$) | 0.84 | 8.00 [5.55, 10.11] | 7.38 | 8.53 (**115.6%**) | 46.6 / 40.3 / 7.7 / 2.1 / 18.9 | $7.71\to 3.44 + 4.27$ | $4.36$ vs. $2.06$ [**103.7%**] | $5.8\%\to 30.6\%$ |
| **`C4_E11_AlfSlow`** ($13.6\to 131.2\,R_\odot$, $327\to 454$) | 0.73 | 2.56 [2.04, 3.09] | 6.29 | 5.02 (**79.8%**) | 22.8 / 31.4 / 3.2 / 0.8 / 21.6 | $2.24\to 1.44 + 0.80$ | $0.78$ vs. $1.89$ [**88.8%**] | $0.0\%\to 4.5\%$ |
| **`C5_E11_Slow`** ($13.4\to 124.7\,R_\odot$, $255\to 381$) | 0.74 | 1.06 [0.75, 1.19] | 7.23 | 5.45 (**75.3%**) | 8.8 / 21.5 / 3.6 / 0.7 / 40.7 | $0.96\to 0.63 + 0.33$ | $0.31$ vs. $2.44$ [**97.2%**] | $0.0\%\to 12.3\%$ |
| **`C6_E15_Fast`** ($13.6\to 114.0\,R_\odot$, $386\to 553$) | 0.97 | 11.00 [9.39, 12.28] | 17.58 | 15.13 (**86.1%**) | 32.6 / 22.7 / 9.4 / 3.3 / 18.0 | $9.81\to 5.73 + 4.08$ | $4.35$ vs. $4.03$ [**92.0%**] | $6.7\%\to 44.1\%$ |
| **`C7_E12_Fast`** ($25.1\to 202.1\,R_\odot$, $388\to 516$) | 1.32 | 5.87 [5.07, 6.62] | 8.45 | 7.38 (**87.3%**) | 39.7 / 20.8 / 6.9 / 2.2 / 17.7 | $5.32\to 3.35 + 1.97$ | $2.07$ vs. $1.75$ [**84.0%**] | $18.2\%\to 29.9\%$ |

### 3b. Explicit Additive Partition of Wave Energy Flux, Acceleration Work, and Cross-Population Transfer (Discrete SBs $z>0.25$ & 10-min Patches)

Every sub-population term satisfies $X^{\rm sub} + X^{\rm comp} \equiv X^{\rm tot}$ to $<10^{-9}$ in `verify.py`. Values in $\mathrm{W\,m^{-2}}$ (scaled to $1\,R_\odot$); envelopes give constant-endpoint step bounds `[lo, hi]` on $W_{\rm mech,w}^{\rm sub,loc}/W_{\rm mech,w}$:

| Conjunction | Subset | $W_w^{\rm sub}(r_1\to r_{\rm out})$ ($\%$ of $W_w$) | $\Delta W_w^{\rm sub}$ ($\%$ of $\Delta W_w$) | $T_{RR}^{\rm sub}/T_{RR}$ path | $W_{\rm mech,w}^{\rm sub,loc}$ ($\%$ of $W_{\rm mech,w}$ [env], $\%$ of $\Delta W_{K+G}$) | $W_{\rm mech,w}^{\rm sub,div}$ ($\%$) | $W_{\rm diss,w}^{\rm sub}-\mathcal{T}_{\rm amb\to sub}$ (loc / div) vs. $W_{\rm diss,w}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`C1_E23`** | SB ($z>0.25$) | $0.00\,(0.0\%)\to 0.59\,(47.4\%)$ | $-0.59$ ($-2.1\%$) | $0.0\to 26.0\to 68.2\%$ | $+1.86$ (**$8.4\%$** $[3.1,16.4\%]$, $3.1\%$) | $+0.41$ ($1.8\%$) | $-2.45$ / $-1.00$ vs. $5.85$ |
| | Patch | $0.00\,(0.0\%)\to 0.87\,(69.6\%)$ | $-0.87$ ($-3.1\%$) | $0.0\to 42.1\to 91.3\%$ | $+3.35$ (**$15.2\%$** $[5.7,28.9\%]$, $5.6\%$) | $+1.22$ ($5.5\%$) | $-4.22$ / $-2.09$ vs. $5.85$ |
| **`C2_E19_L`** | SB ($z>0.25$) | $0.86\,(8.5\%)\to 0.08\,(19.5\%)$ | $+0.78$ ($+8.1\%$) | $14.3\to 54.6\to 17.2\%$ | $+1.10$ (**$18.4\%$** $[7.5,37.6\%]$, $6.4\%$) | $+0.80$ ($13.4\%$) | $-0.32$ / $-0.02$ vs. $3.73$ |
| | Patch | $0.00\,(0.0\%)\to 0.21\,(51.2\%)$ | $-0.21$ ($-2.2\%$) | $0.0\to 91.0\to 53.4\%$ | $+1.79$ (**$29.9\%$** $[4.6,75.0\%]$, $10.4\%$) | $+1.00$ ($16.8\%$) | $-2.00$ / $-1.21$ vs. $3.73$ |
| **`C3_E11F`** | SB ($z>0.25$) | $0.33\,(4.1\%)\to 0.07\,(23.1\%)$ | $+0.26$ ($+3.4\%$) | $7.9\to 34.3\%$ | $+0.25$ (**$7.4\%$** $[2.2,19.9\%]$, $3.4\%$) | $+0.11$ ($3.2\%$) | $+0.01$ / $+0.15$ vs. $4.27$ |
| | Patch | $0.00\,(0.0\%)\to 0.15\,(52.1\%)$ | $-0.15$ ($-1.9\%$) | $0.0\to 72.4\%$ | $+0.44$ (**$12.9\%$** $[0.0,44.2\%]$, $6.0\%$) | $+0.05$ ($1.5\%$) | $-0.59$ / $-0.20$ vs. $4.27$ |
| **`C4_E11A`** | SB ($z>0.25$) | $0.00\,(0.0\%)\to 0.01\,(3.3\%)$ | $-0.01$ ($-0.5\%$) | $0.0\to 3.7\%$ | $+0.02$ (**$1.3\%$** $[0.0,3.6\%]$, $0.3\%$) | $+0.01$ ($0.7\%$) | $-0.03$ / $-0.02$ vs. $0.80$ |
| | Patch | $0.00\,(0.0\%)\to 0.06\,(19.8\%)$ | $-0.06$ ($-2.9\%$) | $0.0\to 19.7\%$ | $+0.12$ (**$8.4\%$** $[0.0,22.7\%]$, $1.9\%$) | $+0.07$ ($5.0\%$) | $-0.18$ / $-0.14$ vs. $0.80$ |
| **`C5_E11S`** | SB ($z>0.25$) | $0.00\,(0.0\%)\to 0.01\,(14.7\%)$ | $-0.01$ ($-1.5\%$) | $0.0\to 32.4\%$ | $+0.03$ (**$4.6\%$** $[0.0,14.4\%]$, $0.4\%$) | $+0.00$ ($0.4\%$) | $-0.04$ / $-0.02$ vs. $0.33$ |
| | Patch | $0.00\,(0.0\%)\to 0.04\,(46.0\%)$ | $-0.04$ ($-4.5\%$) | $0.0\to 90.6\%$ | $+0.10$ (**$16.4\%$** $[0.0,51.3\%]$, $1.4\%$) | $+0.03$ ($4.7\%$) | $-0.15$ / $-0.07$ vs. $0.33$ |
| **`C6_E15`** | SB ($z>0.25$) | $0.80\,(7.3\%)\to 0.39\,(32.7\%)$ | $+0.41$ ($+4.2\%$) | $10.5\to 34.7\%$ | $+0.69$ (**$12.1\%$** $[5.3,23.8\%]$, $3.9\%$) | $+0.37$ ($6.5\%$) | $-0.28$ / $+0.04$ vs. $4.08$ |
| | Patch | $0.00\,(0.0\%)\to 0.73\,(61.4\%)$ | $-0.73$ ($-7.5\%$) | $0.0\to 61.5\%$ | $+1.04$ (**$18.1\%$** $[0.0,49.3\%]$, $5.9\%$) | $+0.23$ ($3.9\%$) | $-1.77$ / $-0.96$ vs. $4.08$ |
| **`C7_E12`** | SB ($z>0.25$) | $1.16\,(19.8\%)\to 0.07\,(12.0\%)$ | **$+1.10$ ($+20.6\%$)** | $30.9\to 11.6\%$ | $+0.50$ (**$14.8\%$** $[12.0,16.3\%]$, $5.9\%$) | $+0.62$ (**$18.5\%$**) | $+0.60$ / $+0.48$ vs. $1.97$ |
| | Patch | $1.80\,(30.6\%)\to 0.22\,(40.0\%)$ | **$+1.58$ ($+29.7\%$)** | $37.8\to 41.8\%$ | $+1.07$ (**$31.9\%$** $[29.0,37.2\%]$, $12.6\%$) | $+1.04$ (**$31.1\%$**) | $+0.51$ / $+0.54$ vs. $1.97$ |

*Threshold sensitivity (`verify.py` Section 3b):* Full polarity reversals ($z>0.50$) account for $0.0\text{--}4.0\%$ of local $W_{\rm mech,w}$ ($-1.3\%$ to $+3.2\%$ of $\Delta W_w$) across all 7 streams; lower-threshold deflections ($z>0.15$) account for $9.3\text{--}31.5\%$ of local $W_{\rm mech,w}$ (div $2.4\text{--}38.1\%$, and up to $+42.8\%$ of $\Delta W_w$ on `C7_E12`).

*Additional Sensitivity Audits (Section 3a–3d, all reproduced in `verify.py`):*
- **3-point vs. 2-point interpolation:** On `C1_E23`, direct 2-point PSP$\to$Wind underestimates wave work by $20\%$ ($17.68$ vs. $22.08\;\mathrm{W\,m^{-2}}$; $\alpha_{\rm mid}\in[0.85,1.11]$ sensitivity $W_{\rm mech,w}\in[20.51,24.97]\;\mathrm{W\,m^{-2}}$, closure $[89.8\%,97.3\%]$).
- **SQTN vs. raw SPAN-i density:** Ratios `1.225`, `1.036`, `0.894`, `1.224` on `C1, C2_L, C6, C7` shift $W_w^{N\text{-sym}}$ by $-8.6\%$, $-7.9\%$, $-0.1\%$, $-11.8\%$.
- **FOV-unclipped $T_{p\perp,{\rm hi}}$ sensitivity:** Raises $W_{{\rm mech},p}$ by $+10\text{--}14\%$ (`C1`: $14.94\to 16.99$, `C3`: $2.98\to 3.33$, `C6`: $4.00\to 4.39\;\mathrm{W\,m^{-2}}$) while preserving perpendicular heating dominance.
- **Published-record audits:** (i) Rivera et al. (2025) text prints `15:00–17:00 UT` for the Alfvénic-slow PSP interval, whereas live data shows `20:00–22:00 UT` matches Table 2 ($13.6\,R_\odot$, $323\;\mathrm{km\,s^{-1}}$, $983\;\mathrm{cm^{-3}}$, $0.89\;\mathrm{MK}$, $|B_r|=635\;\mathrm{nT}$ vs. published $13.7\,R_\odot$, $311\;\mathrm{km\,s^{-1}}$, $1043\;\mathrm{cm^{-3}}$, $0.90\;\mathrm{MK}$, $631\;\mathrm{nT}$). (ii) Ahmed et al. (2026) Eq. (4) propagates the factor-of-2 half-WKB formula ($4.51$ vs. true $9.28\;\mathrm{W\,m^{-2}}$ on full `C2_E19_PSP`, ratio $2.06\times$).

### 4. Multi-Distance Empirical Tests (Theorems M1–M4), Squire+22 Audit, Radial Profile & Local Inside-SB Temperature Contrasts

- **Theorem M1 ($N=79$ PSP blocks):** $\alpha_p>\alpha_\alpha$ in $96.2\%$ ($76/79$); $r(\alpha_p-\alpha_\alpha,v_d/V_A)=+0.918$ ($p=1.28\times 10^{-32}$), $r_s=+0.891$.
- **Theorem M2 ($N=541$ near-radial 30-min intervals):** Observed $F_w^{\rm multi}/F_w^{\rm WKB}(\bar{V}_{A,R})=0.896$ vs. Theorem M2 $0.851$; $r=+0.786$ ($p=1.06\times 10^{-114}$), $r_s=+0.802$.
- **Generalized Theorems M3 + M4($\Phi_P,\eta,C_{12}$) ($N=832$ ALL-$\Phi_P$ 30-min intervals):**
  - Observed $T_{RR}^{\rm multi}/P_w^{\rm WKB}$: mean $0.984$ (med $1.029$).
  - **Generalized M3+M4($\Phi_{\rm mean},\eta,C_{12}$):** mean $0.895$ (med $0.946$), **$\mathrm{RMSE}=0.192$, $r=+0.665$ ($p=3.59\times 10^{-107}$), $r_s=+0.647$, $r^2=44.2\%$** ($4.8\times$ `#10401`).
  - Axisymmetric M3+M4($\Phi_{\rm mean},\eta=0$): mean $0.880$, $\mathrm{RMSE}=0.211$, $r=+0.610$ ($r^2=37.3\%$); Axisymmetric M3+M4($\Phi_{\rm med},\eta=0$): mean $0.898$, $\mathrm{RMSE}=0.202$, $r=+0.614$ ($r^2=37.7\%$); `#10401` isotropic radial: $\mathrm{RMSE}=0.214$, $r=+0.302$ ($r^2=9.1\%$).
  - High-spiral subset ($\Phi_{\rm mean}>30^\circ$, $N=326$): **Generalized $r=+0.569$ ($r^2=32.4\%$, $\mathrm{RMSE}=0.239$)** vs. Axisymmetric $r=+0.450$ ($r^2=20.2\%$, $\mathrm{RMSE}=0.275$). Mean residual `+0.090` matches non-Alfvénic radial kinetic variance `+0.087` ($r=+0.683$).
- **Generalized Theorem M4 Critical Parker Angle & Wave Poynting ($N=57$ Alfvénic blocks):** Median SB ($z>0.25$) $|\delta\mathbf{B}|^2$ vs. Poynting share by $\Phi_P$ bin: $[0^\circ,20^\circ)$ ($N=24$, med $\Phi^*(\eta)=55.2^\circ$): $21.5\%$ vs. $+17.2\%$; $[20^\circ,40^\circ)$ ($N=17$, $\Phi^*=54.9^\circ$): $37.7\%$ vs. $+24.3\%$; $[40^\circ,55^\circ)$ ($N=7$, $\Phi^*=53.8^\circ$): $42.7\%$ vs. $+19.3\%$; $[55^\circ,90^\circ)$ ($N=9$, $\Phi^*=54.7^\circ$): $34.3\%$ vs. **$+5.4\%$**. Spearman($\text{Thm M4 factor}, W_{S,\rm wave}/W_{w,\rm WKB}$) rises from $+0.692$ ($p=2.44\times 10^{-9}$, med-$\Phi$ axi) and $+0.757$ ($p=9.38\times 10^{-12}$, mean-$\Phi$ axi) to **$+0.863$ ($p=6.08\times 10^{-18}$, Generalized $\Phi,\eta,C_{12}$)**.
- **Squire+22 (`arXiv:2205.09455`) azimuthal polarization & tangential skewness audit ($N=125$ blocks):** PSP ($N=81, N_{\rm SB}=20$): med $\eta=+0.029$ (IQR $[-0.18,+0.14]$), SB $\eta_{TN}=+0.042$, $b_{T',\rm SB}=+0.177$ (mean $+0.151$); SolO ($N=19, N_{\rm SB}=16$): med $\eta=-0.023$ (IQR $[-0.37,+0.16]$), $C_{12}=-0.0102$, SB $\eta_{TN}=+0.085$ (mean $+0.078$), $b_{T',\rm SB}=+0.037$; Wind ($N=25, N_{\rm SB}=22$): med $\eta=-0.005$ (IQR $[-0.28,+0.13]$), SB $\eta_{TN}=-0.109$, $b_{T',\rm SB}=-0.017$.
- **Radial evolution across 5 sampled bands ($9.9\text{--}215\,R_\odot$, $N=125$ blocks):** Discrete-SB $|\delta\mathbf{B}|^2$ rises from **$3.5\%$** ($9.9\text{--}14\,R_\odot$, patch $0.0\%$) $\to$ **$5.2\%$** ($14\text{--}22\,R_\odot$, patch $3.7\%$) $\to$ **$14.7\%$** ($22\text{--}35\,R_\odot$, patch $21.1\%$) $\to$ **$32.2\%$** ($55\text{--}140\,R_\odot$, patch $59.0\%$) $\to$ **$34.5\%$** ($180\text{--}220\,R_\odot$, patch $58.2\%$), while median $W_w$ drops $8.65\to 4.96\to 4.30\to 0.81\to 0.36\;\mathrm{W\,m^{-2}}$.
- **Local inside-SB ($z>0.25$) vs. outside-SB ($z\le 0.10$) temperature contrasts (NOT heating rates):** PSP `ALL` ($N=7$): $T_{p\parallel}=2.28\times$, $T_{p\perp}=1.43\times$, $T_{p,\rm iso}=1.59\times$, $T_\alpha=1.13\times$, $T_e=1.08\times$; PSP `FOV_OK` ($N=6$): $T_{p\parallel}=2.13\times$, $T_{p\perp}=1.60\times$, $T_{p,\rm iso}=1.69\times$, $T_\alpha=1.28\times$, $T_e=1.05\times$; SolO ($N=4$): $T_{p\parallel}=1.11\times$, $T_{p\perp}=1.09\times$, $T_{p,\rm iso}=1.13\times$; Wind ($N=4$): $T_{p\parallel}=1.72\times$, $T_{p\perp}=1.00\times$, $T_{p,\rm iso}=1.14\times$, $T_\alpha=1.08\times$, $T_e=0.93\times$.

### 5. Verbatim Output of `python3 -W error /workspace/submission/PC-004218/verify.py`

```text
Verified offline data bundle: pc4218_multispecies_data.npz (SHA-256=922ff1bc178af7df...)
====================================================================================
SECTION 1: EXACT RATIONAL PROOFS (fractions.Fraction) OF THEOREMS M1 - M4
====================================================================================
  [PASS] Theorem M1 (Species-Split Kinematics, Drift-Invariant Poynting & Walen z^2 Cancellation): EXACT (20/20 rational trials)
  [PASS] Theorem M2 (Multi-Species Wave Flux & Mean-Field WKB Identity): EXACT (20/20 rational trials)
  [PASS] Generalized Theorems M3 & M4 (Exact 3D Tensor, Arbitrary Phi_P, eta in [-1,+1], C12 != 0, Trace=(1+2a^2)Pw, Walen Azimuthal Invariance, Poynting, Enthalpy, Heat Flux): EXACT (25/25 rational trials across 5 Pythagorean angles)
         Critical Parker angle Phi_P*(eta) = arccos(sqrt((1+eta)/(3+eta))): eta=+1 -> 45.00 deg, eta=0 -> 54.7356 deg, eta=-1 -> 90.00 deg
         Benchmark (VA=1, alpha=0.8, Lam=0, Phi_P=1.2 rad, C12=0): r_v=0 -> in-plane=0.375, axi=0.687, normal=1.000 | r_v=0.15 -> in-plane=0.454, axi=0.720, normal=0.986

====================================================================================
SECTION 2: SPAN-i +V_T CLIPPING AUDIT & EXACT STRESS-ANISOTROPY DECOMPOSITION
====================================================================================
  [2a. Validation on unclipped Solar Orbiter (6 windows)]:
    C1_E23_SOLO_MAGEDGE (r= 62.4 Rs): a_p(T,N)=(1.13,1.00) | Ww raw= 3.04 vs N-sym= 2.93 (-3.3%) | Asph/(2TRR) raw=+0.202, M3_gen=+0.083, nonAlf_R=+0.105
    C2_E19_SOLO_LEFT    (r= 75.3 Rs): a_p(T,N)=(0.84,0.81) | Ww raw= 1.05 vs N-sym= 1.03 (-1.5%) | Asph/(2TRR) raw=+0.029, M3_gen=-0.193, nonAlf_R=+0.232
    C3_E11F_SOLO        (r=126.9 Rs): a_p(T,N)=(0.89,0.82) | Ww raw= 0.41 vs N-sym= 0.40 (-2.6%) | Asph/(2TRR) raw=+0.200, M3_gen=+0.164, nonAlf_R=+0.127
    C4_E11A_SOLO        (r=131.2 Rs): a_p(T,N)=(1.00,1.00) | Ww raw= 0.48 vs N-sym= 0.48 (-0.5%) | Asph/(2TRR) raw=-0.094, M3_gen=-0.124, nonAlf_R=+0.052
    C6_E15_SOLO         (r=114.0 Rs): a_p(T,N)=(0.80,0.80) | Ww raw= 1.84 vs N-sym= 1.81 (-1.8%) | Asph/(2TRR) raw=+0.514, M3_gen=-0.020, nonAlf_R=+0.529
    C7_E12_SOLO         (r=202.1 Rs): a_p(T,N)=(0.68,0.80) | Ww raw= 0.68 vs N-sym= 0.69 (+1.0%) | Asph/(2TRR) raw=+0.479, M3_gen=+0.288, nonAlf_R=+0.359
    -> SolO N-sym median error = -1.65% (range [-3.3%, +1.0%])

  [2b. Audit & Exact Zero-Residual Decomposition on PSP SPAN-i (6 Alfvenic conjunction windows)]:
    C1_E23_PSP   (SQTN  , r=10.1 Rs): a_p(T,N)=(0.64,0.99) a_cmN=1.00 vs a_W=1.01 | Ww 25.18->29.18 (+15.9%)
      Asph/(2TRR): raw=+0.297 -> 2NN=+0.032, rec=+0.044 (drop +0.253, 85%) | M3_W=+0.035, M3_gen=+0.059 (sc=+0.054)
      Exact decomp of rec (+0.044) = M3_gen_sc(+0.054) + nonAlf_R(+0.027) + nonAlf_TN(-0.040) + Cov(rho,v^2)(-0.016) + drift(+0.020) + B_comp/b0(-0.001)
    C2_E19_PSP   (SQTN  , r=11.6 Rs): a_p(T,N)=(0.79,1.00) a_cmN=0.97 vs a_W=1.01 | Ww  8.67-> 9.28 ( +7.0%)
      Asph/(2TRR): raw=+0.315 -> 2NN=+0.197, rec=+0.177 (drop +0.138, 44%) | M3_W=+0.032, M3_gen=+0.088 (sc=+0.074)
      Exact decomp of rec (+0.177) = M3_gen_sc(+0.074) + nonAlf_R(+0.114) + nonAlf_TN(-0.013) + Cov(rho,v^2)(-0.006) + drift(+0.009) + B_comp/b0(-0.002)
    C3_E11F_PSP  (SPAN-i, r=13.3 Rs): a_p(T,N)=(0.66,1.05) a_cmN=1.04 vs a_W=1.02 | Ww  7.09-> 8.00 (+12.8%)
      Asph/(2TRR): raw=+0.396 -> 2NN=+0.174, rec=+0.215 (drop +0.181, 46%) | M3_W=+0.064, M3_gen=+0.025 (sc=+0.025)
      Exact decomp of rec (+0.215) = M3_gen_sc(+0.025) + nonAlf_R(+0.025) + nonAlf_TN(-0.020) + Cov(rho,v^2)(+0.167) + drift(+0.017) + B_comp/b0(+0.000)
    C4_E11A_PSP  (SPAN-i, r=13.6 Rs): a_p(T,N)=(0.79,1.04) a_cmN=1.04 vs a_W=1.02 | Ww  2.36-> 2.56 ( +8.6%)
      Asph/(2TRR): raw=+0.315 -> 2NN=+0.118, rec=+0.154 (drop +0.161, 51%) | M3_W=+0.060, M3_gen=+0.021 (sc=+0.019)
      Exact decomp of rec (+0.154) = M3_gen_sc(+0.019) + nonAlf_R(+0.080) + nonAlf_TN(-0.015) + Cov(rho,v^2)(+0.074) + drift(-0.004) + B_comp/b0(+0.001)
    C6_E15_PSP   (SQTN  , r=13.6 Rs): a_p(T,N)=(0.74,0.98) a_cmN=0.95 vs a_W=1.01 | Ww 10.40->11.00 ( +5.7%)
      Asph/(2TRR): raw=+0.418 -> 2NN=+0.333, rec=+0.316 (drop +0.102, 24%) | M3_W=+0.046, M3_gen=+0.141 (sc=+0.109)
      Exact decomp of rec (+0.316) = M3_gen_sc(+0.109) + nonAlf_R(+0.216) + nonAlf_TN(-0.020) + Cov(rho,v^2)(-0.015) + drift(+0.030) + B_comp/b0(-0.004)
    C7_E12_PSP   (SQTN  , r=25.1 Rs): a_p(T,N)=(0.53,0.98) a_cmN=0.95 vs a_W=1.01 | Ww  5.32-> 5.87 (+10.3%)
      Asph/(2TRR): raw=+0.299 -> 2NN=+0.103, rec=+0.093 (drop +0.205, 69%) | M3_W=+0.028, M3_gen=+0.111 (sc=+0.098)
      Exact decomp of rec (+0.093) = M3_gen_sc(+0.098) + nonAlf_R(+0.032) + nonAlf_TN(-0.031) + Cov(rho,v^2)(-0.028) + drift(+0.024) + B_comp/b0(-0.002)

  [2c. Direct SQTN vs raw SPAN-i Density-FOV Covariance Test on the 4 SQTN PSP Windows]:
    C1_E23_PSP : SQTN rec=+0.044 (Cov=-0.016, r(Np,dvN^2)=+0.078) -> raw SPAN-i rec=+0.345 (Cov=+0.099, r(Np,dvN^2)=-0.226)
    C2_E19_PSP : SQTN rec=+0.177 (Cov=-0.006, r(Np,dvN^2)=-0.067) -> raw SPAN-i rec=+0.283 (Cov=+0.072, r(Np,dvN^2)=-0.322)
    C6_E15_PSP : SQTN rec=+0.316 (Cov=-0.015, r(Np,dvN^2)=-0.087) -> raw SPAN-i rec=+0.361 (Cov=+0.046, r(Np,dvN^2)=-0.239)
    C7_E12_PSP : SQTN rec=+0.093 (Cov=-0.028, r(Np,dvN^2)=+0.091) -> raw SPAN-i rec=+0.243 (Cov=-0.052, r(Np,dvN^2)=-0.105)

====================================================================================
SECTION 3: 7 DISJOINT MULTI-SPACECRAFT CONJUNCTION BUDGETS & SB/PATCH PARTITION
====================================================================================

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

  [Section 3b: Exact Additive Sub-Population Partition (Discrete SBs z>0.25 & 10-min Patches)]:
    --- DISCRETE SWITCHBACKS (z > 0.25) ---
      C1_E23_PCHL_Triple        : Ww 0.00( 0.0%)->0.59(47.4%) | dWw=-0.59 ( -2.1%) | W_mech: loc=+1.86 ( 8.4% of Ww_mech, env=[ 3.1%,16.4%],  3.1% of dW_KG), div=+0.41 ( 1.8%) | W_diss_sub - T_amb->sub: loc=-2.45, div=-1.00 (W_diss_tot=5.85) | T_RR=0.0%->26.0%->68.2%
      C2_E19_AlfSlow_Left_Triple: Ww 0.86( 8.5%)->0.08(19.5%) | dWw=+0.78 ( +8.1%) | W_mech: loc=+1.10 (18.4% of Ww_mech, env=[ 7.5%,37.6%],  6.4% of dW_KG), div=+0.80 (13.4%) | W_diss_sub - T_amb->sub: loc=-0.32, div=-0.02 (W_diss_tot=3.73) | T_RR=14.3%->54.6%->17.2%
      C3_E11_Fast_Rivera24      : Ww 0.33( 4.1%)->0.07(23.1%) | dWw=+0.26 ( +3.4%) | W_mech: loc=+0.25 ( 7.4% of Ww_mech, env=[ 2.2%,19.9%],  3.4% of dW_KG), div=+0.11 ( 3.2%) | W_diss_sub - T_amb->sub: loc=+0.01, div=+0.15 (W_diss_tot=4.27) | T_RR=7.9%->34.3%
      C4_E11_AlfSlow_Rivera25   : Ww 0.00( 0.0%)->0.01( 3.3%) | dWw=-0.01 ( -0.5%) | W_mech: loc=+0.02 ( 1.3% of Ww_mech, env=[ 0.0%, 3.6%],  0.3% of dW_KG), div=+0.01 ( 0.7%) | W_diss_sub - T_amb->sub: loc=-0.03, div=-0.02 (W_diss_tot=0.80) | T_RR=0.0%->3.7%
      C5_E11_Slow_Rivera25      : Ww 0.00( 0.0%)->0.01(14.7%) | dWw=-0.01 ( -1.5%) | W_mech: loc=+0.03 ( 4.6% of Ww_mech, env=[ 0.0%,14.4%],  0.4% of dW_KG), div=+0.00 ( 0.4%) | W_diss_sub - T_amb->sub: loc=-0.04, div=-0.02 (W_diss_tot=0.33) | T_RR=0.0%->32.4%
      C6_E15_Fast_SQTN          : Ww 0.80( 7.3%)->0.39(32.7%) | dWw=+0.41 ( +4.2%) | W_mech: loc=+0.69 (12.1% of Ww_mech, env=[ 5.3%,23.8%],  3.9% of dW_KG), div=+0.37 ( 6.5%) | W_diss_sub - T_amb->sub: loc=-0.28, div=+0.04 (W_diss_tot=4.08) | T_RR=10.5%->34.7%
      C7_E12_Fast_SQTN          : Ww 1.16(19.8%)->0.07(12.0%) | dWw=+1.10 (+20.6%) | W_mech: loc=+0.50 (14.8% of Ww_mech, env=[12.0%,16.3%],  5.9% of dW_KG), div=+0.62 (18.5%) | W_diss_sub - T_amb->sub: loc=+0.60, div=+0.48 (W_diss_tot=1.97) | T_RR=30.9%->11.6%
    --- 10-MIN SWITCHBACK PATCHES (<z>_10m > 0.10) ---
      C1_E23_PCHL_Triple        : Ww 0.00( 0.0%)->0.87(69.6%) | dWw=-0.87 ( -3.1%) | W_mech: loc=+3.35 (15.2% of Ww_mech, env=[ 5.7%,28.9%],  5.6% of dW_KG), div=+1.22 ( 5.5%) | W_diss_sub - T_amb->sub: loc=-4.22, div=-2.09 (W_diss_tot=5.85) | T_RR=0.0%->42.1%->91.3%
      C2_E19_AlfSlow_Left_Triple: Ww 0.00( 0.0%)->0.21(51.2%) | dWw=-0.21 ( -2.2%) | W_mech: loc=+1.79 (29.9% of Ww_mech, env=[ 4.6%,75.0%], 10.4% of dW_KG), div=+1.00 (16.8%) | W_diss_sub - T_amb->sub: loc=-2.00, div=-1.21 (W_diss_tot=3.73) | T_RR=0.0%->91.0%->53.4%
      C3_E11_Fast_Rivera24      : Ww 0.00( 0.0%)->0.15(52.1%) | dWw=-0.15 ( -1.9%) | W_mech: loc=+0.44 (12.9% of Ww_mech, env=[ 0.0%,44.2%],  6.0% of dW_KG), div=+0.05 ( 1.5%) | W_diss_sub - T_amb->sub: loc=-0.59, div=-0.20 (W_diss_tot=4.27) | T_RR=0.0%->72.4%
      C4_E11_AlfSlow_Rivera25   : Ww 0.00( 0.0%)->0.06(19.8%) | dWw=-0.06 ( -2.9%) | W_mech: loc=+0.12 ( 8.4% of Ww_mech, env=[ 0.0%,22.7%],  1.9% of dW_KG), div=+0.07 ( 5.0%) | W_diss_sub - T_amb->sub: loc=-0.18, div=-0.14 (W_diss_tot=0.80) | T_RR=0.0%->19.7%
      C5_E11_Slow_Rivera25      : Ww 0.00( 0.0%)->0.04(46.0%) | dWw=-0.04 ( -4.5%) | W_mech: loc=+0.10 (16.4% of Ww_mech, env=[ 0.0%,51.3%],  1.4% of dW_KG), div=+0.03 ( 4.7%) | W_diss_sub - T_amb->sub: loc=-0.15, div=-0.07 (W_diss_tot=0.33) | T_RR=0.0%->90.6%
      C6_E15_Fast_SQTN          : Ww 0.00( 0.0%)->0.73(61.4%) | dWw=-0.73 ( -7.5%) | W_mech: loc=+1.04 (18.1% of Ww_mech, env=[ 0.0%,49.3%],  5.9% of dW_KG), div=+0.23 ( 3.9%) | W_diss_sub - T_amb->sub: loc=-1.77, div=-0.96 (W_diss_tot=4.08) | T_RR=0.0%->61.5%
      C7_E12_Fast_SQTN          : Ww 1.80(30.6%)->0.22(40.0%) | dWw=+1.58 (+29.7%) | W_mech: loc=+1.07 (31.9% of Ww_mech, env=[29.0%,37.2%], 12.6% of dW_KG), div=+1.04 (31.1%) | W_diss_sub - T_amb->sub: loc=+0.51, div=+0.54 (W_diss_tot=1.97) | T_RR=37.8%->41.8%
    --- Threshold Sensitivity of Local Wave-Work Share W_mech_sub(loc)/W_mech_w & Flux-Loss Share dWw_sub/dWw ---
      C1_E23_PCHL_Triple         | sb15: dW= -0.7%, Wloc=17.7%, Wdiv= 6.9% | sb25: dW= -2.1%, Wloc= 8.4%, Wdiv= 1.8% | sb50: dW= -1.3%, Wloc= 2.5%, Wdiv= 0.2% | patch: dW= -3.1%, Wloc=15.2%, Wdiv= 5.5%
      C2_E19_AlfSlow_Left_Triple | sb15: dW=+19.2%, Wloc=30.6%, Wdiv=24.8% | sb25: dW= +8.1%, Wloc=18.4%, Wdiv=13.4% | sb50: dW= -0.3%, Wloc= 4.0%, Wdiv= 2.0% | patch: dW= -2.2%, Wloc=29.9%, Wdiv=16.8%
      C3_E11_Fast_Rivera24       | sb15: dW=+22.4%, Wloc=22.1%, Wdiv=19.3% | sb25: dW= +3.4%, Wloc= 7.4%, Wdiv= 3.2% | sb50: dW= -0.5%, Wloc= 3.1%, Wdiv= 0.0% | patch: dW= -1.9%, Wloc=12.9%, Wdiv= 1.5%
      C4_E11_AlfSlow_Rivera25    | sb15: dW= -3.9%, Wloc= 9.3%, Wdiv= 3.3% | sb25: dW= -0.5%, Wloc= 1.3%, Wdiv= 0.7% | sb50: dW= +0.0%, Wloc= 0.0%, Wdiv= 0.0% | patch: dW= -2.9%, Wloc= 8.4%, Wdiv= 5.0%
      C5_E11_Slow_Rivera25       | sb15: dW= -3.9%, Wloc=13.0%, Wdiv= 2.4% | sb25: dW= -1.5%, Wloc= 4.6%, Wdiv= 0.4% | sb50: dW= +0.0%, Wloc= 0.0%, Wdiv= 0.0% | patch: dW= -4.5%, Wloc=16.4%, Wdiv= 4.7%
      C6_E15_Fast_SQTN           | sb15: dW=+15.5%, Wloc=22.2%, Wdiv=17.3% | sb25: dW= +4.2%, Wloc=12.1%, Wdiv= 6.5% | sb50: dW= -1.1%, Wloc= 2.8%, Wdiv= 0.8% | patch: dW= -7.5%, Wloc=18.1%, Wdiv= 3.9%
      C7_E12_Fast_SQTN           | sb15: dW=+42.8%, Wloc=31.5%, Wdiv=38.1% | sb25: dW=+20.6%, Wloc=14.8%, Wdiv=18.5% | sb50: dW= +3.2%, Wloc= 3.0%, Wdiv= 3.3% | patch: dW=+29.7%, Wloc=31.9%, Wdiv=31.1%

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

====================================================================================
SECTION 4: MULTI-DISTANCE EMPIRICAL TESTS OF THEOREMS M1 - M4 & SQUIRE+22 AUDIT
====================================================================================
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

  [TEST M3+M4 - Generalized Arbitrary-Azimuth Parker-Spiral Stress] 30-min ALL Phi_P N=832:
    obs T_RR^multi / P_w^WKB      : mean=0.984 (med=1.029)
    Gen Thm M3+M4(Phi,eta,C12)    : mean=0.895 (med=0.946), RMSE=0.192, r=+0.665 (p=3.59e-107), r_s=+0.647 (r^2=44.2%)
    Axi Thm M3+M4(Phi_mean,eta=0) : mean=0.880 (med=0.938), RMSE=0.211, r=+0.610 (p=4.50e-86) (r^2=37.3%)
    Axi Thm M3+M4(Phi_med, eta=0) : mean=0.898 (med=0.952), RMSE=0.202, r=+0.614 (p=1.98e-87), r_s=+0.622 (r^2=37.7%)
    #10401 isotropic radial       : mean=0.977 (med=0.994), RMSE=0.214, r=+0.302 (p=5.54e-19) (r^2=9.1%)
    Mean residual (obs - Gen) = +0.090 vs non-Alfvenic radial kinetic stress mean = +0.087 (r=+0.683)
    30-min observed eta: med=-0.022, IQR=[-0.330, +0.248]
    High-spiral subset (Phi_mean > 30 deg, N=326): Gen r=+0.569 (r^2=32.4%, RMSE=0.239) vs Axi r=+0.450 (r^2=20.2%, RMSE=0.275) | med eta=-0.201, IQR=[-0.472,+0.132]

  [TEST M4 - Generalized Critical Parker Angle Phi_P*(eta) & Wave Poynting] N=57 Alfvenic blocks:
    Phi_P in [ 0,20) deg (N=24, med= 9.5 deg, med Phi*(eta)=55.2 deg): med SB dB2=21.5% | med SB Poynting=+17.2%
    Phi_P in [20,40) deg (N=17, med=32.2 deg, med Phi*(eta)=54.9 deg): med SB dB2=37.7% | med SB Poynting=+24.3%
    Phi_P in [40,55) deg (N= 7, med=49.3 deg, med Phi*(eta)=53.8 deg): med SB dB2=42.7% | med SB Poynting=+19.3%
    Phi_P in [55,90) deg (N= 9, med=63.0 deg, med Phi*(eta)=54.7 deg): med SB dB2=34.3% | med SB Poynting= +5.4%
    Spearman(Thm M4 factor, W_S_wave/W_w_WKB): med-Phi axi=+0.692 (p=2.44e-09) | mean-Phi axi=+0.757 (p=9.38e-12) | Gen(Phi,eta,C12)=+0.863 (p=6.08e-18)

  [Squire+22 (arXiv:2205.09455) Azimuthal Polarization & Tangential Skewness Audit] N=125 survey blocks:
    PSP  (N=81, N_sb=20, med Phi_mean= 5.9 deg): eta med=+0.029 IQR=[-0.18,+0.14] | eta_TN med=-0.009 | C12 med=-0.0004 | SB(z>.25): eta_TN med=+0.042 (mean=-0.006), b_T' med=+0.177 (mean=+0.151)
    SOLO (N=19, N_sb=16, med Phi_mean=30.6 deg): eta med=-0.023 IQR=[-0.37,+0.16] | eta_TN med=-0.072 | C12 med=-0.0102 | SB(z>.25): eta_TN med=+0.085 (mean=+0.078), b_T' med=+0.037 (mean=-0.050)
    WIND (N=25, N_sb=22, med Phi_mean=44.5 deg): eta med=-0.005 IQR=[-0.28,+0.13] | eta_TN med=+0.000 | C12 med=-0.0002 | SB(z>.25): eta_TN med=-0.109 (mean=-0.101), b_T' med=-0.017 (mean=-0.064)

====================================================================================
SECTION 5: RADIAL EVOLUTION (9.9 - 215 Rs) & LOCAL INSIDE-SB TEMPERATURE CONTRASTS
====================================================================================
  9.9-14 Rs  (N=22, r= 13.2 Rs, MA=0.74): Ww= 8.65 | SB= 3.5% [P_SB= 0.0%, P_amb= 0.0%, IP_SB= 3.5%, IP_q=96.5%] | Tp_aniso=2.55 vd=132.4 LamP=-0.030 Lamd=+0.011
  14-22 Rs   (N=29, r= 17.8 Rs, MA=1.02): Ww= 4.96 | SB= 5.2% [P_SB= 0.9%, P_amb= 2.8%, IP_SB= 4.3%, IP_q=92.0%] | Tp_aniso=1.70 vd=110.8 LamP=-0.024 Lamd=+0.012
  22-35 Rs   (N=30, r= 26.7 Rs, MA=1.86): Ww= 4.30 | SB=14.7% [P_SB= 9.6%, P_amb=11.5%, IP_SB= 5.1%, IP_q=73.8%] | Tp_aniso=1.29 vd= 98.7 LamP=-0.011 Lamd=+0.027
  55-140 Rs  (N=16, r= 76.3 Rs, MA=5.93): Ww= 0.81 | SB=32.2% [P_SB=30.4%, P_amb=28.6%, IP_SB= 1.8%, IP_q=39.2%] | Tp_aniso=0.84 vd=  n/a LamP=+0.080 Lamd=  n/a 
  180-220 Rs (N=28, r=215.0 Rs, MA=7.80): Ww= 0.36 | SB=34.5% [P_SB=33.2%, P_amb=25.0%, IP_SB= 1.3%, IP_q=40.5%] | Tp_aniso=0.96 vd= 29.7 LamP=+0.077 Lamd=+0.029

  [Local Inside-SB (z>0.25) vs Outside-SB (z<=0.10) Temperature Contrasts (NOT heating rates)]:
    PSP ALL    (N=7): Tp_par=2.28x, Tp_perp=1.43x, Tp_iso=1.59x | Ta=1.13x, Te=1.08x
    PSP FOV_OK (N=6): Tp_par=2.13x, Tp_perp=1.60x, Tp_iso=1.69x | Ta=1.28x, Te=1.05x
    SOLO ALL   (N=4): Tp_par=1.11x, Tp_perp=1.09x, Tp_iso=1.13x
    WIND ALL   (N=4): Tp_par=1.72x, Tp_perp=1.00x, Tp_iso=1.14x | Ta=1.08x, Te=0.93x

====================================================================================
ALL VERIFICATION ASSERTIONS PASSED (offline, zero warnings, elapsed 14.81 s)!
====================================================================================
```

## Sources

### Published & Preprint Literature (All Directly Opened and Read)
1. Squire, J., Johnston, Z., Mallet, A., & Meyrand, R. (2022), *On the properties of Alfvénic switchbacks in the expanding solar wind: the influence of the Parker spiral*, [arXiv:2205.09455](https://arxiv.org/abs/2205.09455) (Sec. III.2, IV.1–IV.2, V–VI, App. A).
2. Johnston, Z., Squire, J., Mallet, A., & Meyrand, R. (2022), *On the properties of Alfvénic switchbacks in the expanding solar wind: three-dimensional numerical simulations*, [arXiv:2205.09446](https://arxiv.org/abs/2205.09446) (Sec. IV.2.2, Fig. 7–9).
3. Raouafi, N. E., Matteini, L., Squire, J., et al. (2023), *Parker Solar Probe: Four Years of Discoveries at Solar Cycle Minimum*, Space Sci. Rev. 219, 8. [arXiv:2301.02727](https://arxiv.org/abs/2301.02727) (Sec. 4.2–4.4.3).
4. Rivera, Y. J., Badman, S. T., Stevens, M. L., et al. (2024), *In situ observations of large amplitude Alfvén waves heating and accelerating the solar wind*, Science 385, 962–966. [arXiv:2409.00267](https://arxiv.org/abs/2409.00267) (Main text, Fig. 4).
5. Rivera, Y. J., Badman, S. T., Verniero, J. L., et al. (2025), *Differentiating the Acceleration Mechanisms in the Slow and Alfvénic Slow Solar Wind*, ApJ 980, 70. [arXiv:2501.02163](https://arxiv.org/abs/2501.02163) (Tables 1–2, Eq. 5).
6. Badman, S. T., Fargette, N., Matteini, L., et al. (2026a), *Properties of Magnetic Switchbacks in the Near-Sun Solar Wind*, Space Sci. Rev. [arXiv:2601.04165](https://arxiv.org/abs/2601.04165) (Sec. 4.1.2, 4.2.1–4.2.2, 6.1).
7. Payne, D., Akhavan-Tafti, M., Goodwill, J., et al. (2026), *Conversion Layer Controls the Evolution of Magnetic Deflections Near the Alfvén Surface*, ApJL 1001, L29. [arXiv:2601.22321](https://arxiv.org/abs/2601.22321).
8. Choi, K.-E., Agapitov, O. V., Mozer, F., et al. (2026), *Wave Activity at MHD–ion Scales Associated with Switchbacks*, [arXiv:2606.28614](https://arxiv.org/abs/2606.28614).
9. Mallet, A., Shi, C., Tenerani, A., et al. (2026), *Evolution and Impact of Switchbacks Throughout the Heliosphere*, Space Sci. Rev. 222, 59. DOI: [10.1007/s11214-026-01311-9](https://doi.org/10.1007/s11214-026-01311-9); preprint [arXiv:2607.02709](https://arxiv.org/abs/2607.02709) (Sec. 2.1–2.3, 4.2, 4.5, 5).
10. Badman, S. T., Rivera, Y. J., Stevens, M. L., et al. (2026b), *Direct Measurement of Polar Coronal Hole-like Solar Wind in its Acceleration Phase*, [arXiv:2609.00318](https://arxiv.org/abs/2609.00318) (E23 3-SC PCH-L stream, Sec. 4–5, App. A).
11. Bourouaine, S. (2026), *Negative and Positive Cascade Rates of Slow Alfvénic Turbulence in Switchback and Non-switchback Intervals: Wind Observations*, [arXiv:2609.31886](https://arxiv.org/abs/2609.31886).
12. Ahmed, L. Y., Stevens, M. L., Badman, S. T., Rivera, Y. J., et al. (2026), *Tracing the Radial Evolution of Switchback Patches into Microstreams in Alfvénic Slow Solar Wind Using Physics Informed Dynamic Time Warping (Pi-DTW)*, [arXiv:2611.39234](https://arxiv.org/abs/2611.39234) (E19 3-SC stream, Eq. 4).
13. Prior Physics Commons submissions and reviewer comments: [OpenRSI-Foundation/physics-commons#10401](https://github.com/OpenRSI-Foundation/physics-commons/issues/10401) and [OpenRSI-Foundation/physics-commons#11921](https://github.com/OpenRSI-Foundation/physics-commons/issues/11921).

### Calibrated NASA CDAWeb HAPI Datasets (`https://cdaweb.gsfc.nasa.gov/hapi/data`)
Cached offline in [pc4218_multispecies_data.npz](file:///workspace/submission/PC-004218/pc4218_multispecies_data.npz) (SHA-256 `922ff1bc178af7df94ccbce149dba9ec92dd68471f51216bffb77903b0ac78d7`; provenance in [pc4218_data_provenance.json](file:///workspace/submission/PC-004218/pc4218_data_provenance.json)):
- **PSP:** `PSP_FLD_L2_MAG_RTN_4_SA_PER_CYC`, `PSP_SWP_SPI_SF00_L3_MOM`, `PSP_SWP_SPI_SF0A_L3_MOM`, `PSP_FLD_L3_SQTN_RFS_V1V2`.
- **Solar Orbiter:** `SOLO_COHO1HR_MERGED_MAG_PLASMA`, `SOLO_L2_MAG-RTN-NORMAL`, `SOLO_L2_SWA-PAS-GRND-MOM`, `SOLO_L3_RPW-BIA-DENSITY-10-SECONDS`.
- **Wind:** `WI_H3-RTN_MFI@1`, `WI_PM_3DP`, `WI_H1_SWE_RTN`, `WI_H5_SWE`.

## Comparison with known results

A GitHub API search of `OpenRSI-Foundation/physics-commons` confirmed two prior issues for `PC-4218`: `#10401` (proton-only, `needs-changes`) and `#11921` (the previous version of this multi-species submission, `needs-changes`). The table below compares this revised work against the 2022–2026 published literature and `#10401`:

| Aspect | Published Literature (Squire+22; Rivera+24/25; Badman+26a,b; Mallet+26; Ahmed+26) | Earlier Submission `#10401` (proton-only) | This Revised Work (`PC-004218` Multi-Species Arbitrary-Azimuth) |
| :--- | :--- | :--- | :--- |
| **Analytical MHD framework** | Linear WKB (half-WKB factor-of-2 in Rivera+25 Eq. 5 & Ahmed+26 Eq. 4); expanding-box Parker-spiral skewness theory (Squire+22 `arXiv:2205.09455`) | Single-fluid, proton-only, isotropic, zero-drift, radial Theorems 1–3 (+ axisymmetric Poynting $\Phi_P$); $|B|$-WKB comparison artifact | **Exact multi-species ($p,\alpha,e$), gyrotropic ($\Lambda_P$), alpha-drifting ($\Lambda_d$) Theorems M1–M4 for arbitrary $\Phi_P$, azimuthal polarization $\eta\in[-1,+1]$, and tangential skewness $C_{12}$**: coordinate-free 3D tensor, trace invariance, Walén azimuthal invariance, and generalized critical angle $\Phi_P^*(\eta)=\arccos\sqrt{(1+\eta)/(3+\eta)}$ |
| **Empirical wave-stress & Poynting tests** | Not tested quantitatively against arbitrary-azimuth nonlinear constant-$|B|$ MHD | Unexplained $+0.11$ offset above isotropic Thm 3; no $\Phi_P$ or $\eta$ stress law | Across $N=832$ wave-band 30-min intervals, **Generalized M3+M4($\Phi,\eta,C_{12}$) achieves $r=+0.665$ ($r^2=44.2\%$, $\mathrm{RMSE}=0.192$)** vs. axisymmetric $r=+0.614$ ($37.7\%$) and `#10401` $r=+0.302$ ($9.1\%$); on $\Phi>30^\circ$ ($N=326$), $r$ rises $+0.450\to +0.569$; on $N=57$ Poynting blocks, Spearman rises $+0.692\to +0.863$ ($p=6.1\times 10^{-18}$) |
| **PSP SPAN-i $+V_T$ FOV audit & stress anisotropy** | Qualitative $+V_T$ FOV caveats (Badman+26a,b; Laker+24) | Unaudited raw `RTN` moments; large near-Sun $A_{\rm sph}/(2T_{RR})\approx +0.30$ | Quantifies $+5.7\text{--}15.9\%$ $+V_T$-clipping deficit in PSP $W_w$ (SolO validation $-1.65\%$) and provides an **exact zero-residual decomposition** of $A_{\rm sph}/(2T_{RR})$: $+V_T$ clipping removes $24\text{--}85\%$ of raw anisotropy, leaving $+0.093\text{--}+0.333$ on 5/6 windows from finite-$\alpha$ `M3_gen` (`C7_E12`), genuine non-Alfvénic radial speed variance (`C2_E19`, `C6_E15`, also present on unclipped SolO), and E11 raw SPAN-i density dropouts (`C3`, `C4`) |
| **Conjunction coverage & momentum closure** | Single-stream E11 (Rivera+24/25; Table 2 timestamp typo); E23 PCH-L & E19 budgets left open/half-WKB | 9 windows (overlapping `Ep3a`/`Ep3b`); stops at $13.3\,R_\odot$; proton-only wave work only ($62\text{--}73\%$ unclosed) | **7 strictly disjoint conjunctions** down to **$10.1\,R_\odot$ ($M_A=0.65$)**, two 3-SC alignments (`C1_E23`, `C2_E19_L`), **full multi-species momentum closure $75.3\text{--}115.6\%$** (incl. `C1_E23` $92.4\%$ with $17.6\%$ helium), exact CGL First Law ($\le 4.3\times 10^{-5}$), and 7-for-7 perpendicular bulk proton CGL heating ($84.0\text{--}103.7\%$) |
| **Switchback / patch vs. ambient partition** | Rivera+24/25 & Ahmed+26 did not partition work/heating by switchback vs. ambient; Mallet+26 §5 lists energy partition as open | Split only $|\delta\mathbf{B}|^2$ and $\Delta W_w$ on proton-only streams | **Exact additive sub-population partitions** of $W_w$, $\Delta W_w$, and $W_{\rm mech,w}$ (local force-weighted + step envelopes + conservative divergence) across $z>0.15/0.25/0.50$ and 10-min patches: SBs ($z>0.25$) supply $1.3\text{--}18.4\%$ of $W_{\rm mech,w}$ on $10\text{--}14\,R_\odot$ starts vs. $14.8\%$ ($31.9\%$ patch) from $25.1\,R_\odot$ (`C7_E12`); establishes lower bounds on $\mathcal{T}_{\rm amb\to SB}>0$ on growing streams while explicitly recognizing the $W_{\rm diss,w}^{\rm sub}-\mathcal{T}_{\rm amb\to sub}$ degeneracy and non-equivalence of temperature contrasts to heating rates |
