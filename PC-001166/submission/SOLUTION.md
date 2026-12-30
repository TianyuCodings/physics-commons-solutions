# Quantitative Attribution and Two-Channel Mechanochemical Tests for the Asymmetric Torque–Speed Curves of the *E. coli* Flagellar Motor (PC-001166)

## Result

Anchored consistently to **Yuan, Fahrner, Turner, & Berg (2010)** (*PNAS* 107:12846–12849, Fig. 1, RP437-derived locked strains: CCW torque falls $\approx 10\%$ up to the knee $f_K = 190\text{ Hz}$ and reaches zero at $f_{0,\text{CCW}} = 285\text{ Hz}$, giving $u_K = 190/285 = 2/3$ and $\tau_K/\tau_0 = 0.90$; CW torque declines linearly from the same stall torque to $f_{0,\text{CW}} = 265\text{ Hz}$, giving $r_0 = 265/285 = 0.929825$ and $\tau_{\text{CW}}(f_K)/\tau_0 = 1 - 190/265 = 0.283019$), the observed CCW-to-CW torque ratio at the CCW knee is
$$R_{\text{obs}}(f_K) \equiv \frac{\tau_{\text{CCW}}(190\text{ Hz})}{\tau_{\text{CW}}(190\text{ Hz})} = \mathbf{3.180}$$
($2.88\text{–}3.41$ over $f_K \in [185, 195]\text{ Hz}$, $\tau_K/\tau_0 \in [0.87, 0.90]$; $R_{\text{eq}} = 2.700$ at equal $f_0 = 285\text{ Hz}$; same-bead switching speed ratio $S_{\text{obs}} = 1.617$ at the CCW knee load). We test the published two-channel hook-switch mechanism, clarify hook-elasticity provenance, and quantitatively attribute $R_{\text{obs}}$ via both conditional remainder factorization and independent factorial/Shapley switching in a single unified model that reproduces both curves:

1. **Hook elasticity provenance and direct quantitative test of the published Das & Ge two-channel model (`arXiv:2109.01813` Eqs. 1–8; abstract of Das, Xing, Sharma, & Ge, 2026):**
   - *Stiffness provenance:* Directly measured *E. coli* hook elasticities are the low-twist torsional stiffness $k_\phi \approx 400.0\text{ pN}\cdot\text{nm/rad}$ for $\lesssim 180^\circ$ twist in either direction (Block, Blair, & Berg, 1989; *cited*—not re-measured—by Nord et al., 2022), *in vivo* bending stiffnesses $\kappa_{h,\text{CCW}} = 3036.4 \pm 709.1\text{ pN}\cdot\text{nm/rad}$ and $\kappa_{h,\text{CW}} = 6818.2 \pm 1363.6\text{ pN}\cdot\text{nm/rad}$ (ratio $2.2455\times$, Zhang et al., 2023), and dynamic CCW bending stiffening up to $\kappa_{h,\text{CCW}} \approx 18{,}181.8\text{ pN}\cdot\text{nm/rad}$ ($EI \sim 10^{-24}\text{ N}\cdot\text{m}^2$, Nord et al., 2022). By contrast, **active CW torsional stiffness $k_{\phi,\text{CW}}$ ($\kappa_{\text{sp,CW}}$) is unmeasured**: $898.2\text{ pN}\cdot\text{nm/rad} = 400.0 \times 2.2455$ is a **bending-ratio-scaled estimate**, not a measurement, and Flynn & Ma (2004)'s $EI/GJ = 0.0512$ ($\lambda = 0.05$) is purely computational ($148\times$ smaller than experimental $EI_{\text{CCW}}/GJ = 7.59$).
   - *Scope of fixed-curve Kirchhoff–Stokes bounds (Section 1):* Steady-state 3D Kirchhoff–Stokes conservation bounds hook fluid drag ($\le 0.7321\text{ pN}\cdot\text{nm} = 0.0488\%$ of $1500\text{ pN}\cdot\text{nm}$ at $285\text{ Hz}$), excludes memoryless linear-motor power amplification ($P_{\text{CCW}}(u_K) = 0.6000\,\tau_0\omega_0 = 2.400\,P_{\max}^{\text{lin}}$, Theorem 1A), fixed-curve Cardan spinning switches ($\omega_{\text{rev}}/\omega_r \le 1/2$, capping $0.356\,\mu\text{m}$ bead revolution at $23.5\text{–}78.8\text{ Hz}$ vs. $265\text{ Hz}$, while $5\,\mu\text{m}$ filaments spin in *both* directions with $\omega_{\text{rev}}/\omega_r = 0.00244\text{–}0.00281$, Theorem 1B), and monotone internal hook dissipation ($u_{0,\text{visc}} \le 0.761$, $u_{0,\text{mono}} \le 0.790$ vs. $r_0 = 0.9298$; CW bending energy $U_{\text{CW}} = 73.3\text{ pN}\cdot\text{nm}$ is $2.25\times$ smaller than CCW $164.7\text{ pN}\cdot\text{nm}$, Theorem 1C). Theorems 1A–1C do **not** rule out state-dependent timescale-separation hook switching.
   - *Exact two-channel Das & Ge test (Section 2):* Evaluating Das & Ge (`arXiv:2109.01813` Eqs. 1–8, with separate revolution channel $\theta_{\text{rev}}, \zeta_{\text{rev}}^B, \kappa_h\sin\psi$ and spinning channel $\theta_{\text{sp}}, \zeta_{\text{sp}}^B, \kappa_{\text{sp}}$; full text of Das et al., 2026 is embargoed until 2027-09-15) via an exact weighted center-of-drag deterministic-wait solver and an unconditionally stable batched 3-coordinate Brownian Langevin solver (decaying matrix exponentials + $2\times 2$ continuous Lyapunov covariance, verified for $dt/2$ convergence, FDT/reciprocity, and delta-method standard errors) proves that linear-response two-channel compliance is governed by $1/\kappa_{\text{eff}}^{\text{2ch}} = w_{\text{rev}}^2/(\kappa_h\sin\psi) + w_{\text{sp}}^2/(\kappa_{\text{sp}}\cos\psi)$ ($\Lambda_{\text{eff}}^{\text{2ch}} = \kappa_{\text{eff}}^{\text{2ch}}\Delta\theta/\tau_0$, refined by per-channel step saturation when channel stiffnesses diverge):
     - At Das & Ge (2021)'s published parameters (CCW $\kappa_h = 411, \kappa_{\text{sp}} = 8220, \psi = 85^\circ, w_{\text{rev}} = 0.915$; CW $\kappa_h = 13{,}604, \kappa_{\text{sp}} = 272{,}082, \psi = 0.7^\circ, w_{\text{rev}} = 0.03$), the two-channel model reproduces both their CCW plateau ($y(190\text{ Hz}) = 0.8966$ det / $0.869 \pm 0.008$ Brownian; revolution carries $91.5\%$, spinning $8.5\%$) and linear CW curve ($y(190\text{ Hz}) = 0.3460$ det / $0.347 \pm 0.010$ Brownian; spinning carries $97.1\%$, revolution $2.9\%$; ratio **$2.591\times$** det / **$2.500\times$** Brownian) via a $232\text{–}559\times$ jump in $\kappa_{\text{eff}}^{\text{2ch}}$.
     - Substituting directly measured bending stiffnesses (Zhang et al., 2023) and low-twist torsional stiffness (Block et al., 1989) into the same two-channel model **reverses the sign** of the asymmetry when switching $\psi: 85^\circ \to 0.7^\circ$, because measured torsion ($400\text{ pN}\cdot\text{nm/rad}$) is $7.59\times$ softer than measured CCW bending ($3036.4\text{ pN}\cdot\text{nm/rad}$): CCW $y(190\text{ Hz}) = 0.8438$ det ($0.767 \pm 0.010$ Brownian) is *lower* than CW $0.9103$ det ($0.881 \pm 0.008$ Brownian) at $\kappa_{\text{sp,CW}} = 400$ and $0.9028$ det ($0.859 \pm 0.007$ Brownian) at the bending-ratio-scaled estimate $898.2\text{ pN}\cdot\text{nm/rad}$.
     - Sweeping the unmeasured active CW torsional stiffness shows that linearizing CW ($y(190\text{ Hz}) \le 0.38\text{–}0.39$) in Das & Ge's two-channel model requires **both** an unmeasured $\gtrsim 125\times$ CW torsional stiffening above Block et al.'s $400\text{ pN}\cdot\text{nm/rad}$ ($\kappa_{\text{sp,CW}} \gtrsim 5 \times 10^4\text{ pN}\cdot\text{nm/rad}$) **and** a bent-to-straight switch ($\psi: 85^\circ \to 0.7^\circ$). Even before measuring $\kappa_{\text{sp,CW}}$, four independent direct experimental observations obstruct this two-channel switch: (i) Zhang et al.'s measured $\kappa_{h,\text{CCW}} = 3036.4 > \kappa_h^{(sc)} = 960$ already degrades CCW to $0.767 \pm 0.010$ Brownian ($0.696 \pm 0.010$ with Flynn–Ma $20\times$, $0.3749$ det under Das & Ge's Hill equation $\psi(\kappa_h)$ across $\gamma \in [1.83, 3.34]$); (ii) Nord et al. (2022)'s measured CCW dynamic stiffening ($\kappa_h = 18{,}182$) collapses CCW to $0.486 \pm 0.016$ Brownian ($0.4968$ det); (iii) Yuan et al. (2010) Fig. 2A's bead orbits ($r_{\text{CW}}/r_{\text{CCW}} = 1.14 \pm 0.13 \implies \psi \approx 60^\circ, w_{\text{rev}} \approx 0.70$, leaving CW concave at $0.692 \pm 0.011$ Brownian for $898.2$ est. and $0.5343$ det even at $\kappa_{\text{sp,CW}} = 136{,}364$) and fixed-alignment full-length filaments ($w_{\text{rev}} = 0.003$, pure spinning in both directions, $y = 0.9072 \to 0.9022$); and (iv) single-stator scaling $\Lambda_{\text{eff}}^{\text{2ch}} \propto 1/N_s$ collapsing $N_s = 1$ CCW to $0.4240$ det ($0.3875$ 1-ch stochastic wait) at Zhang's $\kappa_h = 3036.4$, contradicting Lo et al. (2013).
2. **Dual quantitative attribution at $f_K = 190\text{ Hz}$ ($R_{\text{obs}} = 3.180$, Section 3):**
   - *A. Empirical multiplicative factorization — explicitly conditional remainder bounds:* Writing $R_{\text{obs}} = R_{\text{rem}} \cdot R_{\text{cb}} \cdot R_{\text{geom}} = 3.1800$ with exact additive log-ratio share $w_i^{(\ln)} \equiv \ln R_i/\ln R_{\text{obs}}$ ($\ln R_{\text{obs}} = 1.1569$), the factor $R_{\text{rem}} \equiv y_{1,\text{CCW}}/y_{1,\text{CW}}$ is a **post-remodeling, post-orbit-drag remainder under an assumed factorization and Wadhwa et al. (2021) catch-bond recruitment law** ($N_{\max} = 11$, $N_{\text{ss}}(0) \in [1.0, 2.0]$, $N_{\text{ss}}(1) \in [9.5, 10.5]$), because dynamic hook compliance is not factored out of $R_{\text{rem}} \cdot R_{\text{cb}} \cdot R_{\text{geom}}$ and remains inside $w_{\text{rem}}^{(\ln)} = w_{\text{cycle}}^{(\ln)} + w_{\text{comp}}^{(\ln)}$. Under upper-bound full steady-state Fig. 1 equilibration, catch-bond remodeling accounts for **$35.8\text{–}47.4\%$** of $\ln R_{\text{obs}}$ ($R_{\text{geom}} = 1.00$; **$32.2\text{–}43.1\%$** with max $0.356\,\mu\text{m}$ bead orbit drag $R_{\text{geom}} = 1.10$, $w_{\text{geom}}^{(\ln)} = \mathbf{8.2\%}$), leaving a conditional remainder $w_{\text{rem}}^{(\ln)} = \mathbf{52.6\text{–}64.2\%}$ ($48.7\text{–}59.5\%$ at $R_{\text{geom}} = 1.10$; excess-over-1 solo remainder $38.4\text{–}50.6\%$ and marginal remodeling $49.4\text{–}61.6\%$). In frozen-$N$ Fig. 2A switching ($S_{\text{obs}} = 1.617$, $w_{\text{cb}}^{(\ln)} = 0\%$), orbit-drag bias is at most **$19.8\%$** of $\ln S_{\text{obs}}$ (conservative constant-torque bound; **$11.3\%$** with linear-CW torque recovery; $0\%$ for filaments and gold beads), leaving **$80.2\text{–}100\%$** ($88.7\text{–}100\%$ linear-CW) as post-orbit-drag remainder (cycle + dynamic hook compliance).
   - *B. Independent-switching attribution in one unified model reproducing both curves (zero remainder):* Constructing a thermodynamically reciprocal (exact FDT equipartition to $10^{-12}$) and power-conserving ($P_{\text{out}} \le \tau_0\omega$, $P_{\text{out}} \le P_{\text{proton}}$, $\max F_r \le \tau_0$) $N_s$-stator tug-of-war + contact-gating + two-channel flexible-hook + Wadhwa et al. catch-bond Brownian Langevin model calibrated to reproduce both Yuan et al. (2010) Fig. 1 curves simultaneously (all factorial corners strictly monotonic, $dt/2$ convergence verified) and toggling intrinsic cycle ($C$), two-channel hook compliance ($H_{\text{comp}}$), catch-bond stator occupancy ($N_{\text{cb}}$), and orbit-drag geometry ($H_{\text{geom}}$) independently yields exact additive Shapley shares summing to $100.0\%$:
     - *Regime U1 (frozen-$N$, $N_s = 10$, $k_{2,\text{CW}} = 0$, orbit-preserved Zhang+Block/scaled est. 2-ch hook, $R_{\text{tot}} = 3.196$):* **Cycle $+99.1\%$**, **Hook compliance $+0.9\%$** at $R_{\text{geom}} = 1.00$ (**Cycle $+91.6\%$**, **Hook compliance $+0.9\%$**, **Hook orbit-drag $+7.6\%$** at $R_{\text{geom}} = 1.10$). Under bent-to-straight Zhang+Block/scaled est. switching ($R_{\text{tot}} = 3.095$), CW-corner sign reversal cancels CCW compliance to give **Hook compliance $+0.0\%$** (**Cycle $+100.0\%$**); even under Das & Ge's $662\times$ two-channel hook jump ($R_{\text{tot}} = 4.202$), **Cycle is $+88.5\%$** vs. **Hook compliance $+11.5\%$**.
     - *Regime U2 (full steady-state catch-bond, $N_{\text{ss}}(0) = 1.5, N_{\text{ss}}(1) = 10.0$, strictly bracketed across $N_s \in \{5, 6, 10\}$ with exact matched self-consistent endpoints $N_{\text{ss}} = 5.77 \to 9.56$, $R_{\text{tot}} = 3.189$):* Mechanistic 3-factor Shapley shares are **Cycle $+60.1\%$**, **Hook compliance $+2.2\%$**, **Catch-bond occupancy $+37.7\%$** at $R_{\text{geom}} = 1.00$ (4-factor at $R_{\text{geom}} = 1.10$: **Cycle $+55.5\%$**, **Hook compliance $+2.1\%$**, **Catch-bond $+34.8\%$**, **Hook orbit-drag $+7.6\%$**); causal 2-factor Shapley (self-consistent $N_{\text{ss}}(y_1)$ at each $(C, H)$ corner, identical $R_{\text{tot}} = 3.189$) gives **Cycle (+ downstream catch-bond) $+96.8\%$** vs. **Hook compliance (+ downstream catch-bond) $+3.2\%$**.
3. **C34 structural audit and closed-form diffusive theory of contact-dependent allosteric ion gating (`arXiv:2604.00470`, Section 4):**
   - Updating Zhu et al. (2026)'s $\alpha_{26} = 5/26$ to cryo-EM C34 stoichiometry ($\alpha_{34} = 5/34$, $1/\alpha_{34} = 6.80$) against Hosu, Vrabioiu, & Samuel (2025)'s directly reported $6.22 \pm 0.54$ (mean $\pm$ SD, $n = 36$) places zero slip at $+1.07\,\text{SD}$ ($\gamma_{34} \ge 0.9315$ at $+2\,\text{SD}$, $\Delta h$ shift $+0.44\,k_B T$ after $-0.5365\,k_B T$ drag-ratio factor); Johnson et al. (2024)'s $4.3\%$ CW C-ring contraction contradicts friction-wheel coupling ($f_{0,\text{CW}}/f_{0,\text{CCW}} = 1.0448 > 1$), supporting tooth-count meshing.
   - Closed-form diffusive Fokker–Planck analysis (verified to $5.935 \times 10^{-7}$ relative error, $4.000$ $O(h^2)$ Scharfetter–Gummel convergence) caps strictly monotonic single-step ($m=1$) Markov contact gating at $y_{\text{CCW}}(2/3) \le \mathbf{0.7751}$ ($\text{Pe}_f \to \infty$) and **$0.7354\text{–}0.7485$** at physiological $\text{Pe}_f = 6.74\text{–}11.70$ (vs. observed $0.90$), with $+8.6\%$ excursion collapsing $y_{\text{CCW}}(2/3)$ to $0.5441$; Erlang-2 ($0.8478$) or torque-modulated gating ($c = 1.0$: $0.8638$; and full matching $0.879\text{–}0.901$ in Section 3B) removes both obstructions.
4. **Falsifiable $\text{D}_2\text{O}$ kinetic isotope discriminator (Section 5):** Anchored to Yuan & Berg (2010; $\omega_0(\text{H}_2\text{O})/\omega_0(\text{D}_2\text{O}) = 1.53 \pm 0.14$, $\eta_{\text{D}_2\text{O}}/\eta_{\text{H}_2\text{O}} = 1.23$) and $\phi_m \in [0.0726, 0.18]$ ($0.150$ from Yuan et al., 2010), intrinsic ion gating pins $\text{KIE} \in [1.553, 1.596]$ and predicts that $\text{H}_2\text{O} \to \text{D}_2\text{O}$ at $0.50\,\omega_0(\text{H}_2\text{O})$ lowers CCW torque by only **$0.87\text{–}2.27\%$** ($1.86\%$ at $\phi_m = 0.150$) vs. **$53.0\%$** in CW at $0.50\,\omega_{0,\text{CW}}$ ($39.0\text{–}67.0\%$ across $\pm 1\sigma$; $23.3\text{–}61.2\times$ larger) and **$61.7\%$** at $0.50\,\omega_{0,\text{CCW}}$ ($45.4\text{–}77.9\%$ across $\pm 1\sigma$), and slows a fixed knee-load bead ($u_K = 2/3$) by **$1.230\times$** in CCW vs. **$1.359\text{–}1.365\times$** in CW ($1.301\text{–}1.425\times$ across $\pm 1\sigma$).

## Claim

partial result

## Which open part

PC-001166 asks what physical mechanism generates the divergent CCW (plateau-and-knee) and CW (nearly linear) torque–speed curves of *E. coli* at comparable stall torque and PMF, and how the asymmetry partitions across the rotor–stator ion-powered cycle and flexible-hook transmission. Two 2026 studies propose competing explanations—Das, Xing, Sharma, & Ge (*Biophys. J.*, 2026; precursor `arXiv:2109.01813`) invoke a two-channel hook-stiffness switch, whereas Zhu, Hu, Tu, & Cao (`arXiv:2604.00470`) invoke contact-dependent allosteric ion gating—without testing one another or decomposing catch-bond stator remodeling.

This work addresses the **quantitative model testing, attribution, and kinetic-constraint** part of PC-001166 on Yuan et al. (2010) Fig. 1 & Fig. 2A ($R_{\text{obs}} = 3.180$ at $f_K = 190\text{ Hz}$). It tests Das & Ge's published two-channel model (`arXiv:2109.01813` Eqs. 1–8) with explicit separation of measured vs. unmeasured hook stiffnesses; partitions $R_{\text{obs}}$ via both conditional remainder factorization and independent factorial/Shapley switching in one unified model reproducing both curves; audits `arXiv:2604.00470` under C34 symmetry and diffusive Fokker–Planck kinetics; and derives a $\text{D}_2\text{O}$ discriminator. Direct measurement of active CW hook torsional stiffness, direct inspection of the embargoed 2026 full text of Das et al., microscopic verification of CW proton release, and fixed-$N$ single-stator CW curves remain open.

## Derivation

### 1. Consistent Experimental Anchor, Hook-Elasticity Provenance, and Scoped Fixed-Curve Bounds

Throughout this paper we use **one consistent experimental dataset** from Yuan, Fahrner, Turner, & Berg (2010, *PNAS* 107:12846–12849, Fig. 1, RP437-derived locked strains JY32 $\pm$ pWB5 at $23^\circ\text{C}$):
- CCW torque falls $\approx 10\%$ between $0$ and $f_K = 190\text{ Hz}$ ($\tau_K/\tau_0 = 0.90$) and then drops linearly to zero at $f_{0,\text{CCW}} = 285\text{ Hz}$, giving $u_K = f_K/f_{0,\text{CCW}} = 190/285 = 2/3 \approx 0.6667$.
- CW torque decreases linearly from the same stall torque to zero at $f_{0,\text{CW}} = 265\text{ Hz}$, giving $r_0 = 265/285 = 0.929825$, $\tau_{\text{CW}}(190\text{ Hz})/\tau_0 = 1 - 190/265 = 75/265 = 0.283019$, and knee torque ratio $R_{\text{obs}}(190\text{ Hz}) = 0.90 / 0.283019 = \mathbf{3.180}$ ($2.88\text{–}3.41$ over $f_K \in [185, 195]\text{ Hz}$, $\tau_K/\tau_0 \in [0.87, 0.90]$; $R_{\text{eq}} = 2.700$ under equal $f_0 = 285\text{ Hz}$).
- At the CCW knee load $c_K = \tau_K/u_K = 1.350$, the same-bead switching speed ratio is $S_{\text{obs}} = u_K / [1/(c_K + 1/r_0)] = \mathbf{1.617}$ ($1.567$ at equal $f_0$).

#### 1.1 Hook Elasticity Provenance: Directly Measured vs. Unmeasured / Inferred Values
To avoid conflating direct measurements with inferred scalings or theoretical ratios, we explicitly separate the provenance of every hook mechanical parameter ($L_h = 55\text{ nm}$, $r_h = 10\text{ nm}$):

| Parameter | Value | Status / Provenance | Source |
|---|---:|---|---|
| Low-twist torsional stiffness $k_\phi$ | $400.0\text{ pN}\cdot\text{nm/rad}$ ($GJ = 2.20 \times 10^{-26}\text{ N}\cdot\text{m}^2$) | **Directly measured** on tethered paralyzed/de-energized cells via optical tweezers (linear for $\lesssim 180^\circ$ twist in either direction; stiffens beyond $\sim 180^\circ$). *Cited*—not re-measured—by Nord et al. (2022). | Block, Blair, & Berg (1989, 1991) |
| Active CCW bending stiffness $\kappa_{h,\text{CCW}} = EI_{\text{CCW}}/L_h$ | $3036.4 \pm 709.1\text{ pN}\cdot\text{nm/rad}$ ($EI_{\text{CCW}} = (1.67 \pm 0.39) \times 10^{-25}\text{ N}\cdot\text{m}^2$) | **Directly measured** *in vivo* in 15% Ficoll 400 | Zhang et al. (2023) |
| Active CW bending stiffness $\kappa_{h,\text{CW}} = EI_{\text{CW}}/L_h$ | $6818.2 \pm 1363.6\text{ pN}\cdot\text{nm/rad}$ ($EI_{\text{CW}} = (3.75 \pm 0.75) \times 10^{-25}\text{ N}\cdot\text{m}^2$) | **Directly measured** *in vivo* in 15% Ficoll 400 ($EI_{\text{CW}}/EI_{\text{CCW}} = 2.2455\times$) | Zhang et al. (2023) |
| Dynamic CCW bending stiffness $\kappa_{h,\text{CCW}}(\tau)$ | $\sim 909\text{–}1818 \to 18{,}181.8\text{–}54{,}545\text{ pN}\cdot\text{nm/rad}$ ($EI \sim 0.5\times 10^{-25} \to 1\text{–}3\times 10^{-24}\text{ N}\cdot\text{m}^2$) | **Directly measured** *in vivo* during CCW rotation ($10\text{–}20\times$ dynamic bending stiffening in CCW while preserving CCW plateau) | Nord et al. (2022) |
| Active CW torsional stiffness $k_{\phi,\text{CW}}$ ($\kappa_{\text{sp,CW}}$) | **Unmeasured** (scaled estimate $898.2\text{ pN}\cdot\text{nm/rad} = 400.0 \times 2.2455$) | **Not directly measured**; $898.2\text{ pN}\cdot\text{nm/rad}$ is a **bending-ratio-scaled estimate only** and must be swept across a broad range | Inferred from Block (1989) $\times$ Zhang (2023) ratio |
| Twist/bend ratio $\lambda = EI/GJ$ | $0.0512$ (set to $\lambda = 0.05$ in `arXiv:2109.01813`) | **Computational only** (normal-mode QEDM); contradicts experimental $EI_{\text{CCW}}/GJ = 3036.4/400.0 = 7.59$ by **$148\times$** | Flynn & Ma (2004) |

#### 1.2 Exact $SO(3)$ Conservation Identities and Scoped Fixed-Curve Bounds (Theorems 1A–1C)
Consider a motor shaft along $\hat{n} = \hat{e}_z$ turning at $\omega_r(t)$ and supplying axial torque $\tau_m(t)$ to the proximal end of an inextensible Kirchhoff rod clamped distally at $\mathbf{r}_1$ with tangent $\hat{k}$ ($\hat{k}\cdot\hat{n} = \cos\psi$) to a rigid load $\mathcal{B}$ in Newtonian fluid ($\eta = 10^{-9}\text{ pN}\cdot\text{s/nm}^2$, $\text{Re} = 0$). In any statistically stationary or periodic state with bounded elastic energy and cumulative twist: (i) $\omega_r = \omega_{\text{rev}} + \omega_{\text{sp}}$, $\vec{\omega}_{\mathcal{B}} = \omega_{\text{rev}}\hat{n} + \omega_{\text{sp}}\hat{k}$; (ii) $\langle\tau_m\rangle = \langle\tau_{\text{drag},n}^{\mathcal{B}}\rangle + \langle\tau_{\text{drag},n}^{\text{hook}}\rangle$, where at $285\text{ Hz}$ the hook's own fluid drag is only **$0.1238\text{ pN}\cdot\text{nm}$** ($0.0083\%$, spinning) and **$0.7321\text{ pN}\cdot\text{nm}$** ($0.0488\%$ of $1500\text{ pN}\cdot\text{nm}$, revolution); and (iii) subtracting $P_{\text{out}}^{\mathcal{B}} = \omega_{\text{rev}}\tau_{\text{drag},n}^{\mathcal{B}} + \omega_{\text{sp}}\tau_{\text{drag},k}^{\mathcal{B}}$ from $P_{\text{in}} = \tau_m\omega_r$ yields the exact dissipation identity
$$\omega_{\text{sp}}\left(\tau_m - \tau_{\text{drag},k}^{\mathcal{B}}\right) + \omega_{\text{rev}}\,\tau_{\text{drag},n}^{\text{hook}} = P_{\text{hook,int}} + P_{\text{hook,fluid}} \ge 0, \tag{1}$$
which reduces to $\omega_{\text{sp}}(\tau_m - \tau_{\text{drag},k}^{\mathcal{B}}) = P_{\text{hook,int}} \ge 0$ when the $\le 0.0488\%$ hook fluid drag is neglected (and vanishes identically at $\omega_{\text{sp}} = 0$ since $P_{\text{hook,fluid}} = \omega_{\text{rev}}\tau_{\text{drag},n}^{\text{hook}}$ in locked revolution).

The following three bounds exclude passive-hook mechanisms that treat the motor's intrinsic torque–speed law as **memoryless or independent of hook stiffness**:
- **Theorem 1A (Memoryless linear-motor power bound):** For a memoryless linear motor $\tau_m(t) = \tau_0(1 - \omega_r(t)/\omega_0)$, concavity of $P_m(\omega_r)$ and Jensen's inequality cap steady-state fluid dissipation at $\langle P_{\text{fluid}}^{\mathcal{B}}\rangle \le \frac{1}{4}\tau_0\omega_0 \equiv P_{\max}^{\text{lin}}$ for arbitrary nonlinear buckling or periodic wobbling. At Yuan et al. (2010)'s CCW knee ($u_K = 2/3$, $\tau_K/\tau_0 = 0.90$), $P_{\text{CCW}}(u_K) = 0.6000\,\tau_0\omega_0 = \mathbf{2.400}\,P_{\max}^{\text{lin}}$ ($2.267\text{–}2.453\,P_{\max}^{\text{lin}}$ for $\tau_K/\tau_0 \in [0.85, 0.92]$).
- **Theorem 1B (Fixed-curve Cardan speed-halving and full-filament control):** For a purely elastic hook ($P_{\text{hook,int}} = 0$, neglecting $\le 0.0488\%$ hook fluid drag) and projected load resistance matrix $\overline{R} = \begin{pmatrix} R_{nn} & R_{nk} \\ R_{nk} & R_{kk} \end{pmatrix}$ ($R_{kk} = \xi_0 + \xi_t d^2$, $R_{nn} = \xi_0 + \xi_t[\ell^2\sin^2\psi + d^2(1 - \frac{1}{2}\sin^2\psi)]$, $R_{nk} = R_{kk}\cos\psi$), Eq. (1) permits only: (i) *locked revolution* ($\omega_{\text{sp}} = 0$, $\omega_{\text{rev}} = \omega_r$), where fixed geometry preserves concavity under Ficoll sweeps and Yuan et al. (2010) Fig. 2A bounds bead orbit drag to $R_{nn,\text{CW}}/R_{nn,\text{CCW}} \le 1.10$ ($r_{\text{CW}}/r_{\text{CCW}} = 1.14 \pm 0.13$ on $0.356\,\mu\text{m}$ beads, opposite in sign to CW straightening); or (ii) *Cardan rolling* ($\omega_{\text{sp}} > 0$), minimizing Stokes dissipation with
  $$\frac{\omega_{\text{rev}}}{\omega_r} = \frac{R_{kk} - R_{nk}}{R_{nn} + R_{kk} - 2R_{nk}} \le \frac{1}{2} \qquad (R_{nn} \ge R_{kk} > R_{nk}). \tag{2}$$
  For $0.356\,\mu\text{m}$ beads ($a = 178\text{ nm}$), $\omega_{\text{rev}}/\omega_r = 0.0826\text{–}0.2765$ across $d \in [0, 178]\text{ nm}$, $\ell \in [200, 500]\text{ nm}$, $\psi \in [45^\circ, 90^\circ]$, capping bead revolution at $23.5\text{–}78.8\text{ Hz}$ (strictly $\le 142.5\text{ Hz}$ vs. $f_{0,\text{CW}} = 265\text{ Hz}$). For a $5\,\mu\text{m}$ helical filament ($R_{\text{hel}} = 200\text{ nm}$, pitch $2.3\,\mu\text{m}$, $r_f = 10\text{ nm}$), resistive-force theory gives $R_{nn}/R_{kk} = 14.9\text{–}104.7$ ($\psi = 15^\circ\text{–}45^\circ$) and $\omega_{\text{rev}}/\omega_r = 0.00244\text{–}0.00281$ (pure spinning in *both* directions), matching Yuan et al. (2010) Fig. 2A's fixed-alignment fluorescent filaments.
- **Theorem 1C (Monotone internal hook dissipation bound):** Matching the equal-$f_0$ knee deficit $\Delta\tau(2/3) = 0.5667$ via passive internal hook friction $\tau_{\text{loss}}(u) \ge 0$ forces $u_{0,\text{visc}} \le \mathbf{0.761}$ ($216.8\text{ Hz}$) and strictly $u_{0,\text{mono}} \le \mathbf{0.790}$ ($225.2\text{ Hz}$) for *any* nondecreasing $\tau_{\text{loss}}(u)$ ($0.787\text{–}0.794$ for $\tau_K \in [0.87, 0.92]$), contradicting $r_0 = 0.9298$ (which requires friction to drop by $3.26\times$ above $f_K$). From Zhang et al. (2023), stored bending energy $U_{\text{bend}} = M_b^2/(2\kappa_h)$ at $M_b = 1000\text{ pN}\cdot\text{nm}$ is $2.25\times$ smaller in CW ($73.3\text{ pN}\cdot\text{nm} = 4.89\%$ vs. $164.7\text{ pN}\cdot\text{nm}$ in CCW; $\pm 1\sigma$: $91.7 < 133.5\text{ pN}\cdot\text{nm}$).

**Explicit scope boundary:** Theorems 1A–1C do **not** rule out state-dependent elastic timescale-separation hook switching (Xing et al., 2006; Das & Ge, 2021; Das et al., 2026), which we test directly in Section 2 using the published two-channel equations.

---

### 2. Direct Quantitative Test of the Published Das & Ge Two-Channel Hook-Switch Model

#### 2.1 Published Two-Channel Equations (`arXiv:2109.01813` Eqs. 1–8) and Exact Analytical Solution
Because the full text of Das, Xing, Sharma, & Ge (2026, *Biophys. J.* 125:5243–5253) is embargoed until 2027-09-15 (we have its published abstract via Europe PMC `EXT_ID:41721507`), our direct test implements the **exact published two-channel equations** of its full precursor Das & Ge (2021, `arXiv:2109.01813`, Eqs. 1–8, with separate revolution and spinning channels, drags, and stiffnesses):
$$\zeta_M \dot{\theta}_M = \tau_{SR} - (\kappa_h\sin\psi)(\theta_M - \theta_{\text{rev}}) - (\kappa_{\text{sp}}\cos\psi)(\theta_M - \theta_{\text{sp}}) + \sqrt{2 k_B T \zeta_M}\,\xi_M, \tag{3a}$$
$$\zeta_{\text{rev}}^B \dot{\theta}_{\text{rev}} = (\kappa_h\sin\psi)(\theta_M - \theta_{\text{rev}}) + \sqrt{2 k_B T \zeta_{\text{rev}}^B}\,\xi_{\text{rev}}, \tag{3b}$$
$$\zeta_{\text{sp}}^B \dot{\theta}_{\text{sp}} = \kappa_{\text{sp}}(\theta_M - \theta_{\text{sp}}) + \sqrt{2 k_B T \zeta_{\text{sp}}^B}\,\xi_{\text{sp}}, \tag{3c}$$
with $\kappa_{\text{sp}} = \kappa_h/\lambda$ ($\lambda = 0.05$, Flynn & Ma, 2004), Hill-type bending angle $\psi(\kappa_h) = \psi_{\max}/[1 + (\kappa_h/\kappa_h^{(sc)})^\gamma]$ ($\kappa_h^{(sc)} = 960\text{ pN}\cdot\text{nm/rad}$, Riley et al., 2018), and steady-state torque $\tau_M = (\zeta_M + \zeta_B)\langle\omega_M\rangle$, $\zeta_B = \zeta_{\text{rev}}^B + \zeta_{\text{sp}}^B\cos\psi$. We note three structural features of Eqs. (3a)–(3c): (i) because both $(\theta_M - \theta_{\text{rev}})$ and $(\theta_M - \theta_{\text{sp}})$ are bounded springs, steady state enforces $\langle\omega_{\text{rev}}\rangle = \langle\omega_{\text{sp}}\rangle = \langle\omega_M\rangle$ rather than exact 3D $SO(3)$ $\omega_M = \omega_{\text{rev}} + \omega_{\text{sp}}$; (ii) multiplying Eq. (3c) by $\cos\psi$ yields $w_2\dot{\theta}_{\text{sp}} = K_2(\theta_M - \theta_{\text{sp}}) + \sqrt{2(k_B T\cos\psi)w_2}\,\xi_{\text{sp}}$, so literal Eqs. (3a)–(3c) are non-reciprocal at $\psi > 0$ with effective spinning bath temperature $T_{\text{eff,sp}} = T\cos\psi$ ($K_1\langle x_1^2\rangle/k_B T = 0.599$, $K_2\langle x_2^2\rangle/k_B T = 0.563$, $D_Q/(2k_B T/\zeta_{\text{tot}}) = 0.925$ at $\psi = 85^\circ$ when $\tau_{SR} = 0$, whereas restoring reciprocal noise $\sqrt{2k_B T w_2}\,\xi_{\text{sp}}$ gives exact $1.000000$ equipartition and changes $y(190\text{ Hz})$ by $< 0.003$, $< 0.5\,\text{SE}$, verified in `verify.py` Section 2B); and (iii) `arXiv:2109.01813` cites a Supplementary Information table for $k_{\pm 1}^0, \zeta_M, \psi_{\max}, \gamma$ that is not bundled in the arXiv source, so we couple Eqs. (3a)–(3c) to a calibrated two-phase timescale-separation motor reproducing Yuan et al.'s CCW curve at $f_0 = 285\text{ Hz}$, bracket the Hill exponent across $\gamma \in [1.83, 3.34]$ ($\psi_{\max} = 90^\circ$, spanning CW $0.7^\circ$ and CCW $85^\circ$), and validate directly against `arXiv:2109.01813` Figs. 1 and 3.

Multiplying Eq. (3a) by $1$, Eq. (3b) by $1$, and Eq. (3c) by $\cos\psi$ and summing cancels all elastic terms identically, yielding the **exact weighted center-of-drag conservation law**:
$$\zeta_M\dot{\theta}_M + w_1\dot{\theta}_{\text{rev}} + w_2\dot{\theta}_{\text{sp}} = \tau_{SR} + \text{noise}_Q, \qquad w_1 \equiv \zeta_{\text{rev}}^B, \quad w_2 \equiv \zeta_{\text{sp}}^B\cos\psi, \quad \zeta_B = w_1 + w_2.$$
For a two-phase motor (power stroke $\tau_0$ over $\Delta\theta = 2\pi/N_{\text{step}}$ + rotor-holding waiting well of mean duration $t_w = 1/k_w$), let $x_1 = \theta_M - \theta_{\text{rev}}$, $x_2 = \theta_M - \theta_{\text{sp}}$, $K_1 = \kappa_h\sin\psi$, $K_2 = \kappa_{\text{sp}}\cos\psi$, and channel drag fractions $w_{\text{rev}} = w_1/\zeta_B$, $w_{\text{sp}} = w_2/\zeta_B$ ($w_{\text{rev}} + w_{\text{sp}} = 1$). Integrating center-of-drag momentum over one cycle yields the **exact closed-form two-channel torque–speed identity**:
$$\frac{\tau_B}{\tau_0} = \frac{1 - \omega/\omega_0}{1 - \left(w_{\text{rev}}\frac{\Delta x_1}{\Delta\theta} + w_{\text{sp}}\frac{\Delta x_2}{\Delta\theta}\right)}, \qquad \frac{1}{\kappa_{\text{eff}}^{\text{2ch}}} \equiv \frac{w_{\text{rev}}^2}{\kappa_h\sin\psi} + \frac{w_{\text{sp}}^2}{\kappa_{\text{sp}}\cos\psi}, \qquad \Lambda_{\text{eff}}^{\text{2ch}} \equiv \frac{\kappa_{\text{eff}}^{\text{2ch}}\,\Delta\theta}{\tau_0}. \tag{4}$$
In the waiting phase, $x_1$ and $x_2$ relax independently at rates $K_1/w_1 = (\kappa_h\sin\psi)/\zeta_{\text{rev}}^B$ and $K_2/w_2 = \kappa_{\text{sp}}/\zeta_{\text{sp}}^B$; in the power stroke, $x = (x_1, x_2)^T$ obeys a symmetric-positive-definite-similar $2\times 2$ linear ODE whose exact periodic closure reduces Eq. (4) to a single scalar root for $t_m$. Eq. (4) generalizes the single-spring parameter $\Lambda = \kappa\Delta\theta/\tau_0$ directly to the full two-channel system: the linear-response compliance $\bar{x}_{\text{cod}}/\tau_B = 1/\kappa_{\text{eff}}^{\text{2ch}}$ bounds per-step weighted relaxation by $\Delta x_{\text{weighted}}/\Delta\theta \le \min(1, w_{\text{rev}}^2\tau_0/(K_1\Delta\theta)) + \dots \implies w_{\text{rev}}\Delta x_1 + w_{\text{sp}}\Delta x_2 \le w_{\text{rev}}\min(\Delta\theta, \tau_0 w_{\text{rev}}/K_1) + w_{\text{sp}}\min(\Delta\theta, \tau_0 w_{\text{sp}}/K_2) \le \tau_0/\kappa_{\text{eff}}^{\text{2ch}}$. Maintaining a CCW plateau therefore requires $\Lambda_{\text{eff,CCW}}^{\text{2ch}} \lesssim 0.25\text{–}0.40$ without severe channel mismatch, while linearizing CW requires $\Lambda_{\text{eff,CW}}^{\text{2ch}} \gtrsim 5\text{–}20$; moreover, when a minor channel is ultra-soft (e.g. Nord 2022 CCW, $w_{\text{sp}} = 0.085$, $K_2 = 34.9$), its per-step buffer saturates at $w_{\text{sp}}\Delta\theta$, leaving the stiff major channel ($K_1 = 18{,}113$, $\Lambda_1 = 3.19$) to collapse the plateau to $0.4968$ even at moderate $\Lambda_{\text{eff}}^{\text{2ch}} = 0.636$.

#### 2.2 Quantitative Evaluation of the Two-Channel Model (Exact Deterministic & 3-Coordinate Brownian Langevin)
In `verify.py` (Sections 2A–2C), we evaluate Eq. (4) deterministically across 21 physical scenarios and integrate Das & Ge's literal 3-coordinate Brownian Langevin SDEs (Eqs. 3a–3c, $k_B T = 4.11\text{ pN}\cdot\text{nm}$, $M = 48$ trajectories/load) across 10 headline scenarios using an unconditionally stable batched Gaussian transition kernel (decaying matrix exponentials $\exp(-A_2\,dt)$ plus the exact $2\times 2$ continuous Lyapunov covariance $A_2 P + P A_2^T = D_{xx}$, avoiding high-stiffness overflow for arbitrary $\kappa_{\text{sp}}$; paired-$t$ half-window stationarity, $dt/2$ timestep convergence, FDT/reciprocity cross-check, and exact first-order delta-method standard errors verified across all runs, with channel splits interpolated directly at $f = 190\text{ Hz}$ so $\text{rev} + \text{sp} = y(190\text{ Hz})$):

| Two-channel scenario (`arXiv:2109.01813` Eqs. 1–8) | $\kappa_h$ / $\kappa_{\text{sp}}$ ($\text{pN}\cdot\text{nm/rad}$) | $\psi$ ($^\circ$) / $w_{\text{rev}}$ | $\kappa_{\text{eff}}^{\text{2ch}}$ ($\Lambda_{\text{eff}}$) | Det. $y(190\text{ Hz})$ | Brownian $y(190\text{ Hz})$ | $190\text{ Hz}$ channel split (rev / sp) |
|---|---:|---:|---:|---:|---:|---:|
| **DG21 published CCW** (validation) | $411$ / $8220$ | $85^\circ$ / $0.915$ | $486.6$ ($0.078$) | **$0.8966$** | **$0.869 \pm 0.008$** | $0.794$ / $0.074$ ($91.5\%$ rev) |
| **DG21 published CW** (validation) | $13{,}604$ / $272{,}082$ | $0.7^\circ$ / $0.030$ | $112{,}695$ ($18.16$) | **$0.3460$** | **$0.347 \pm 0.010$** | $0.010$ / $0.336$ ($97.1\%$ sp) |
| **Zhang CCW bend + Block low-twist tors** | $3036.4$ / $400.0$ | $85^\circ$ / $0.915$ | $2066.0$ ($0.333$) | $0.8438$ | $0.767 \pm 0.010$ | $0.695$ / $0.065$ |
| **Zhang CW bend + Block tors (unchanged)** | $6818.2$ / $400.0$ | $0.7^\circ$ / $0.030$ | $423.1$ ($0.068$) | **$0.9103$** | **$0.881 \pm 0.008$** | $0.027$ / $0.859$ (**sign reversal**) |
| **Zhang CW bend + scaled tors est.** (not meas.) | $6818.2$ / $898.2$ | $0.7^\circ$ / $0.030$ | $944.8$ ($0.152$) | **$0.9028$** | **$0.859 \pm 0.007$** | $0.026$ / $0.837$ (**sign reversal**) |
| **Zhang CW bend + unmeas. $\kappa_{\text{sp}} = 20\text{k}$** | $6818.2$ / $20{,}000$ | $0.7^\circ$ / $0.030$ | $17{,}285$ ($2.785$) | $0.4704$ | — | — |
| **Zhang CW bend + unmeas. $\kappa_{\text{sp}} = 50\text{k}$** | $6818.2$ / $50{,}000$ | $0.7^\circ$ / $0.030$ | $33{,}756$ ($5.438$) | $0.3820$ | $0.390 \pm 0.009$ | $0.012$ / $0.377$ ($125\times$ Block) |
| **Zhang CW bend + FM $20\times$ ($\kappa_{\text{sp}} = 136\text{k}$)** | $6818.2$ / $136{,}364$ | $0.7^\circ$ / $0.030$ | $56{,}481$ ($9.100$) | $0.3539$ | — | — |
| **Zhang CCW bend + FM $20\times$ (forced $85^\circ$)** | $3036.4$ / $60{,}727$ | $85^\circ$ / $0.915$ | $3595.2$ ($0.579$) | $0.7699$ | $0.696 \pm 0.010$ | $0.640$ / $0.059$ (CCW degraded) |
| **Zhang CCW + FM $20\times$ + Hill $\psi(\kappa_h)$** | $3036.4$ / $60{,}727$ | $8.2^\circ$ ($1.9\text{–}9.8^\circ$) / $0.050$ | $48{,}073$ ($7.745$) | **$0.3749$** | — | CCW collapses (since $3036 > 960$) |
| **Bead orbit kept CCW** (Yuan Fig. 2A) | $3036.4$ / $400.0$ | $60^\circ$ / $0.700$ | $1571.5$ ($0.253$) | $0.8506$ | $0.785 \pm 0.009$ | $0.546$ / $0.235$ |
| **Bead orbit kept CW** (scaled tors est.) | $6818.2$ / $898.2$ | $60^\circ$ / $0.700$ | $3528.8$ ($0.569$) | $0.7390$ | $0.692 \pm 0.011$ | $0.483$ / $0.208$ ($1.134\times$) |
| **Bead orbit kept CW** (even $\kappa_{\text{sp}} = 136\text{k}$) | $6818.2$ / $136{,}364$ | $60^\circ$ / $0.700$ | $11{,}862$ ($1.911$) | $0.5343$ | — | Still strongly concave |
| **Nord 2022 CCW dynamic stiff** ($EI = 10^{-24}$) | $18{,}182$ / $400.0$ | $85^\circ$ / $0.915$ | $3945.3$ ($0.636$) | **$0.4968$** | **$0.486 \pm 0.016$** | $0.445$ / $0.041$ (CCW collapses) |
| **Full filament CCW $\to$ CW** (pure spinning) | $3036/400 \to 6818/898$ est. | $30^\circ$ / $0.003$ | $348.5 \to 782.6$ | $0.9072 \to 0.9022$ | — | $-0.55\%$ shift |
| **Single stator ($N_s = 1$) Zhang CCW** | $3036.4$ / $400.0$ | $85^\circ$ / $0.915$ | $2066.0$ ($3.328$) | **$0.4240$** | — | Contradicts Lo et al. (2013) |

Four sharp, narrowed conclusions follow directly from this two-channel test:
1. **Validation of Das & Ge (2021) at their published parameters:** Our two-channel solver quantitatively reproduces both their CCW plateau ($0.8966$ det / $0.869 \pm 0.008$ Brownian; $91.5\%$ revolution) and their linear CW curve ($0.3460$ det / $0.347 \pm 0.010$ Brownian; $97.1\%$ spinning; ratio $2.591\times$ det / $2.500\times$ Brownian), confirming that the two-channel switch operates through a $232\text{–}559\times$ jump in $\kappa_{\text{eff}}^{\text{2ch}}$ ($486.6 \to 112{,}695\text{–}272{,}062\text{ pN}\cdot\text{nm/rad}$) built from a $33.1\times$ assumed jump in $\kappa_h$ ($411 \to 13{,}604$) multiplied by Flynn & Ma's $20\times$ computational factor $\kappa_{\text{sp}} = \kappa_h/0.05$.
2. **Sign reversal under directly measured bending + low-twist torsional stiffness:** In the two-channel model, switching $\psi: 85^\circ \to 0.7^\circ$ transfers load from the **bending** channel ($\kappa_h$) to the **torsional** channel ($\kappa_{\text{sp}}$). Because Block et al. (1989)'s directly measured low-twist torsional stiffness ($400\text{ pN}\cdot\text{nm/rad}$) is $7.59\times$ *softer* than Zhang et al. (2023)'s directly measured CCW bending stiffness ($3036.4\text{ pN}\cdot\text{nm/rad}$), transferring load into the spinning channel makes CW *softer*, not stiffer, **reversing the sign** of the asymmetry ($y_{\text{CCW}} = 0.767 \pm 0.010 < y_{\text{CW}} = 0.881 \pm 0.008$ at $400$ and $0.859 \pm 0.007$ at the scaled estimate $898.2$ in Brownian Langevin).
3. **What remains open because active CW torsional stiffness is unmeasured:** Sweeping $\kappa_{\text{sp,CW}}$ shows that linearizing CW ($y(190\text{ Hz}) \le 0.38\text{–}0.39$) in Das & Ge's two-channel model requires an unmeasured $\gtrsim 125\times$ active CW torsional stiffening above Block et al.'s $400\text{ pN}\cdot\text{nm/rad}$ ($\kappa_{\text{sp,CW}} \gtrsim 5 \times 10^4\text{ pN}\cdot\text{nm/rad}$) *together with* the $\psi: 85^\circ \to 0.7^\circ$ straightening switch. We therefore narrow our claim honestly: active CW torsional stiffness has not yet been directly measured and remains an open experimental target.
4. **Four direct experimental obstructions independent of $\kappa_{\text{sp,CW}}$:** Even if active CW torsional stiffness were large, the two-channel timescale-separation switch conflicts with four direct observations: (i) Zhang et al. (2023)'s directly measured $\kappa_{h,\text{CCW}} = 3036.4$ exceeds $\kappa_h^{(sc)} = 960$ by $3.16\times$ (degrading CCW to $0.767 \pm 0.010$ Brownian, $0.696 \pm 0.010$ with FM $20\times$, or $0.3749$ det under Das & Ge's Hill equation $\psi(\kappa_h) \in [1.9^\circ, 9.8^\circ]$ across $\gamma \in [1.83, 3.34]$); (ii) Nord et al. (2022)'s measured CCW dynamic bending stiffening up to $\kappa_h = 18{,}182$ collapses CCW to $0.486 \pm 0.016$ Brownian ($0.4968$ det); (iii) Yuan et al. (2010) Fig. 2A's bead orbits ($r_{\text{CW}}/r_{\text{CCW}} = 1.14 \pm 0.13$, keeping $\psi \approx 60^\circ, w_{\text{rev}} \approx 0.70$, where CW stays concave at $0.692 \pm 0.011$ Brownian for $898.2$ est. and $0.5343$ det even at $\kappa_{\text{sp,CW}} = 136{,}364$) and fixed-alignment full-length filaments (pure spinning in both directions, $w_{\text{rev}} = 0.003$); and (iv) single-stator scaling $\Lambda_{\text{eff}}^{\text{2ch}} \propto 1/N_s$, which collapses $N_s = 1$ CCW to $0.4240$ det ($0.3875$ 1-ch stochastic wait at $3036.4$, `verify.py` Section 2C), contradicting Lo et al. (2013)'s single-stator CCW plateaus.

---

### 3. Dual Quantitative Attribution: Conditional Remainder Bounds and Independent-Switching Unified Model

#### 3.1 Empirical Multiplicative Factorization — Explicitly Conditional Remainder Accounting
Under Wadhwa, Tu, & Berg (2021)'s direction-independent catch-bond recruitment law $N_{\text{ss}}(y_1) = N_{\max}/[1 + K_0 e^{-a_{\text{cb}} y_1}]$ ($N_{\max} = 11$, empirical *E. coli* bracket $N_{\text{ss}}(0) \in [1.0, 2.0]$, $N_{\text{ss}}(1) \in [9.5, 10.5]$; Nord et al., 2017; Wadhwa et al., 2019, 2021), we factorize the observed apparent knee torque ratio as
$$R_{\text{obs}} \equiv \frac{\tau_{\text{app,CCW}}(f_K)}{\tau_{\text{app,CW}}(f_K)} = R_{\text{rem}} \cdot R_{\text{cb}} \cdot R_{\text{geom}} = 3.1800, \qquad R_{\text{rem}} \equiv \frac{y_{1,\text{CCW}}}{y_{1,\text{CW}}}, \quad R_{\text{cb}} \equiv \frac{N_{\text{ss}}(y_{1,\text{CCW}})}{N_{\text{ss}}(y_{1,\text{CW}})}. \tag{5}$$
We define the **exact additive log-ratio share** $w_i^{(\ln)} \equiv \ln R_i / \ln R_{\text{obs}}$ ($\sum_i w_i^{(\ln)} = 1$, $\ln R_{\text{obs}} = 1.1569$) as our primary measure and the **linear excess-over-1 partition** $(R_{\text{obs}} - 1) = (R_{\text{rem}} - 1) + (R_{\text{cb}} - 1) + (R_{\text{rem}} - 1)(R_{\text{cb}} - 1)$ (at $R_{\text{geom}} = 1$) as a secondary measure.

**Critical remainder caveat (explicitly stated wherever Eq. 5 is used):** In Eq. (5), dynamic hook compliance ($R_{\text{comp}}$) is **not** a separate factor. Consequently, the inverted single-stator ratio $R_{\text{rem}}$ and its log-ratio share $w_{\text{rem}}^{(\ln)}$ ($52.6\text{–}64.2\%$ at $R_{\text{geom}} = 1.00$, $48.7\text{–}59.5\%$ at $R_{\text{geom}} = 1.10$, and $80.2\text{–}100\%$ of $\ln S_{\text{obs}}$ in frozen-$N$ switching) are **conditional remainders** under the assumed multiplicative factorization and catch-bond recruitment law: any dynamic hook-compliance contribution stays inside $w_{\text{rem}}^{(\ln)} = w_{\text{cycle}}^{(\ln)} + w_{\text{comp}}^{(\ln)}$. For transparent reference against $\ln R_{\text{obs}} = 1.1569$, standalone hook-compliance log-ratios in Section 2 are $+3.1\%$ (1-ch Motor A scaled torsion $400 \to 898.2$ est.), $+16.6\%$ (1-ch direct bending $3036 \to 6818$, degrading CCW), $+10.9\%$ (2-ch Das & Ge orbit-kept Brownian $\psi = 60^\circ$, degrading CCW to $0.785$), and $-9.8\%$ (2-ch Das & Ge bent-to-straight $85^\circ \to 0.7^\circ$, wrong sign).

| Empirical inversion regime (Eq. 5) | $R_{\text{rem}}$ | $R_{\text{cb}}$ | $R_{\text{geom}}$ | Log-ratio shares $w_{\text{rem}}^{(\ln)}$ (remainder!) / $w_{\text{cb}}^{(\ln)}$ / $w_{\text{geom}}^{(\ln)}$ | Excess $(R-1)$: rem solo / cb marg (solo + cross) |
|---|---:|---:|---:|---|---|
| **Frozen-$N$ Fig. 2A** (gold beads & fixed filaments) | — | $1.000$ | $1.00$ | $w_{\text{rem}}^{(\ln)} = \mathbf{100.0\%}$ of $\ln S_{\text{obs}}$, $w_{\text{cb}} = 0\%$, $w_{\text{geom}} = 0\%$ | $0\%$ remodeling, $0\%$ orbit drag |
| **Frozen-$N$ Fig. 2A** ($0.356\,\mu\text{m}$ bead max bound) | — | $1.000$ | $\le 1.10$ | $w_{\text{rem}}^{(\ln)} \ge \mathbf{80.2\%}$ ($88.7\%$ lin.-CW) of $\ln S_{\text{obs}}$, $w_{\text{cb}} = 0\%$, $w_{\text{geom}} \le \mathbf{19.8\%}$ ($11.3\%$ lin.-CW) | — |
| **Steady-state Fig. 1** ($R_{\text{geom}} = 1.00$, $N_0 = 1.0, N_{\text{st}} = 10.0$) | $1.837$ | $1.731$ | $1.00$ | **$52.6\%$ (rem) / $47.4\%$ / $0\%$** | $38.4\%$ / $61.6\%$ ($33.5\% + 28.1\%$) |
| **Steady-state Fig. 1** ($R_{\text{geom}} = 1.00$, $N_0 = 1.5, N_{\text{st}} = 10.0$) | $1.935$ | $1.644$ | $1.00$ | **$57.0\%$ (rem) / $43.0\%$ / $0\%$** | $42.9\%$ / $57.1\%$ ($29.5\% + 27.6\%$) |
| **Steady-state Fig. 1** ($R_{\text{geom}} = 1.00$, $N_0 = 2.0, N_{\text{st}} = 9.5$) | $1.977$ | $1.609$ | $1.00$ | **$58.9\%$ (rem) / $41.1\%$ / $0\%$** | $44.8\%$ / $55.2\%$ ($27.9\% + 27.3\%$) |
| **Steady-state Fig. 1** ($R_{\text{geom}} = 1.00$, $N_0 = 2.0, N_{\text{st}} = 10.5$) | $2.102$ | $1.513$ | $1.00$ | **$64.2\%$ (rem) / $35.8\%$ / $0\%$** | $50.6\%$ / $49.4\%$ ($23.5\% + 25.9\%$) |
| **Steady-state Fig. 1** ($R_{\text{geom}} = 1.10$, full bracket) | $1.757\text{–}1.991$ | $1.452\text{–}1.645$ | $1.10$ | **$48.7\text{–}59.5\%$ (rem) / $32.2\text{–}43.1\%$ / $8.2\%$** | — |

In frozen-$N$ Fig. 2A switching, $19.8\% = \ln(1.10)/\ln(1.617)$ is the conservative constant-torque upper bound on bead-orbit drag; accounting for CW torque recovery along the linear CW line yields $S_{1.10}/S_1 = (1.10\,c_K + 1/r_0)/(c_K + 1/r_0) = 1.0557\times$, tightening max orbit-drag bias to $11.3\%$ (post-orbit-drag remainder $88.7\text{–}100\%$). Because full steady-state inversion lowers the predicted frozen-$N$ knee speed ratio from $1.617$ to $1.410\text{–}1.477$ ($-8.7\%$ to $-12.8\%$), whereas Yuan et al. (2010)'s $30\text{ s}$ Fig. 1 curve agrees directly with Fig. 2A switching, $w_{\text{cb}}^{(\ln)} = 35.8\text{–}47.4\%$ is an upper bracket on remodeling in Fig. 1.

#### 3.2 Independent-Switching Attribution in ONE Unified Model Reproducing Both Curves (Zero Remainder)
To separate dynamic hook compliance cleanly from the intrinsic rotor–stator cycle with **zero unattributed remainder**, we construct a single thermodynamically reciprocal (exact FDT equipartition $K_1\langle x_1^2\rangle = K_2\langle x_2^2\rangle = k_B T$, $\langle x_1 x_2\rangle = 0$, $D_Q = 2k_B T/\zeta_{\text{tot}}$ verified to $10^{-12}$) and power-conserving ($\max F_r \le \tau_0$, $P_{\text{out}} \le \tau_0\omega$, $P_{\text{out}} \le P_{\text{proton}}$ asserted on every run) multi-stator Brownian Langevin model (`verify.py` Section 3B) coupling $N_s$ asynchronous stators ($\tau_1 = 150\text{ pN}\cdot\text{nm}$, $\Delta\theta = 2\pi/34$, internal drag $\xi_r = N_s\xi_{r,1}$ with $\xi_{r,1} = 0.0070\text{ pN}\cdot\text{nm}\cdot\text{s/rad}$) directly to the reciprocal two-channel flexible hook (integrated via the unconditionally stable Lyapunov kernel) and Wadhwa et al.'s catch-bond recruitment law. Each stator $j = 1,\dots,N_s$ exerts $+\tau_1$ during its power stroke; if contact-gated during the stroke (rate $k_{2,C}\exp(c\,y_{\text{filt}})$ with conformational filter $\tau_{\text{conf}} = 25\,\mu\text{s}$), it enters the next step immediately, whereas ungated stators dwell in a symmetric tug-of-war waiting well $F_{\text{wait},j} = \text{clip}(-k_s(\theta_r - \theta_{\text{well},j}), -\tau_1, +\tau_1)$ ($k_s = 4500\text{ pN}\cdot\text{nm/rad}$, reflecting Zhu et al. 2026 Fig. 5B's MotB$_1$/MotB$_2$ well and Bai et al. 2009 / Meacci et al. 2011 stator compliance) until proton release at rate $k_1$. Because asynchronous waiting stators naturally produce a linear CW curve even at soft hook stiffness ($400\text{ pN}\cdot\text{nm/rad}$), this single model simultaneously reproduces **both** Yuan et al. (2010) Fig. 1 curves with strict monotonicity (`mon=True` at every factorial corner) and verified $dt/2$ timestep convergence.

For any $d$ binary switches $S \subseteq \{1,\dots,d\}$ transitioning from full CW ($\emptyset$) to full CCW ($\{1,\dots,d\}$) on $L(S) = \ln y_{\text{obs}}(190\text{ Hz}; S)$, the **exact Shapley attribution**
$$\phi_i = \sum_{S \subseteq \{1,\dots,d\}\setminus\{i\}} \frac{|S|!\,(d - |S| - 1)!}{d!}\,\big[L(S \cup \{i\}) - L(S)\big], \qquad \sum_{i=1}^d \frac{\phi_i}{\ln R_{\text{tot}}} = 100\%, \tag{6}$$
is strictly additive, order-independent, and leaves zero remainder. In Regime U2, we simulate $N_s \in \{5, 6, 10\}$ so the self-consistent catch-bond occupancies ($N_{\text{ss}} = 5.77$ in CW, $9.56$ in CCW) are strictly bracketed with zero extrapolation, and evaluate both the 3-factor cube and the causal 2-factor square at the exact same self-consistent endpoints (`R_tot = 3.189` vs. Yuan et al. 2010's `3.180`):

| Unified Model Regime & Hook Pair (all corners strictly monotonic) | Endpoints $(y_{\text{CW}}, y_{\text{CCW}})$ at $190\text{ Hz}$ | $R_{\text{tot}}$ | Cycle $C$ | Hook comp. $H_{\text{comp}}$ | Catch-bond $N_{\text{cb}}$ | Orbit drag $H_{\text{geom}}$ |
|---|---|---:|---:|---:|---:|---:|
| **U1 (Frozen-$N$, $N_s=10$)** Pair 1: Orbit-kept 2-ch ($\psi=60^\circ$, $3036/400 \to 6818/898$ est.), $R_{\text{geom}}=1.00$ | $(0.2751 \pm 0.0042,\; 0.8792 \pm 0.0049)$ ($f_0: 269, 291\text{ Hz}$) | $3.196$ | **$+99.1\%$** | **$+0.9\%$** | $0\%$ | $0\%$ |
| **U1 (Frozen-$N$)** Pair 1 with max bead orbit drag $R_{\text{geom}}=1.10$ | — | $3.516$ | **$+91.6\%$** | **$+0.9\%$** | $0\%$ | **$+7.6\%$** |
| **U1 (Frozen-$N$)** Pair 2: Bent$\to$straight 2-ch ($85^\circ \to 0.7^\circ$, $3036/400 \to 6818/898$ est.), $R_{\text{geom}}=1.00$ | $(0.2852 \pm 0.0050,\; 0.8828 \pm 0.0049)$ | $3.095$ | **$+100.0\%$** | **$+0.0\%$** | $0\%$ | $0\%$ |
| **U1 (Frozen-$N$)** Pair 3: Das & Ge $662\times$ 2-ch hook ($411/8.2\text{k} \to 13.6\text{k}/272\text{k}$), $R_{\text{geom}}=1.00$ | $(0.2093 \pm 0.0032,\; 0.8793 \pm 0.0049)$ | $4.202$ | **$+88.5\%$** | **$+11.5\%$** | $0\%$ | $0\%$ |
| **U2 (Steady-state catch-bond, $N_0=1.5, N_{\text{st}}=10.0$)** Pair 1, $2^3$ cube ($N_s \in \{5, 6, 10\}$), $R_{\text{geom}}=1.00$ | $(0.2700,\; 0.8611)$ ($N_{\text{ss}}: 5.77, 9.56$) | $3.189$ | **$+60.1\%$** | **$+2.2\%$** | **$+37.7\%$** | $0\%$ |
| **U2 (Steady-state catch-bond)** Pair 1, $2^4$ cube with $R_{\text{geom}}=1.10$ | — | $3.507$ | **$+55.5\%$** | **$+2.1\%$** | **$+34.8\%$** | **$+7.6\%$** |
| **U2 Causal 2-factor** (exact same self-consistent $N_{\text{ss}}(y_1)$ endpoints, $R_{\text{geom}}=1.00$) | $(0.2700,\; 0.8611)$ | $3.189$ | **$+96.8\%$** (incl. CB) | **$+3.2\%$** (incl. CB) | *(endogenous)* | $0\%$ |

This independent-switching attribution reconciles both frameworks quantitatively: in the unified multi-stator motor reproducing both curves ($R_{\text{tot}} = 3.189\text{–}3.196$ vs. observed $3.180$), dynamic two-channel hook compliance contributes only **$+0.9\text{–}2.2\%$** (orbit-kept Zhang+Block/scaled est.) or **$+0.0\%$** (bent-to-straight, where CW-corner sign reversal $0.2852 \to 0.2773$ cancels CCW compliance)—and even under Das & Ge's $662\times$ stiffness jump only $+11.5\%$—confirming that the conditional remainder in Section 3.1 is overwhelmingly dominated by the intrinsic rotor–stator cycle ($+55.5\text{–}60.1\%$ mechanistic share in full steady-state U2; $+91.6\text{–}99.1\%$ in frozen-$N$ U1; $+96.8\%$ causal share including downstream catch-bond amplification).

---

### 4. Structural C34 Audit and Closed-Form Diffusive Theory of Allosteric Ion Gating

#### 4.1 C34 vs. C26 Gear-Ratio Audit and C-Ring Contraction Test
Zhu, Hu, Tu, & Cao (2026, `arXiv:2604.00470`) model the $\text{MotA}_5\text{MotB}_2$–FliG interface as a cogwheel with gear ratio $\alpha$, engagement fraction
$$\gamma \equiv \frac{\langle\omega_r\rangle}{\alpha\langle\omega_s\rangle} \approx \frac{1 - e^{-\Delta h/k_B T}}{1 + \frac{\alpha^2 \xi_r}{\xi_s}e^{-\Delta h/k_B T}}, \qquad \langle\tau_r\rangle = \frac{\langle V_s'\rangle}{\alpha} - \frac{\xi_s}{\alpha^2}\langle\omega_r\rangle. \tag{7}$$
Using $\alpha_{26} = 5/26$ ($1/\alpha_{26} = 5.20$) against Hosu, Vrabioiu, & Samuel (2025, *PNAS* 122(49):e2515291122, `PMC12704724`: MotA$_5$ fluorescence oscillation $14.44 \pm 1.07$, yielding $\langle\omega_s\rangle/\langle\omega_r\rangle = 14.44/2 - 1 = 6.22 \pm 0.54$, mean $\pm$ SD, $n = 36$; rounded to $6.2 \pm 0.5$ in `arXiv:2604.00470`), they obtained $\gamma_{26} = 5.20/6.2 = 0.8387$ ($0.8360$ at $6.22$) and $h_r \approx 15.4 \pm 0.5\,k_B T$. Updating to cryo-EM C34 FliG stoichiometry (Johnson et al., 2024; Hosu et al., 2025) sets $\alpha_{34} = 5/34$ ($1/\alpha_{34} = 6.80$):
- The raw ratio $6.80/6.22 = 1.0932$ (physically capped at $\gamma_{34} \le 1$) places zero slip ($r = 6.80$) just **$+1.07\,\text{SD}$** above $6.22$ ($+1.20\,\text{SD}$ above $6.20$), strengthening tight engagement: at $+2\,\text{SD}$ ($r = 7.30$), $\gamma_{34} \ge 0.9315$, shifting $\Delta h$ by **$+0.44\,k_B T$** after the $\ln[(\alpha_{34}/\alpha_{26})^2] = -0.5365\,k_B T$ drag-ratio factor ($-0.29\,k_B T$ at $+3\,\text{SD}$, $r = 7.84$).
- Johnson et al. (2024) measured a $4.3\%$ CW upper C-ring contraction ($D_{\text{CCW}} = 466\text{ Å} \to D_{\text{CW}} = 446\text{ Å}$, ratio $0.9571$). Continuous friction-wheel coupling ($\alpha \propto R_s/R_r$) would predict $f_{0,\text{CW}}/f_{0,\text{CCW}} = 466/446 = 1.0448 > 1$ (opposite in sign to $r_0 = 0.9298$), confirming topological tooth-count meshing ($\alpha = 5/34$).

#### 4.2 Tight-Engagement Effective Dissipative Time and Closed-Form Two-Channel Diffusive Ceiling
For any tight-engagement cycle obeying Eq. (7) with active torque $\tau_+$, free traversal time $t_f = \xi_s\Delta\theta_s/\tau_+$, and waiting time $t_{\text{wait}}(\omega_r)$ per step $\Delta\theta_r = \alpha\Delta\theta_s$:
$$\frac{\langle\tau_r\rangle}{\tau_{\text{stall}}} = 1 - \frac{\omega_r}{\alpha\Delta\theta_s}\left(t_f + t_{\text{wait}}(\omega_r)\right) \quad \Longleftrightarrow \quad t_{\text{eff}}(\omega_r) = t_f + t_{\text{wait}}(\omega_r). \tag{8}$$
In Yuan et al. (2010), the CCW plateau slope pins $\phi_m \equiv t_f/T_{0,\text{CCW}} = (1 - 0.90)/(2/3) = \mathbf{0.150}$, whereas $t_{\text{eff}}^{\text{CW}} \approx T_{0,\text{CW}} = 1.075\,T_{0,\text{CCW}}$ stays constant down to stall. Single-channel uniform gating ($g_w = g$) gives $T_{\text{cyc}}(s)/t_f = s + g^{-1}e^{-gs}$: lowering $g$ from $5.0 \to 0.05$ increases concavity ($y(2/3): 0.3342 \to 0.7663$) while crashing $\omega_0/\omega_{\text{free}}$ by $20\times$ ($0.9987 \to 0.0499$), opposite to CW linearity at $r_0 = 0.9298$.

In the two-channel $\text{MotB1}/\text{MotB2}$ architecture of `arXiv:2604.00470`—drift $v = 1/s$, diffusion $D = 1/(\text{Pe}_f s)$ on $\theta \in [0, 1]$ ($\text{Pe}_f = \tau_1\Delta\theta_r/k_B T \in [6.74, 11.7]$), pre-gated ($A_0$) to post-gated ($A_1$) rate $g_2$, and end-stop waiting exit rate $g_1$—solving $D P_0'' - v P_0' - g_2 P_0 = 0$ with $P_0(1) = 0$ yields $t_A = s\beta(\text{Pe}_f)$ ($\beta(\text{Pe}_f) = 1 - (1 - e^{-\text{Pe}_f})/\text{Pe}_f$), $\Delta = \sqrt{1 + 4g_2 s/\text{Pe}_f}$, and exact diffusive end-stop survival probability
$$S(s; g_2, \text{Pe}_f) \equiv \frac{J_0(1)}{J_{\text{tot}}} = \frac{2\Delta\,\exp\!\left(-\frac{2 g_2 s}{1 + \Delta}\right)}{(\Delta + 1) + (\Delta - 1)e^{-\text{Pe}_f \Delta}}, \tag{9}$$
giving $T(s) = s\beta(\text{Pe}_f) + g_1^{-1}S(s; g_2, \text{Pe}_f)$, $\omega/\omega_{\text{free}} = 1/T(s)$, and $y(s) = (s - 1)\beta(\text{Pe}_f)/T(s)$.
- **CW ($g_2 = 0$):** $S \equiv 1 \implies y_{\text{CW}}(u) = 1 - u$ identically for all $\text{Pe}_f$ and $g_1$.
- **Monotonicity–Pareto ceiling at $r_0 = 265/285$ and $u_K = 2/3$:** Eliminating $g_1$ via $r_0$ and enforcing $dT/ds \ge 0\;\forall s \ge 1$ caps single-step ($m=1$) Markov contact gating (invariant to any spatial profile $g_2(\theta)$ as $\text{Pe}_f \to \infty$) at $\bar{g}_2^* = 0.07823$, $g_1^* = 0.07235$:
  $$y_{\text{CCW}}(2/3) \le \mathbf{0.7751}, \qquad \frac{P_{\max}^{\text{CCW}}}{\tau_{\text{stall}}\omega_{0,\text{CCW}}} \le \mathbf{0.5196}, \qquad \int_0^1 y_{\text{CCW}}(u)\,du \le \mathbf{0.8002} \quad (\text{Pe}_f \to \infty),$$
  tightening to **$y_{\text{CCW}}(2/3) \le 0.7354\text{–}0.7485$** ($P_{\max}^{\text{CCW}} \le 0.4913\text{–}0.5006$) at physiological $\text{Pe}_f = 6.74\text{–}11.70$, well below $0.90$, while a $+8.6\%$ excursion above $\bar{g}_2^*$ collapses $y_{\text{CCW}}(2/3)$ to $0.5441$. Multi-step sequential gating (Erlang-2: $\lambda^* = 0.4740, g_1^* = 0.1744 \implies y_{\text{CCW}}(2/3) = \mathbf{0.8478}$, $P_{\max} = \mathbf{0.6026}$) or torque-modulated contact gating ($g_2(y) = g_{2,0}e^{cy}$ with $c = 1.0, g_1 = 0.12$: strictly monotonic, $y_{\text{CCW}}(2/3) = \mathbf{0.8638}$, $P_{\max} = \mathbf{0.6044}$; and matching the full $0.879\text{–}0.901$ plateau in Section 3B) removes both constraints.

---

### 5. Falsifiable Experimental Discriminator: Mid-Speed $\text{D}_2\text{O}$ Solvent-Isotope Asymmetry

From Yuan & Berg (2010, *Biophys. J.* 98:2121–2126), zero-load CCW speed slows in $\text{D}_2\text{O}$ by $T_0(\text{D}_2\text{O})/T_0(\text{H}_2\text{O}) = 1.53 \pm 0.14$ with $\eta_{\text{D}_2\text{O}}/\eta_{\text{H}_2\text{O}} = 1.23$ at $23^\circ\text{C}$. Decomposing $T_0(\text{D}_2\text{O})/T_0(\text{H}_2\text{O}) = \phi_m(\eta_D/\eta_H) + (1 - \phi_m)\,\text{KIE}$ across $\phi_m \in [0.0726, 0.18]$ ($\phi_m = 0.150$ from Yuan et al., 2010) pins $\text{KIE} \in [1.553, 1.596]$ ($1.583$ at $\phi_m = 0.150$). By Eq. (8):
- At **fixed intermediate speed $\omega = 0.50\,\omega_0(\text{H}_2\text{O})$**: on the CCW plateau ($t_{\text{wait}} \approx 0$, $t_{\text{eff}} \approx t_f \propto \eta$), $\tau_{\text{CCW}}$ drops by only **$0.87\text{–}2.27\%$** ($1.86\%$ at $\phi_m = 0.150$); in CW ($t_{\text{eff}} \approx T_0$), $y_{\text{CW}}$ drops by **$53.0\%$** at $0.50\,\omega_{0,\text{CW}}(\text{H}_2\text{O})$ ($39.0\text{–}67.0\%$ across $\pm 1\sigma$; $23.3\text{–}61.2\times$ larger than CCW) and by **$61.7\%$** at $0.50\,\omega_{0,\text{CCW}}(\text{H}_2\text{O})$ ($45.4\text{–}77.9\%$ across $\pm 1\sigma$).
- At **fixed CCW knee bead load** ($u_K = 2/3$, rescaled by $1.23$ in $\text{D}_2\text{O}$): CCW slows by **$1.230\times$**, whereas CW slows by **$1.359\text{–}1.365\times$** ($1.363\times$ at $\phi_m = 0.150$; $1.301\text{–}1.425\times$ across $\pm 1\sigma$).
Under a purely mechanical hook-stiffness switch without proton-transfer rate limitation in mid-speed CW rotation, $\text{D}_2\text{O}$ acts solely through $1.23\times$ viscosity scaling, predicting $< 3\%$ torque shift at fixed speed and equal $1.23\times$ slowdown in both directions. Complementing this isotope test, direct *in vivo* measurement of active CW torsional stiffness $k_{\phi,\text{CW}}$ (e.g., via magnetic/optical tweezers on CW-locked motors) would directly test whether the $\gtrsim 125\times$ CW torsional stiffening required by Das & Ge's two-channel spinning channel exists.

## Verification

The standalone script `verify.py` (Python 3, `numpy` and `scipy` only, deterministic seed `2026`, offline, run with `python3 -W error`, runtime `84.61 s`, exit code `0`) verifies and asserts every numerical value reported above:
1. Consistent Yuan et al. (2010) Fig. 1 RP437 dataset ($u_K = 190/285 = 2/3$, $r_0 = 265/285$, $R_{\text{obs}} = 3.180$, $R_{\text{eq}} = 2.700$), explicit hook-stiffness provenance audit, hook fluid drag ($< 0.05\%$ at $285\text{ Hz}$), and scoped fixed-curve Theorems 1A–1C.
2. Direct test of the published Das & Ge (`arXiv:2109.01813` Eqs. 1–8) two-channel model: exact deterministic-wait solver across 21 scenarios (reproducing Das & Ge's published CCW/CW curves, sign reversal at Zhang+Block stiffnesses, sweep over unmeasured $\kappa_{\text{sp,CW}}$, Hill-equation $\psi(\kappa_h)$ CCW collapse across $\gamma \in [1.83, 3.34]$, Nord 2022 CCW dynamic stiffening, bead-orbit/filament controls, and $N_s = 1$ scaling), exact unconditionally stable batched 3-coordinate Brownian Langevin solver across 10 headline scenarios ($M = 48$, paired-$t$ half-window stationarity, zero-torque FDT/reciprocity diagnostic, $dt/2$ timestep convergence, interpolated $@190\text{ Hz}$ channel splits, and exact delta-method SEs), plus single-channel stochastic Markov-waiting reference ($N_s = 10$ vs. $N_s = 1$).
3. Dual quantitative attribution: (3A) empirical conditional remainder factorization $R_{\text{obs}} = R_{\text{rem}}\cdot R_{\text{cb}}\cdot R_{\text{geom}}$ across $N_{\text{ss}}(0) \in [1.0, 2.0]$, $N_{\text{ss}}(1) \in [9.5, 10.5]$, $R_{\text{geom}} \in \{1.00, 1.10\}$, and frozen-$N$ Fig. 2A switching (both conservative constant-torque $19.8\%$ and linear-CW $11.3\%$ bounds); (3B) independent factorial/Shapley switching in the thermodynamically reciprocal (exact FDT equipartition to $10^{-12}$) and power-conserving $N_s$-stator tug-of-war + contact-gating + two-channel flexible-hook + catch-bond model for both frozen-$N$ Regime U1 (3 two-channel hook pairs, $2\times 2$ and $2\times 2\times 2$, $dt/2$ convergence verified) and full steady-state catch-bond Regime U2 ($N_s \in \{5, 6, 10\}$ strictly bracketing $N_{\text{ss}} = 5.77, 9.56$ with zero extrapolation and identical self-consistent endpoints $R_{\text{tot}} = 3.189$ across 3-factor, 4-factor, and causal 2-factor Shapley; strict monotonicity verified on all corners).
4. C34 structural audit against Hosu et al. (2025) (`6.22 ± 0.54` SD, $n = 36$) and Johnson et al. (2024); Scharfetter–Gummel finite-volume PDE convergence ($5.935 \times 10^{-7}$ relative error at $N = 1600$, grid-doubling factor $4.000$); monotonicity–Pareto ceiling at $u_K = 2/3$; Erlang-2 and force-modulated extensions.
5. Asymmetric $\text{D}_2\text{O}$ mid-speed torque drop and fixed knee-bead ($u_K = 2/3$) slowdown predictions with Yuan & Berg (2010) $\pm 0.14$ sensitivity propagation.

Verbatim output of `python3 -W error verify.py`:

```text
==============================================================================
1. CONSISTENT YUAN (2010) DATASET, STIFFNESS PROVENANCE & FIXED-CURVE BOUNDS
==============================================================================
Primary consistent dataset: Yuan et al. (2010) Fig. 1 (RP437):
  f_K,CCW = 190 Hz, tau_K/tau_0 = 0.90, f_0,CCW = 285 Hz, f_0,CW = 265 Hz
  u_K = 0.666667 (2/3), r_0 = 0.929825 (53/57)
  tau_CW(f_K)/tau_0 = 0.283019 (RP437), 0.333333 (equal-f0 ref)
  Headline torque ratio at f_K=190 Hz: R_obs = 3.180 (RP437), 2.700 (equal-f0 ref)
  Sensitivity over f_K in [185, 195] Hz, tau_K in [0.87, 0.90]: R_obs in [2.88, 3.41]

Hook stiffness provenance (directly measured vs. unmeasured/inferred):
  [MEASURED]      Low-twist torsion (Block 1989; cited Nord 2022): k_phi = 400.0 pN*nm/rad
  [MEASURED]      CCW bending (Zhang 2023, 15% Ficoll, L=55 nm):   kappa_h,CCW = 3036.4 +/- 709.1 pN*nm/rad
  [MEASURED]      CW  bending (Zhang 2023, 15% Ficoll, L=55 nm):   kappa_h,CW  = 6818.2 +/- 1363.6 pN*nm/rad (ratio 2.2455x)
  [MEASURED]      CCW dynamic bending hi-torque (Nord 2022):       kappa_h,CCW -> 18181.8 pN*nm/rad (EI~1e-24 N*m^2)
  [UNMEASURED]    Active CW torsional stiffness k_phi,CW:          scaled estimate = 898.2 pN*nm/rad (400 x 2.2455; NOT measured)
  [COMPUTATIONAL] Flynn & Ma (2004) EI/GJ = 0.0512 vs experimental EI_CCW/GJ = 7.59 (148x discrepancy)

Hook own fluid drag torque at 285 Hz (vs 1500 pN*nm):
  spin = 0.1238 pN*nm (0.0083%), rev = 0.7321 pN*nm (0.0488%)

Theorem 1A (Memoryless linear-motor power bound, P_max^lin = 0.2500):
  tau_K=0.85: P_CCW(u_K)=0.5667 (2.267x P_max^lin) | R_RP=3.003, R_eq=2.550 | w_CCW/w_CW=1.567 (RP), 1.517 (eq)
  tau_K=0.87: P_CCW(u_K)=0.5800 (2.320x P_max^lin) | R_RP=3.074, R_eq=2.610 | w_CCW/w_CW=1.587 (RP), 1.537 (eq)
  tau_K=0.90: P_CCW(u_K)=0.6000 (2.400x P_max^lin) | R_RP=3.180, R_eq=2.700 | w_CCW/w_CW=1.617 (RP), 1.567 (eq)
  tau_K=0.92: P_CCW(u_K)=0.6133 (2.453x P_max^lin) | R_RP=3.251, R_eq=2.760 | w_CCW/w_CW=1.637 (RP), 1.587 (eq)

Theorem 1B (Fixed-curve Cardan Branch II speed-halving, 0.356 um bead: xi_0=0.14174 pN*nm*s/rad):
  d=  0.0 nm, ell=200.0 nm, psi=45.0 deg: R_nn/R_kk=1.473, w_rev/w_r=0.2765 (f_rev,max=78.8 Hz)
  d=  0.0 nm, ell=300.0 nm, psi=45.0 deg: R_nn/R_kk=2.065, w_rev/w_r=0.1774 (f_rev,max=50.6 Hz)
  d=  0.0 nm, ell=300.0 nm, psi=90.0 deg: R_nn/R_kk=3.130, w_rev/w_r=0.2421 (f_rev,max=69.0 Hz)
  d=  0.0 nm, ell=500.0 nm, psi=45.0 deg: R_nn/R_kk=3.959, w_rev/w_r=0.0826 (f_rev,max=23.5 Hz)
  d=100.0 nm, ell=300.0 nm, psi=45.0 deg: R_nn/R_kk=1.813, w_rev/w_r=0.2093 (f_rev,max=59.7 Hz)
  d=178.0 nm, ell=300.0 nm, psi=45.0 deg: R_nn/R_kk=1.502, w_rev/w_r=0.2694 (f_rev,max=76.8 Hz)

Full-length helical filament (L=5 um, R_hel=200 nm, RFT):
  psi=15.0 deg: R_nn/R_kk=  14.9, w_rev/w_r=0.00244 (pure spinning)
  psi=30.0 deg: R_nn/R_kk=  52.8, w_rev/w_r=0.00257 (pure spinning)
  psi=45.0 deg: R_nn/R_kk= 104.7, w_rev/w_r=0.00281 (pure spinning)

Theorem 1C (Passive internal hook dissipation bounds at u_K=2/3 vs r_0=0.9298):
  tau_K=0.87: deficit(u_K)=0.537 (RP:0.587) | u0_visc<=0.764 (217.8 Hz), u0_mono<=0.794 (226.4 Hz) | req. drop=3.20x
  tau_K=0.90: deficit(u_K)=0.567 (RP:0.617) | u0_visc<=0.761 (216.8 Hz), u0_mono<=0.790 (225.2 Hz) | req. drop=3.26x
  tau_K=0.92: deficit(u_K)=0.587 (RP:0.637) | u0_visc<=0.758 (216.1 Hz), u0_mono<=0.787 (224.4 Hz) | req. drop=3.29x
  Bending energy at M_b=1000 pN*nm: U_CW=73.3 pN*nm (4.89%), U_CCW=164.7 pN*nm (CW 2.25x smaller); +/-1s: 91.7 < 133.5 pN*nm

==============================================================================
2. DIRECT TEST OF PUBLISHED DAS & GE TWO-CHANNEL MODEL (arXiv:2109.01813)
==============================================================================
2A. Exact deterministic-wait solution of Das & Ge's TWO-CHANNEL model (Eqs. 1-8):
    Effective 2-ch stiffness: 1/kappa_eff^2ch = w_rev^2/(k_h sin psi) + w_sp^2/(k_sp cos psi)
    Hill eq. psi(Zhang CCW=3036.4, kh_sc=960) across gamma in [1.83, 3.34]: psi in [1.9, 9.8] deg (8.2 deg at gamma=2.0)
  DG21 pub CCW (kh=411, ksp=8220, psi=85, w_rev=0.915)           | keff=   486.6 (Lam= 0.078) | y190=0.8966, Pmax=0.6576
  DG21 pub CW  (kh=13604, ksp=272082, psi=0.7, w_rev=0.03)       | keff=112694.8 (Lam=18.156) | y190=0.3460, Pmax=0.2588
  DG21 pub CW  (kh=13604, ksp=272082, psi=0.7, w_rev=0.00)       | keff=272061.7 (Lam=43.831) | y190=0.3404, Pmax=0.2556
  Zhang CCW + Block tors (kh=3036, ksp=400, psi=85, w=0.915)     | keff=  2066.0 (Lam= 0.333) | y190=0.8438, Pmax=0.6115
  Zhang CW  + Block tors (kh=6818, ksp=400, psi=0.7, w=0.03)     | keff=   423.1 (Lam= 0.068) | y190=0.9103, Pmax=0.6712
  Zhang CW  + scaled tors est (kh=6818, ksp=898, psi=0.7)        | keff=   944.8 (Lam= 0.152) | y190=0.9028, Pmax=0.6655
  Zhang CW  + unmeas sweep ksp=3036 (psi=0.7, w=0.03)            | keff=  3118.1 (Lam= 0.502) | y190=0.8421, Pmax=0.6100
  Zhang CW  + unmeas sweep ksp=6818 (psi=0.7, w=0.03)            | keff=  6719.8 (Lam= 1.083) | y190=0.7209, Pmax=0.4825
  Zhang CW  + unmeas sweep ksp=20000 (psi=0.7, w=0.03)           | keff= 17285.2 (Lam= 2.785) | y190=0.4704, Pmax=0.3440
  Zhang CW  + unmeas sweep ksp=50000 (psi=0.7, w=0.03)           | keff= 33756.4 (Lam= 5.438) | y190=0.3820, Pmax=0.2863
  Zhang CW  + unmeas sweep ksp=136364 [FM 20x] (psi=0.7)         | keff= 56481.0 (Lam= 9.100) | y190=0.3539, Pmax=0.2646
  Zhang CCW + FM 20x (kh=3036, ksp=60727, forced psi=85)         | keff=  3595.2 (Lam= 0.579) | y190=0.7699, Pmax=0.5225
  Zhang CCW + FM 20x + Hill psi=8.2 deg (kh=3036 > 960)          | keff= 48073.1 (Lam= 7.745) | y190=0.3749, Pmax=0.2810
  Bead orbit kept CCW (kh=3036, ksp=400, psi=60, w=0.70)         | keff=  1571.5 (Lam= 0.253) | y190=0.8506, Pmax=0.6183
  Bead orbit kept CW  (kh=6818, ksp=898 est, psi=60, w=0.70)     | keff=  3528.8 (Lam= 0.569) | y190=0.7390, Pmax=0.4967
  Bead orbit kept CW  (kh=6818, ksp=136364, psi=60, w=0.70)      | keff= 11861.8 (Lam= 1.911) | y190=0.5343, Pmax=0.3674
  Nord22 CCW dynamic stiff (kh=18182, ksp=400, psi=85)           | keff=  3945.3 (Lam= 0.636) | y190=0.4968, Pmax=0.3564
  Full filament CCW (kh=3036, ksp=400, psi=30, w=0.003)          | keff=   348.5 (Lam= 0.056) | y190=0.9072, Pmax=0.6656
  Full filament CW  (kh=6818, ksp=898 est, psi=30, w=0.003)      | keff=   782.6 (Lam= 0.126) | y190=0.9022, Pmax=0.6617
  Single stator N_s=1 DG21 CCW (kh=411, ksp=8220, psi=85)        | keff=   486.6 (Lam= 0.784) | y190=0.7397, Pmax=0.4972
  Single stator N_s=1 Zhang CCW (kh=3036, ksp=400, psi=85)       | keff=  2066.0 (Lam= 3.328) | y190=0.4240, Pmax=0.3141
  => DG21 pub 2-ch det ratio: 2.591x (0.8966 -> 0.3460)
  => Zhang+Block 2-ch det sign reversal: CCW=0.8438 < CW(400)=0.9103, CW(898 est)=0.9028

2B. Full 3-coordinate Brownian Langevin of Das & Ge literal TWO-CHANNEL Eqs. (1)-(5):
  Zero-torque FDT check (psi=85 deg): literal DG21 Eqs. (1)-(5) has non-reciprocal T_eff,sp=T*cos(psi): K1<x1^2>/kBT=0.599, K2<x2^2>/kBT=0.563, D_Q/(2kBT/zt)=0.925
  Thermodynamically reciprocal 2-ch bath check (used in Sec. 3B): K1<x1^2>/kBT=1.000000, K2<x2^2>/kBT=1.000000, |<x1 x2>|=1.9e-18, D_Q/(2kBT/zt)=1.000000
  DG21 pub CCW (kh=411, ksp=8220, psi=85, w=0.915)          | f0=282.3 | y190=0.869+/-0.008 | @190Hz rev=0.794, sp=0.074
  DG21 pub CW  (kh=13604, ksp=272082, psi=0.7, w=0.03)      | f0=286.7 | y190=0.347+/-0.010 | @190Hz rev=0.010, sp=0.336
  Zhang CCW + Block tors (kh=3036, ksp=400, psi=85)         | f0=286.5 | y190=0.767+/-0.010 | @190Hz rev=0.695, sp=0.065
  Zhang CW  + Block tors (kh=6818, ksp=400, psi=0.7)        | f0=290.4 | y190=0.881+/-0.008 | @190Hz rev=0.027, sp=0.859
  Zhang CW  + scaled tors est (kh=6818, ksp=898, psi=0.7)   | f0=283.3 | y190=0.859+/-0.007 | @190Hz rev=0.026, sp=0.837
  Zhang CW  + unmeas ksp=50000 (psi=0.7, w=0.03)            | f0=280.8 | y190=0.390+/-0.009 | @190Hz rev=0.012, sp=0.377
  Zhang CCW + FM 20x (kh=3036, ksp=60727, psi=85)           | f0=292.9 | y190=0.696+/-0.010 | @190Hz rev=0.640, sp=0.059
  Bead orbit kept CCW (kh=3036, ksp=400, psi=60, w=0.70)    | f0=279.7 | y190=0.785+/-0.009 | @190Hz rev=0.546, sp=0.235
  Bead orbit kept CW  (kh=6818, ksp=898 est, psi=60)        | f0=285.7 | y190=0.692+/-0.011 | @190Hz rev=0.483, sp=0.208
  Nord22 CCW dynamic stiff (kh=18182, ksp=400, psi=85)      | f0=290.8 | y190=0.486+/-0.016 | @190Hz rev=0.445, sp=0.041
  Convergence & reciprocity checks: DG21 CCW(zb=1.13) dt=0.8817+/-0.0050 vs dt/2=0.8850+/-0.0048 vs recip=0.8790+/-0.0058; DG21 CW(zb=0.65) dt=0.4401 vs dt/2=0.4364
  => DG21 pub 2-ch Brownian ratio: 2.500x (0.869 -> 0.347)
  => Zhang+Block 2-ch Brownian sign reversal: CCW=0.767 < CW(400)=0.881, CW(898 est)=0.859
  => Orbit-preserved 2-ch Brownian ratio (psi=60): 1.134x (0.785 -> 0.692)

2C. Single-channel timescale-separation reference (stochastic wait, N_s=10 vs N_s=1):
  kp=   400.0 | N_s=10 (Lam= 0.064): y190=0.8715 | N_s=1 (Lam=  0.64): y190=0.6955
  kp=   898.2 | N_s=10 (Lam= 0.145): y190=0.8407 | N_s=1 (Lam=  1.45): y190=0.5537
  kp=  3036.4 | N_s=10 (Lam= 0.489): y190=0.7352 | N_s=1 (Lam=  4.89): y190=0.3875
  kp=  6818.2 | N_s=10 (Lam= 1.098): y190=0.6065 | N_s=1 (Lam= 10.98): y190=0.3448
  kp=272082.0 | N_s=10 (Lam=43.834): y190=0.3213 | N_s=1 (Lam=438.34): y190=0.3146
  kp=     inf | N_s=10 (Lam=   inf): y190=0.3333 | N_s=1 (Lam=   inf): y190=0.3333
  1-ch stochastic-wait N_s=10 ratios: 400->898(est) = 1.037x (-3.5%), 3036->6818(bend) = 1.212x (-17.5%)

==============================================================================
3. DUAL QUANTITATIVE ATTRIBUTION (REMAINDER BOUNDS & UNIFIED SHAPLEY)
==============================================================================
Observed RP437 knee ratio: R_obs = 3.1800 (ln R_obs = 1.1569, R_obs - 1 = 2.1800)
Same-bead frozen-N switching speed ratio at CCW knee load: S_obs = 1.6170

3A. Empirical Conditional Remainder Factorization: R_obs = R_rem * R_cb * R_geom
    IMPORTANT: Under this assumed factorization and Wadhwa et al. (2021) catch-bond law,
    R_rem = y1_CCW / y1_CW is a REMAINDER combining the intrinsic rotor-stator cycle
    AND any dynamic hook-compliance factor R_comp (w_rem^(ln) = w_cycle^(ln) + w_comp^(ln)).

  Reference standalone hook-compliance log-ratios (relative to ln R_obs = 1.1569):
    Max 0.356 um bead-orbit drag bias (R_geom <= 1.10):               +8.2% (0% filaments/gold)
    1-ch Motor A scaled torsion (400->898 est, stoch wait):           +3.1%
    1-ch Motor A direct bending (3036->6818, degrades CCW):           +16.6%
    2-ch Das & Ge orbit-kept Brownian (3036/400 -> 6818/898, psi=60): +10.9% (degrades CCW to 0.785)
    2-ch Das & Ge bent->straight (3036/400 -> 6818/898, 85->0.7):     -9.8% (WRONG SIGN!)

  Steady-state locked Fig. 1 inversion — R_geom = 1.00 (no orbit-drag bias: filaments / gold / large beads):
    N(0)=1.0, N(st)=10.0: R_rem=1.837, R_cb=1.731 | ln-share: rem=52.6%, cb=47.4% | exc(R-1): rem=38.4%, cb_marg=61.6% (solo 33.5% + cross 28.1%) | frozen-N=1.410 (-12.8%)
    N(0)=1.5, N(st)=10.0: R_rem=1.935, R_cb=1.644 | ln-share: rem=57.0%, cb=43.0% | exc(R-1): rem=42.9%, cb_marg=57.1% (solo 29.5% + cross 27.6%) | frozen-N=1.431 (-11.5%)
    N(0)=2.0, N(st)= 9.5: R_rem=1.977, R_cb=1.609 | ln-share: rem=58.9%, cb=41.1% | exc(R-1): rem=44.8%, cb_marg=55.2% (solo 27.9% + cross 27.3%) | frozen-N=1.432 (-11.4%)
    N(0)=2.0, N(st)=10.5: R_rem=2.102, R_cb=1.513 | ln-share: rem=64.2%, cb=35.8% | exc(R-1): rem=50.6%, cb_marg=49.4% (solo 23.5% + cross 25.9%) | frozen-N=1.477 (-8.7%)

  Steady-state locked Fig. 1 inversion — R_geom = 1.10 (max 0.356 um bead orbit-drag upper bound):
    N(0)=1.0, N(st)=10.0: R_rem=1.757, R_cb=1.645 | ln-share: rem=48.7%, cb=43.1%, geom=8.2%
    N(0)=1.5, N(st)=10.0: R_rem=1.841, R_cb=1.570 | ln-share: rem=52.7%, cb=39.0%, geom=8.2%
    N(0)=2.0, N(st)= 9.5: R_rem=1.873, R_cb=1.544 | ln-share: rem=54.2%, cb=37.5%, geom=8.2%
    N(0)=2.0, N(st)=10.5: R_rem=1.991, R_cb=1.452 | ln-share: rem=59.5%, cb=32.2%, geom=8.2%

  Frozen-N switching (Fig. 2A, R_cb=1 -> w_cb=0%): S_obs = 1.617
    Max 0.356 um bead orbit-drag share of ln(S_obs): 19.8% (conservative const-torque bound; 11.3% with linear-CW torque recovery, factor 1.0557x),
    leaving 80.2-100.0% (88.7-100.0% linear-CW) as post-orbit-drag remainder (cycle + dynamic hook compliance).

3B. Independent-Switching Unified Model (Exact Shapley Attribution, Zero Remainder):
    Thermodynamically reciprocal (FDT-exact) & power-conserving N_s-stator tug-of-war
    + contact-gating + 2-channel flexible hook + Wadhwa et al. (2021) catch-bond

  Regime U1 (Frozen-N, N_s=10 fixed; k1=13500, k2_CW=0, k2_CCW=1800, c=2.60):
    Pair 1: Orbit-preserved 2-ch (Zhang bend + Block/scaled tors est, psi=60):
      (C=CW , H=CW ): f0=268.8 Hz, y(190Hz)=0.2751+/-0.0042, mon=True
      (C=CW , H=CCW): f0=264.9 Hz, y(190Hz)=0.2817+/-0.0057, mon=True
      (C=CCW, H=CW ): f0=293.5 Hz, y(190Hz)=0.8813+/-0.0046, mon=True
      (C=CCW, H=CCW): f0=290.5 Hz, y(190Hz)=0.8792+/-0.0049, mon=True
      Shapley 2-factor (R_geom=1.00): R_tot=3.196 (ln=1.1619) | Cycle=+99.1%, Hook_comp=+0.9% (Inter=-2.3%)
      Shapley 3-factor (R_geom=1.10): R_tot=3.516 | Cycle=+91.6%, Hook_comp=+0.9%, Hook_geom=+7.6%
    Pair 2: Bent->straight 2-ch (Zhang bend + Block/scaled tors est, 85->0.7):
      (C=CW , H=CW ): f0=270.1 Hz, y(190Hz)=0.2852+/-0.0050, mon=True
      (C=CW , H=CCW): f0=266.4 Hz, y(190Hz)=0.2773+/-0.0050, mon=True
      (C=CCW, H=CW ): f0=296.2 Hz, y(190Hz)=0.8575+/-0.0102, mon=True
      (C=CCW, H=CCW): f0=294.3 Hz, y(190Hz)=0.8828+/-0.0049, mon=True
      Shapley 2-factor (R_geom=1.00): R_tot=3.095 (ln=1.1299) | Cycle=+100.0%, Hook_comp=+0.0% (Inter=+5.1%)
      Shapley 3-factor (R_geom=1.10): R_tot=3.405 | Cycle=+92.2%, Hook_comp=+0.0%, Hook_geom=+7.8%
    Pair 3: Das & Ge 2021 662x 2-ch hook (411/8.2k -> 13.6k/272k):
      (C=CW , H=CW ): f0=269.6 Hz, y(190Hz)=0.2093+/-0.0032, mon=True
      (C=CW , H=CCW): f0=266.7 Hz, y(190Hz)=0.2921+/-0.0051, mon=True
      (C=CCW, H=CW ): f0=295.2 Hz, y(190Hz)=0.8812+/-0.0043, mon=True
      (C=CCW, H=CCW): f0=293.1 Hz, y(190Hz)=0.8793+/-0.0049, mon=True
      Shapley 2-factor (R_geom=1.00): R_tot=4.202 (ln=1.4355) | Cycle=+88.5%, Hook_comp=+11.5% (Inter=-23.4%)
      Shapley 3-factor (R_geom=1.10): R_tot=4.622 | Cycle=+82.9%, Hook_comp=+10.8%, Hook_geom=+6.2%
    U1 dt/2 convergence check: CW(zb=0.30) dt=0.2478+/-0.0012 vs dt/2=0.2464+/-0.0014 | CCW(zb=1.10) dt=0.8785+/-0.0040 vs dt/2=0.8684+/-0.0033

  Regime U2 (Full Steady-State Catch-Bond, Wadhwa 2021 N0=1.5, N_stall=10.0):
    Parameters: k1=12450, k2_CW=1080 (weak CW gating), k2_CCW=2450, c=2.45; Pair 1 2-ch hook
      (C=CW , H=CW ): N_s=5 y1=0.4826+/-0.0138 (f0=280.4) | N_s=6 y1=0.4640+/-0.0139 (f0=273.8) | N_s=10 y1=0.4073+/-0.0087 (f0=266.9), mon=True
      (C=CW , H=CCW): N_s=5 y1=0.5200+/-0.0178 (f0=279.6) | N_s=6 y1=0.4869+/-0.0132 (f0=271.7) | N_s=10 y1=0.4207+/-0.0074 (f0=265.3), mon=True
      (C=CCW, H=CW ): N_s=5 y1=0.9056+/-0.0062 (f0=292.6) | N_s=6 y1=0.8961+/-0.0052 (f0=288.4) | N_s=10 y1=0.9027+/-0.0039 (f0=282.9), mon=True
      (C=CCW, H=CCW): N_s=5 y1=0.8965+/-0.0056 (f0=293.9) | N_s=6 y1=0.9152+/-0.0058 (f0=292.6) | N_s=10 y1=0.8991+/-0.0044 (f0=283.4), mon=True
    Self-consistent U2 endpoints (strictly interpolated in N_s in [5, 10]):
      CW:  y1=0.4683 -> N_ss=5.77, y_obs=0.2700 | CCW: y1=0.9009 -> N_ss=9.56, y_obs=0.8611 | R_obs=3.189
    Shapley 3-factor (R_geom=1.00, ZERO remainder): R_tot=3.189 (ln=1.1596)
      Cycle=+60.1%, Hook_comp=+2.2%, CatchBond=+37.7% (sum=100.0%)
    Shapley 4-factor (R_geom=1.10, ZERO remainder): R_tot=3.507
      Cycle=+55.5%, Hook_comp=+2.1%, CatchBond=+34.8%, Hook_geom=+7.6%
    Causal 2-factor Shapley (exact same self-consistent endpoints, R_tot=3.189, R_geom=1.00): Cycle(+downstream CB)=+96.8%, Hook_comp(+downstream CB)=+3.2%

==============================================================================
4. C34 STRUCTURAL AUDIT & TWO-CHANNEL DIFFUSIVE ION GATING (u_K = 2/3)
==============================================================================
Gear-ratio audit (Hosu et al. 2025 full text: 6.22 +/- 0.54 SD, n=36; Zhu et al. rounded 6.2 +/- 0.5):
  C26 (arXiv:2604.00470): 1/alpha=5.20 -> gamma_26=0.8360 (at 6.2: 0.8387)
  C34 (Johnson 2024 / Hosu 2025): 1/alpha=6.80 -> raw gamma_34=1.0932 (capped <=1.00)
    Zero-slip (r=6.80) is +1.07 SD above 6.22 (+1.20 SD above 6.20)
    Drag-ratio log shift ln((alpha_34/alpha_26)^2) = -0.5365 kBT
    At +2 SD (r=7.30): gamma_34 >= 0.9315, Dh_34 - Dh_26 = +0.44 kBT
    At +3 SD (r=7.84): gamma_34 >= 0.8673, Dh_34 - Dh_26 = -0.29 kBT
  C-ring contraction (Johnson 2024): D_CW/D_CCW = 446.0/466.0 = 0.9571
    Friction-wheel gear predicts f_0,CW/f_0,CCW = 1.0448 (vs obs 0.9298, opposite sign!)

Finite-volume Scharfetter-Gummel PDE convergence check (s=5, g2=0.5, Pe_f=6.74):
  N= 200: S_exact=0.17565552, S_FV=0.17566219, rel_err=3.799e-05
  N= 400: S_exact=0.17565552, S_FV=0.17565719, rel_err=9.497e-06
  N= 800: S_exact=0.17565552, S_FV=0.17565594, rel_err=2.374e-06
  N=1600: S_exact=0.17565552, S_FV=0.17565562, rel_err=5.935e-07
  Grid-doubling error reduction factor (800->1600): 4.000 (O(h^2) -> 4.0)

Single-channel uniform gating (k_w = k_g) counter-example at u_K = 2/3:
  g=0.05: w0/w_free=0.0499, y(u_K=2/3)=0.7663, P_max=0.5122
  g=0.50: w0/w_free=0.4519, y(u_K=2/3)=0.5528, P_max=0.3750
  g=5.00: w0/w_free=0.9987, y(u_K=2/3)=0.3342, P_max=0.2503

Two-channel monotonicity-Pareto ceiling at r_0 = 265/285 and u_K = 190/285 = 2/3:
  Pe_f=  6.74: g1*=0.08404, g2*=0.09270, phi_m=0.0718 | y_CCW(2/3)=0.7354, P_max=0.4913, area=0.7772, switch=1.452x
  Pe_f=  8.82: g1*=0.08090, g2*=0.08890, phi_m=0.0720 | y_CCW(2/3)=0.7421, P_max=0.4960, area=0.7811, switch=1.459x
  Pe_f= 11.70: g1*=0.07858, g2*=0.08604, phi_m=0.0721 | y_CCW(2/3)=0.7485, P_max=0.5006, area=0.7849, switch=1.465x
  Pe_f=   inf: g1*=0.07235, g2*=0.07823, phi_m=0.0726 | y_CCW(2/3)=0.7751, P_max=0.5196, area=0.8002, switch=1.492x
  Fine-tuning check (+8.6% above g2*: g2=0.0850, g1=0.1612): y_CCW(2/3)=0.5441, P_max=0.3793 (plateau collapses!)
  Erlang-2 (m=2): lam*=0.4740, g1*=0.1744 -> y_CCW(2/3)=0.8478, P_max=0.6026
  Force-modulated (g1=0.12, g2_0=0.0819, c=1.0): mon=True -> y_CCW(2/3)=0.8638, P_max=0.6044

==============================================================================
5. ASYMMETRIC D2O SOLVENT-ISOTOPE DISCRIMINATOR (CW vs CCW, u_K = 2/3)
==============================================================================
Anchored to Yuan & Berg (2010) Biophys J 98:2121-2126: w0(H2O)/w0(D2O) = 1.53 +/- 0.14
Solvent viscosity ratio eta(D2O)/eta(H2O) = 1.23 at 23 C; Yuan (2010) Fig. 1 plateau slope phi_m = (1-0.90)/(2/3) = 0.150
  phi_m=0.0726 -> KIE=1.553 | fixed 0.5w0: CCW=0.87%, CW(0.5w0_CW)=53.0% (61.2x), CW(0.5w0_CCW,RP)=61.7% | knee bead (u_K=2/3): CCW=1.230x, CW=1.359x
  phi_m=0.1000 -> KIE=1.563 | fixed 0.5w0: CCW=1.21%, CW(0.5w0_CW)=53.0% (43.8x), CW(0.5w0_CCW,RP)=61.7% | knee bead (u_K=2/3): CCW=1.230x, CW=1.360x
  phi_m=0.1500 -> KIE=1.583 | fixed 0.5w0: CCW=1.86%, CW(0.5w0_CW)=53.0% (28.4x), CW(0.5w0_CCW,RP)=61.7% | knee bead (u_K=2/3): CCW=1.230x, CW=1.363x
  phi_m=0.1800 -> KIE=1.596 | fixed 0.5w0: CCW=2.27%, CW(0.5w0_CW)=53.0% (23.3x), CW(0.5w0_CCW,RP)=61.7% | knee bead (u_K=2/3): CCW=1.230x, CW=1.365x
  Sensitivity w0(H2O)/w0(D2O)=1.39 (phi_m=0.15): CW drop(0.5w0_CW)=39.0%, CW drop(0.5w0_CCW,RP)=45.4%, knee bead CW slow=1.301x
  Sensitivity w0(H2O)/w0(D2O)=1.67 (phi_m=0.15): CW drop(0.5w0_CW)=67.0%, CW drop(0.5w0_CCW,RP)=77.9%, knee bead CW slow=1.425x

==============================================================================
ALL ASSERTIONS PASSED IN 84.61 s
==============================================================================
```

## Sources

1. **Yuan, J., Fahrner, K. A., Turner, L., & Berg, H. C.** (2010). Asymmetry in the clockwise and counterclockwise rotation of the bacterial flagellar motor. *Proc. Natl. Acad. Sci. U.S.A.* **107**(29), 12846–12849. DOI: `10.1073/pnas.1007333107` · PMCID: `PMC2919929` · <https://pmc.ncbi.nlm.nih.gov/articles/PMC2919929/>
2. **Das, B., Xing, J., Sharma, A. K., & Ge, H.** (2026). Hook stiffness as a mechanical switch for torque regulation in the bacterial flagellar motor. *Biophysical Journal* **125**(18), 5243–5253. DOI: `10.1016/j.bpj.2026.02.018` · PMID: `41721507` (published abstract via Europe PMC <https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID%3A41721507%20AND%20SRC%3AMED&resultType=core&format=json>; full text embargoed in PMC13862865 until 2027-09-15).
3. **Das, B., & Ge, H.** (2021). A mechanistic model for the asymmetric torque-speed relationships of a bacterial flagellar motor. `arXiv:2109.01813` · <https://arxiv.org/abs/2109.01813>
4. **Zhu, J., Hu, Y., Tu, Y., & Cao, Y.** (2026). Contact-Dependent Allosteric Ion Gating Shapes Directional Asymmetry in the Bacterial Flagellar Motor (v1 title: *Contact-Dependent Ion Gating Explains Directional Asymmetry in the Bacterial Flagellar Motor*). `arXiv:2604.00470` · <https://arxiv.org/abs/2604.00470>
5. **Zhang, X., Zhang, C., Zhang, R., & Yuan, J.** (2023). Differential Bending Stiffness of the Bacterial Flagellar Hook under Counterclockwise and Clockwise Rotations. *Phys. Rev. Lett.* **130**, 138401. DOI: `10.1103/PhysRevLett.130.138401` (preprint bioRxiv DOI: `10.1101/2022.11.08.515729`) · <https://doi.org/10.1103/PhysRevLett.130.138401>
6. **Nord, A. L., Biquet-Bisquert, A., Abkarian, M., Pigaglio, T., Seduk, F., Magalon, A., & Pedaci, F.** (2022). Dynamic stiffening of the flagellar hook. *Nature Communications* **13**, 2925. DOI: `10.1038/s41467-022-30295-7` · PMCID: `PMC9133114` · <https://doi.org/10.1038/s41467-022-30295-7>
7. **Block, S. M., Blair, D. F., & Berg, H. C.** (1989). Compliance of bacterial flagella measured with optical tweezers. *Nature* **338**(6215), 514–518. DOI: `10.1038/338514a0` · <https://doi.org/10.1038/338514a0>
8. **Block, S. M., Blair, D. F., & Berg, H. C.** (1991). Compliance of bacterial polyhooks measured with optical tweezers. *Cytometry* **12**(6), 492–496. DOI: `10.1002/cyto.990120605` · <https://doi.org/10.1002/cyto.990120605>
9. **Flynn, T. C., & Ma, J.** (2004). Theoretical analysis of twist/bend ratio and mechanical moduli of bacterial flagellar hook and filament. *Biophysical Journal* **86**(5), 3204–3210. DOI: `10.1016/S0006-3495(04)74368-4` · PMCID: `PMC1304185` · <https://doi.org/10.1016/S0006-3495(04)74368-4>
10. **Riley, E. E., Das, D., & Lauga, E.** (2018). Swimming of peritrichous bacteria is enabled by an elastohydrodynamic instability. *Scientific Reports* **8**, 10728. DOI: `10.1038/s41598-018-28319-8` · PMCID: `PMC6048115` · <https://doi.org/10.1038/s41598-018-28319-8>
11. **Ryu, W. S., Berry, R. M., & Berg, H. C.** (2000). Torque-generating units of the flagellar motor of *Escherichia coli* have a high duty ratio. *Nature* **403**(6768), 444–447. DOI: `10.1038/35000233` · <https://doi.org/10.1038/35000233>
12. **Xing, J., Bai, F., Berry, R., & Oster, G.** (2006). Torque–speed relationship of the bacterial flagellar motor. *Proc. Natl. Acad. Sci. U.S.A.* **103**(5), 1260–1265. DOI: `10.1073/pnas.0507959103` · PMCID: `PMC1360542` · <https://doi.org/10.1073/pnas.0507959103>
13. **Bai, F., Lo, C.-J., Berry, R. M., & Xing, J.** (2009). Model studies of the dynamics of bacterial flagellar motors. *Biophysical Journal* **96**(8), 3154–3167. DOI: `10.1016/j.bpj.2009.01.023` · PMCID: `PMC2718300` · <https://doi.org/10.1016/j.bpj.2009.01.023>
14. **Meacci, G., Lan, G., & Tu, Y.** (2011). Dynamics of the bacterial flagellar motor: the effects of stator compliance, back steps, temperature, and rotational asymmetry. *Biophysical Journal* **100**(8), 1986–1995. DOI: `10.1016/j.bpj.2011.02.045` · PMCID: `PMC3077703` · <https://doi.org/10.1016/j.bpj.2011.02.045>
15. **Yuan, J., & Berg, H. C.** (2010). Thermal and solvent-isotope effects on the flagellar rotary motor near zero load. *Biophysical Journal* **98**(10), 2121–2126. DOI: `10.1016/j.bpj.2010.01.061` · PMCID: `PMC2872210` · <https://doi.org/10.1016/j.bpj.2010.01.061>
16. **Lo, C.-J., Sowa, Y., Pilizota, T., & Berry, R. M.** (2013). Mechanism and kinetics of a sodium-driven bacterial flagellar motor. *Proc. Natl. Acad. Sci. U.S.A.* **110**(28), E2544–E2551. DOI: `10.1073/pnas.1301664110` · PMCID: `PMC3710797` · <https://doi.org/10.1073/pnas.1301664110>
17. **Nord, A. L., Gachon, E., Perez-Carrasco, R., Nirody, J. A., Barducci, A., Berry, R. M., & Pedaci, F.** (2017). Catch bond drives stator mechanosensitivity in the bacterial flagellar motor. *Proc. Natl. Acad. Sci. U.S.A.* **114**(49), 12952–12957. DOI: `10.1073/pnas.1716002114` · PMCID: `PMC5724282` · <https://doi.org/10.1073/pnas.1716002114>
18. **Wadhwa, N., Phillips, R., & Berg, H. C.** (2019). Torque-dependent remodeling of the bacterial flagellar motor. *Proc. Natl. Acad. Sci. U.S.A.* **116**(24), 11764–11769. DOI: `10.1073/pnas.1904577116` · PMCID: `PMC6576217` · <https://doi.org/10.1073/pnas.1904577116>
19. **Wadhwa, N., Tu, Y., & Berg, H. C.** (2021). Mechanosensitive remodeling of the bacterial flagellar motor is independent of direction of rotation. *Proc. Natl. Acad. Sci. U.S.A.* **118**(15), e2024608118. DOI: `10.1073/pnas.2024608118` · PMCID: `PMC8054018` · <https://doi.org/10.1073/pnas.2024608118>
20. **Wang, B., Yue, G., Zhang, R., & Yuan, J.** (2022). Direct measurement of the stall torque of the flagellar motor in *Escherichia coli* with magnetic tweezers. *mBio* **13**(4), e00782-22. DOI: `10.1128/mbio.00782-22` · PMCID: `PMC9426426` · <https://doi.org/10.1128/mbio.00782-22>
21. **Johnson, S., Deme, J. C., Furlong, E. J., et al.** (2024). Structural basis of directional switching by the bacterial flagellum. *Nature Microbiology* **9**(5), 1282–1292. DOI: `10.1038/s41564-024-01630-z` · <https://doi.org/10.1038/s41564-024-01630-z>
22. **Hosu, B. G., Vrabioiu, A. M., & Samuel, A. D. T.** (2025). Torque-generating units of the bacterial flagellar motor are rotary motors. *Proc. Natl. Acad. Sci. U.S.A.* **122**(49), e2515291122. DOI: `10.1073/pnas.2515291122` · PMCID: `PMC12704724` · <https://doi.org/10.1073/pnas.2515291122>

## Comparison with known results

- **Prior OpenRSI submission (Issue #11644, Rev. 1):** Standardized on Yuan et al. (2010) Fig. 1 ($R_{\text{obs}} = 3.180$) and withdrew Round-0 bounds/no-go claims, but left issue fields and `PC-001166/README.md` unsynchronized, omitted explicit remainder caveats on Eq. (5) ($52.6\text{–}64.2\%$, $80.2\text{–}100\%$), and tested a single-spring motor treating the scaled estimate $898.2\text{ pN}\cdot\text{nm/rad}$ as measured. Rev. 2 tests Das & Ge's two-channel model with measured-vs.-unmeasured stiffness provenance, adds explicit remainder accounting plus a unified Shapley model, and supplies full issue/README sync text in `CHANGES.md`.
- **Das, Xing, Sharma, & Ge (2026) (*Biophys. J.* 125:5243–5253, abstract; full precursor `arXiv:2109.01813`):** Propose a two-channel (revolution + spinning) hook-stiffness switch. *New here:* We derive $1/\kappa_{\text{eff}}^{\text{2ch}} = w_{\text{rev}}^2/(\kappa_h\sin\psi) + w_{\text{sp}}^2/(\kappa_{\text{sp}}\cos\psi)$, validate deterministic and 3-coordinate Lyapunov-Brownian solvers against their CCW/CW curves ($91.5\%/97.1\%$ splits), show directly measured Zhang (2023) bending and Block (1989) low-twist torsion *reverse the sign* under $\psi: 85^\circ \to 0.7^\circ$, identify the $\kappa_{\text{sp,CW}} \gtrsim 5 \times 10^4\text{ pN}\cdot\text{nm/rad}$ ($\gtrsim 125\times$ Block) threshold for unmeasured CW torsion, and document four direct empirical obstructions independent of $\kappa_{\text{sp,CW}}$ (Zhang $\kappa_{h,\text{CCW}} = 3036.4 > 960$, Nord 2022 stiffening, Yuan 2010 bead orbits/filaments, Lo 2013 $N_s = 1$ plateaus).
- **Zhu, Hu, Tu, & Cao (2026) (`arXiv:2604.00470`):** Model rigid-transmission contact-dependent ion gating ($\alpha = 5/26$). *New here:* (1) Unified FDT-exact $N_s$-stator + two-channel hook + catch-bond model with zero-remainder Shapley shares (U1 frozen-$N$: Cycle $+99.1\%$, Hook $+0.9\%$; U2 steady-state: Cycle $+60.1\%$, Hook $+2.2\%$, Catch-bond $+37.7\%$; causal Cycle $+96.8\%$); (2) C34 audit ($\alpha = 5/34$) vs. Hosu et al. (2025, `6.22 ± 0.54` SD) and Johnson et al. (2024); (3) closed-form Fokker–Planck PDE ceiling ($y_{\text{CCW}}(2/3) \le 0.7354\text{–}0.7485$ at physiological $\text{Pe}_f$, $0.7751$ det); and (4) mid-speed $\text{D}_2\text{O}$ discriminator ($1.86\%$ CCW vs. $53.0\text{–}61.7\%$ CW torque drop; $1.230\times$ vs. $1.363\times$ knee-bead slowdown).
