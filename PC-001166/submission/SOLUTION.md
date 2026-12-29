# Quantitative Attribution and Mechanochemical Tests for the Asymmetric Torque–Speed Curves of the *E. coli* Flagellar Motor (PC-001166)

## Result

Anchored consistently to **Yuan, Fahrner, Turner, & Berg (2010)** (*PNAS* 107:12846–12849, Fig. 1, RP437-derived locked strains: CCW torque falls $\approx 10\%$ up to the knee $f_K = 190\text{ Hz}$ and reaches zero at $f_{0,\text{CCW}} = 285\text{ Hz}$, giving $u_K = 190/285 = 2/3 \approx 0.6667$ and $\tau_K/\tau_0 = 0.90$; CW torque declines linearly from the same stall torque to $f_{0,\text{CW}} = 265\text{ Hz}$, giving $r_0 = 265/285 = 0.929825$ and $\tau_{\text{CW}}(f_K)/\tau_0 = 1 - 190/265 = 0.2830$), the observed CCW-to-CW torque ratio at the CCW knee is
$$R_{\text{obs}}(f_K) \equiv \frac{\tau_{\text{CCW}}(190\text{ Hz})}{\tau_{\text{CW}}(190\text{ Hz})} = \mathbf{3.180}$$
($2.88\text{–}3.41$ over $f_K \in [185, 195]\text{ Hz}$, $\tau_K/\tau_0 \in [0.87, 0.90]$; $R_{\text{eq}} = 2.700$ at equal $f_0 = 285\text{ Hz}$; same-bead switching speed ratio $S_{\text{obs}} = 1.617$ at the CCW knee load). We evaluate and quantitatively partition this divergence across flexible-hook mechanics, catch-bond stator remodeling, and the intrinsic rotor–stator ion-powered cycle:

1. **Direct test of the timescale-separation hook-switch mechanism (`arXiv:2109.01813`; abstract of Das, Xing, Sharma, & Ge, 2026) on calibrated plateau-and-knee motors:**
   - *Scope clarification of fixed-curve Kirchhoff–Stokes bounds (Section 1):* Steady-state 3D Kirchhoff–Stokes conservation rules out hook fluid drag ($\le 0.732\text{ pN}\cdot\text{nm} = 0.049\%$ of $1500\text{ pN}\cdot\text{nm}$ at $285\text{ Hz}$), memoryless linear-motor power amplification ($P_{\text{CCW}}(u_K) = 0.600\,\tau_0\omega_0 = 2.400\,P_{\max}^{\text{lin}}$, Theorem 1A), fixed-intrinsic-curve Cardan spinning switches ($\omega_{\text{rev}}/\omega_r \le 1/2$, capping bead revolution at $23.5\text{–}78.8\text{ Hz}$ vs. $265\text{ Hz}$, while full-length fluorescent filaments spin in *both* directions with $\omega_{\text{rev}}/\omega_r = 0.00244\text{–}0.00281$, Theorem 1B), and monotone internal hook dissipation ($u_{0,\text{visc}} \le 0.761$, $u_{0,\text{mono}} \le 0.790$ vs. $r_0 = 0.930$; CW bending energy $U_{\text{CW}} = 73.3\text{ pN}\cdot\text{nm}$ is $2.25\times$ *smaller* than CCW $164.7\text{ pN}\cdot\text{nm}$, Theorem 1C). However, Theorems 1A–1C do **not** rule out state-dependent timescale-separation hook switching, because an elastic hook alters the cycle dynamics when the motor alternates between a power stroke and a rotor-holding waiting state. We therefore withdraw any blanket no-go exclusion of Das et al. (2026) (whose full text is embargoed; our direct test uses its published abstract and its 2021 precursor `arXiv:2109.01813`) and withdraw the previous unqualified $< 1\%$ torsional-compliance bound.
   - *Exact finite-stiffness law and calibrated simulations (Section 2):* For a two-phase timescale-separation motor (power stroke $\tau_0$ + rotor-holding waiting well) calibrated to reproduce Yuan et al. (2010)'s CCW curve ($f_0 = 285\text{ Hz}$, $y(190\text{ Hz}) = 0.90\text{–}0.91$, high-load plateau $0.99$), the exact deterministic periodic-orbit torque–speed relation is $\tau/\tau_0 = (1 - \omega/\omega_0)/(1 - \Delta x/\Delta\theta)$, governed by the universal dimensionless stiffness parameter $\Lambda \equiv \kappa\,\Delta\theta/\tau_0$. Varying *only* $\kappa$ from soft ($\Lambda \lesssim 0.25$) to stiff ($\Lambda \gtrsim 8\text{–}40$) genuinely transforms the CCW plateau into a linear CW curve at identical stall torque and zero-load speed: applying Das & Ge (2021)'s CW stiffness ($\kappa_{\text{sp,CW}} = 272{,}082\text{ pN}\cdot\text{nm/rad}$, a $662\times$ jump from their $\kappa_{h,\text{CCW}} = 411\text{ pN}\cdot\text{nm/rad}$, evaluated in `verify.py` from our $400.0\text{ pN}\cdot\text{nm/rad}$ CCW reference, $\Lambda = 0.064 \to 43.83$), $y(190\text{ Hz})$ drops from $0.899 \to 0.353$ (full Brownian Langevin, $2.55\times$; $0.911 \to 0.340$, $2.68\times$ deterministic; $0.880 \to 0.347$, $2.54\times$ stochastic Markov waiting).
   - *Quantitative failure at directly measured *E. coli* hook stiffnesses:* Measured torsional stiffness is $k_{\phi,\text{CCW}} \approx 400\text{ pN}\cdot\text{nm/rad}$ (Block, Blair, & Berg, 1989; Nord et al., 2022), which is $7.59\times$ *softer* than Zhang et al. (2023)'s measured CCW bending stiffness $\kappa_{h,\text{CCW}} = 3036.4\text{ pN}\cdot\text{nm/rad}$—contradicting Flynn & Ma (2004)'s theoretical $EI/GJ = 0.0512$ (the $20\times$ multiplier $\kappa_{\text{sp}} = \kappa_h/0.05$ in `arXiv:2109.01813`) by **$148\times$**. At Zhang et al. (2023)'s measured $2.246\times$ CW stiffening:
     - Torsional stiffening ($400 \to 898.2\text{ pN}\cdot\text{nm/rad}$, full motor $\tau_0 = 1500\text{ pN}\cdot\text{nm}$): $y(190\text{ Hz})$ shifts by only **$-0.73\%$** (deterministic, $1.007\times$), **$-2.5\%$ to $-3.2\%$** (stochastic waiting, $1.026\text{–}1.033\times$), and **$-2.9\%$** (full Brownian Langevin, $0.899 \to 0.873$, $1.030\times$)—far below $R_{\text{obs}} = 3.180$.
     - Bending stiffness applied directly as coupling spring ($3036.4 \to 6818.2\text{ pN}\cdot\text{nm/rad}$): $y(190\text{ Hz})$ shifts from $0.771 \to 0.659$ (Brownian, **$-14.5\%$**, $1.170\times$; stochastic waiting $1.183\text{–}1.223\times$), simultaneously degrading CCW below $0.90$ and leaving CW strongly concave ($0.61\text{–}0.66$ vs. observed $0.283$).
     - *Independent obstructions:* (i) $\Lambda \propto 1/N_s$ implies that any hook stiffness high enough to linearize a 10-stator CW motor destroys the single-stator ($N_s = 1$) CCW plateau (already at $\kappa = 3036.4\text{ pN}\cdot\text{nm/rad}$, $N_s = 1$ collapses to $y(190\text{ Hz}) = 0.403\text{–}0.423$), contradicting single-stator CCW plateau measurements (Lo et al., 2013); (ii) Nord et al. (2022) measured $10\text{–}20\times$ dynamic bending stiffening in CCW up to $10^{-24}\text{ N}\cdot\text{m}^2$ without losing the CCW plateau; (iii) Yuan et al. (2010) Fig. 2A measured $r_{\text{CW}}/r_{\text{CCW}} = 1.14 \pm 0.13$ on $0.356\,\mu\text{m}$ beads and fixed alignment on full-length fluorescent filaments, directly contradicting a bent-to-straight ($\psi \approx 85^\circ \to 0.7^\circ$) geometric switch; and (iv) in a calibrated intrinsic contact-gated motor (Erlang-2, torque-free waiting), stiffening the hook across $400 \to 898.2 \to 3036.4 \to 6818.2 \to \infty\text{ pN}\cdot\text{nm/rad}$ shifts $y(190\text{ Hz})$ by only $-2.6\%$ ($400 \to 898.2$), $+0.2\%$ ($3036.4 \to 6818.2$), and $-4.1\%$ ($400 \to \infty$), preserving the CCW plateau at all stiffnesses.
2. **Explicitly defined quantitative attribution budget at $f_K = 190\text{ Hz}$ ($R_{\text{obs}} = 3.180$, Section 3):**
   Because apparent torque factors multiplicatively ($R_{\text{obs}} = R_{\text{int}} \cdot R_{\text{cb}} \cdot R_{\text{hook}}$), we define the **exact additive log-ratio share** $w_i^{(\ln)} \equiv \ln R_i / \ln R_{\text{obs}}$ ($\sum_i w_i^{(\ln)} = 1$, $\ln R_{\text{obs}} = 1.1569$) as our primary measure, and also report the **excess-over-1 partition** $(R_{\text{obs}} - 1) = (R_{\text{int}} - 1) + (R_{\text{cb}} - 1) + (R_{\text{int}} - 1)(R_{\text{cb}} - 1)$:
   - *Hook transmission:* Bead-orbit drag geometry bound ($R_{\text{geom}} \le 1.10$ for $0.356\,\mu\text{m}$ beads; $1.00$ for gold nanobeads and fixed-alignment filaments) accounts for **$0\text{–}8.2\%$** of $\ln R_{\text{obs}}$; torsional stiffening ($400 \to 898.2\text{ pN}\cdot\text{nm/rad}$) in a timescale-separation motor accounts for **$0.6\text{–}2.6\%$** of $\ln R_{\text{obs}}$ (and direct bending $3036.4 \to 6818.2$ for $13.5\%$, while failing to preserve the CCW plateau).
   - *Catch-bond stator remodeling* (Wadhwa, Tu, & Berg, 2021, direction-independent $N_{\max} = 11$, $N_{\text{ss}}(0) \in [1.0, 2.0]$, $N_{\text{ss}}(1) \in [9.5, 10.5]$): Contributes **$0\%$** in rapid $\sim 1\text{ s}$ frozen-$N$ wild-type switching (Yuan et al., 2010 Fig. 2A) and cannot initiate asymmetry ($R_{\text{int}} = 1 \implies R_{\text{cb}} = 1$). Under the upper-bound assumption of **full steady-state equilibration** in Fig. 1 locked curves (with $R_{\text{geom}} = 1.00$), inverting $y_{\text{obs}} = y_1 N_{\text{ss}}(y_1)/N_{\text{stall}}$ yields $R_{\text{int}} = 1.837\text{–}2.102$ and $R_{\text{cb}} = 1.513\text{–}1.731$, giving exact log-ratio shares of **$35.8\text{–}47.4\%$** for catch-bond amplification and **$52.6\text{–}64.2\%$** for the intrinsic rotor–stator cycle (or **$48.7\text{–}59.5\%$** intrinsic, **$32.2\text{–}43.1\%$** catch-bond, **$8.2\%$** orbit-drag when $R_{\text{geom}} = 1.10$ is also factored out). On the linear excess-over-1 scale ($R_{\text{obs}} - 1 = 2.180$, $R_{\text{geom}} = 1$), the solo intrinsic share is **$38.4\text{–}50.6\%$** and marginal remodeling removal is **$49.4\text{–}61.6\%$** (comprising **$23.5\text{–}33.5\%$** solo remodeling plus **$25.9\text{–}28.1\%$** multiplicative cross-term). In frozen-$N$ Fig. 2A switching ($S_{\text{obs}} = 1.617$, $w_{\text{cb}} = 0\%$), orbit-drag bias accounts for at most **$19.8\%$** of $\ln S_{\text{obs}}$ on $0.356\,\mu\text{m}$ beads and **$0\%$** on gold nanobeads and fixed-alignment filaments, leaving **$80.2\text{–}100\%$** of $\ln S_{\text{obs}}$ to the intrinsic rotor–stator cycle (with Fig. 1 $\to$ Fig. 2A agreement indicating at most partial remodeling during Fig. 1's $30\text{ s}$ Ficoll steps).
3. **C34 structural audit and closed-form diffusive theory of contact-dependent allosteric ion gating (`arXiv:2604.00470`, Section 4):**
   - Updating Zhu, Hu, Tu, & Cao (2026)'s $\alpha_{26} = 5/26$ to cryo-EM C34 stoichiometry ($\alpha_{34} = 5/34$, $1/\alpha_{34} = 6.80$) against Hosu, Vrabioiu, & Samuel (2025)'s directly reported $\langle\omega_s\rangle/\langle\omega_r\rangle = 6.22 \pm 0.54$ (mean $\pm$ SD, $n = 36$; rounded to $6.2 \pm 0.5$ in Zhu et al., 2026) places zero slip ($6.80$) at $+1.07\,\text{SD}$ above $6.22$ ($\gamma_{34} \ge 0.9315$ at $+2\,\text{SD}$, $r = 7.30$, shifting $\Delta h$ by $+0.44\,k_B T$ after the $-0.5365\,k_B T$ drag-ratio factor). Johnson et al. (2024)'s $4.3\%$ CW C-ring contraction ($446/466 = 0.9571$) contradicts friction-wheel coupling (which would predict $f_{0,\text{CW}}/f_{0,\text{CCW}} = 1.0448 > 1$), supporting topological tooth-count engagement.
   - Single-channel uniform gating ($k_w = k_g$) fails to produce CW linearity at $r_0 = 0.930$. Solving the two-channel diffusive Fokker–Planck PDE in closed form (Eq. 5, verified to $5.935 \times 10^{-7}$ relative error with $4.000$ $O(h^2)$ Scharfetter–Gummel convergence) yields a sharp monotonicity–Pareto ceiling at Yuan et al.'s consistent knee $u_K = 190/285 = 2/3$ and $r_0 = 265/285$: single-step ($m=1$) Markov contact gating is capped at $y_{\text{CCW}}(2/3) \le \mathbf{0.7751}$ ($P_{\max} \le 0.5196$, $\text{Pe}_f \to \infty$), tightening to **$0.7354\text{–}0.7485$** ($P_{\max} \le 0.4913\text{–}0.5006$) at physiological $\text{Pe}_f = 6.74\text{–}11.70$—well below Yuan et al.'s observed $0.90$—and a $+8.6\%$ excursion above $g_2^*$ collapses $y_{\text{CCW}}(2/3)$ to $0.5441$. Multi-step gating (Erlang-2: $y_{\text{CCW}}(2/3) = 0.8478$, $P_{\max} = 0.6026$) or modest torque-modulated gating ($g_1 = 0.12, c = 1.0$: strictly monotonic, $y_{\text{CCW}}(2/3) = 0.8638$, $P_{\max} = 0.6044$) substantially narrow the gap without fine-tuning.
4. **Falsifiable $\text{D}_2\text{O}$ kinetic isotope discriminator (Section 5):** Anchored to Yuan & Berg (2010, *Biophys. J.* 98:2121–2126; $\omega_0(\text{H}_2\text{O})/\omega_0(\text{D}_2\text{O}) = 1.53 \pm 0.14$, $\eta_{\text{D}_2\text{O}}/\eta_{\text{H}_2\text{O}} = 1.23$) and Yuan et al. (2010)'s plateau slope $\phi_m = (1 - 0.90)/(2/3) = 0.150$ (bracketed over $\phi_m \in [0.0726, 0.18]$), intrinsic ion gating pins $\text{KIE} \in [1.553, 1.596]$ ($1.583$ at $\phi_m = 0.150$) and predicts that $\text{H}_2\text{O} \to \text{D}_2\text{O}$ at fixed speed $0.50\,\omega_0(\text{H}_2\text{O})$ lowers CCW torque by only **$0.87\text{–}2.27\%$** ($1.86\%$ at $\phi_m = 0.150$) versus **$53.0\%$** in CW at $0.50\,\omega_{0,\text{CW}}$ ($39.0\text{–}67.0\%$ across $\pm 1\sigma$; $23.3\text{–}61.2\times$ larger) and **$61.7\%$** at $0.50\,\omega_{0,\text{CCW}}$ ($45.4\text{–}77.9\%$ across $\pm 1\sigma$), and slows a fixed knee-load bead ($u_K = 2/3$) by **$1.230\times$** in CCW versus **$1.359\text{–}1.365\times$** in CW ($1.363\times$ at $\phi_m = 0.150$; $1.301\text{–}1.425\times$ across $\pm 1\sigma$).

## Claim

partial result

## Which open part

PC-001166 asks what physical mechanism generates the divergent CCW (plateau-and-knee) and CW (nearly linear) torque–speed curves of *E. coli* at comparable stall torque and PMF, and whether the asymmetry can be quantitatively attributed to the rotor–stator ion-powered cycle, to torque transmission through the flexible hook, or to both. Two 2026 studies propose competing single-factor explanations—Das, Xing, Sharma, & Ge (*Biophys. J.*, 2026; precursor `arXiv:2109.01813`) invoke hook stiffness as a mechanical timescale-separation switch, whereas Zhu, Hu, Tu, & Cao (`arXiv:2604.00470`) invoke contact-dependent allosteric ion gating in a rigid-transmission cogwheel model—while neither paper quantitatively tests the other's mechanism or decomposes steady-state catch-bond stator remodeling.

This work addresses the **quantitative evaluation, attribution, and kinetic-constraint** part of PC-001166 on one consistent experimental dataset (Yuan et al., 2010 Fig. 1 & Fig. 2A): it directly tests the timescale-separation hook mechanism on calibrated plateau-and-knee motors (showing that it is mathematically viable only for $\gtrsim 30\text{–}100\times$ stiffness jumps across $\Lambda = \kappa\Delta\theta/\tau_0$, whereas directly measured *E. coli* hook stiffnesses give only a $2.25\times$ ratio, fail by an order of magnitude at torsional stiffness, and conflict with single-stator CCW plateaus, CCW dynamic strain-stiffening, and bead-orbit/filament controls); defines explicit attribution measures (additive log-ratio and excess-over-1) to partition the observed $R_{\text{obs}} = 3.180$ ratio across hook transmission, catch-bond remodeling, and the intrinsic rotor–stator cycle; audits and sharpens the 2026 allosteric gating model under C34 symmetry and closed-form diffusive Fokker–Planck kinetics; and derives a falsifiable $\text{D}_2\text{O}$ discriminator. Direct experimental verification of the microscopic CW proton-release step, direct evaluation of the embargoed full text of Das et al. (2026) once open, and fixed-$N$ single-stator CW torque–speed measurements remain open.

## Derivation

### 1. Consistent Experimental Anchor and Fixed-Curve 3D Kirchhoff–Stokes Bounds

Throughout this paper we use **one consistent experimental dataset** from Yuan, Fahrner, Turner, & Berg (2010, *PNAS* 107:12846–12849, Fig. 1, RP437-derived locked strains JY32 $\pm$ pWB5 at $23^\circ\text{C}$):
- CCW torque falls $\approx 10\%$ between $0$ and $f_K = 190\text{ Hz}$ ($\tau_K/\tau_0 = 0.90$) and then drops linearly to zero at $f_{0,\text{CCW}} = 285\text{ Hz}$, giving $u_K = f_K/f_{0,\text{CCW}} = 190/285 = 2/3 \approx 0.6667$.
- CW torque decreases linearly from the same stall torque to zero at $f_{0,\text{CW}} = 265\text{ Hz}$, giving $r_0 = 265/285 = 0.929825$, $\tau_{\text{CW}}(190\text{ Hz})/\tau_0 = 1 - 190/265 = 75/265 = 0.283019$, and knee torque ratio $R_{\text{obs}}(190\text{ Hz}) = 0.90 / 0.283019 = \mathbf{3.180}$ ($2.88\text{–}3.41$ over $f_K \in [185, 195]\text{ Hz}$, $\tau_K/\tau_0 \in [0.87, 0.90]$; $R_{\text{eq}} = 2.700$ under equal $f_0 = 285\text{ Hz}$).
- At the CCW knee load $c_K = \tau_K/u_K = 1.350$, the same-bead switching speed ratio is $S_{\text{obs}} = u_K / [1/(c_K + 1/r_0)] = \mathbf{1.617}$ ($1.567$ at equal $f_0$). (The earlier literature values $170\text{ Hz}$ and $300\text{ Hz}$ quoted in Yuan et al.'s Introduction from Berg & Turner 1993 / Chen & Berg 2000 are *not* mixed into our primary dataset; using $u_K = 170/300 = 0.5667$ alone gives an equal-$f_0$ ratio of $2.077$.)

Consider a motor shaft along $\hat{n} = \hat{e}_z$ turning at $\omega_r(t)$ and supplying axial torque $\tau_m(t)$ to the proximal end of an inextensible Kirchhoff rod (hook length $L_h = 55\text{ nm}$, radius $r_h = 10\text{ nm}$) clamped distally at $\mathbf{r}_1$ with tangent $\hat{k}$ ($\hat{k}\cdot\hat{n} = \cos\psi$) to a rigid load $\mathcal{B}$ in Newtonian fluid ($\eta = 10^{-3}\text{ Pa}\cdot\text{s} = 10^{-9}\text{ pN}\cdot\text{s/nm}^2$, $\text{Re} = 0$).

#### 1.1 Exact $SO(3)$ Conservation Identities and Hook Fluid Drag
In any statistically stationary or periodic state with bounded elastic energy and cumulative twist:
1. **No-twist-accumulation:** $\omega_r = \omega_{\text{rev}} + \omega_{\text{sp}}$, $\vec{\omega}_{\mathcal{B}} = \omega_{\text{rev}}\hat{n} + \omega_{\text{sp}}\hat{k}$, $\mathbf{v}_1 = \omega_{\text{rev}}\hat{n}\times\mathbf{r}_1$.
2. **Global axial angular momentum balance:** $\langle\tau_m\rangle = \langle\tau_{\text{drag},n}^{\mathcal{B}}\rangle + \langle\tau_{\text{drag},n}^{\text{hook}}\rangle$. With $\xi_{\text{hook,spin}} = 4\pi\eta r_h^2 L_h = 6.91 \times 10^{-5}\text{ pN}\cdot\text{nm}\cdot\text{s/rad}$ and $\xi_{\text{hook,rev}} \approx 4\pi\eta L_h^3/[3\ln(L_h/r_h)] = 4.09 \times 10^{-4}\text{ pN}\cdot\text{nm}\cdot\text{s/rad}$, at $f_{0,\text{CCW}} = 285\text{ Hz}$ ($\omega = 1791\text{ rad/s}$) the hook's own fluid drag is only **$0.1238\text{ pN}\cdot\text{nm}$** ($0.0083\%$, spinning) and **$0.7321\text{ pN}\cdot\text{nm}$** ($0.0488\%$ of $1500\text{ pN}\cdot\text{nm}$, revolution).
3. **3D steady-state power balance:** Subtracting $P_{\text{out}} = \omega_{\text{rev}}\tau_{\text{drag},n}^{\mathcal{B}} + \omega_{\text{sp}}\tau_{\text{drag},k}^{\mathcal{B}}$ from $P_{\text{in}} = \tau_m(\omega_{\text{rev}} + \omega_{\text{sp}})$ gives (neglecting the $< 0.05\%$ hook fluid term):
   $$\omega_{\text{sp}}\left(\tau_m - \tau_{\text{drag},k}^{\mathcal{B}}\right) = P_{\text{hook,int}} + P_{\text{hook,fluid}} \ge 0. \tag{1}$$

#### 1.2 Fixed-Intrinsic-Curve Bounds (Theorems 1A–1C) and Their Exact Scope
The three bounds below exclude passive-hook mechanisms that treat the motor's intrinsic torque–speed law as **memoryless or independent of hook stiffness**:
- **Theorem 1A (Memoryless linear-motor power bound):** If a direction-symmetric motor obeys a memoryless linear law $\tau_m(t) = \tau_0(1 - \omega_r(t)/\omega_0)$, concavity of $P_m(\omega_r)$ and Jensen's inequality cap steady-state fluid dissipation at $\langle P_{\text{fluid}}^{\mathcal{B}}\rangle \le \frac{1}{4}\tau_0\omega_0 \equiv P_{\max}^{\text{lin}}$ for arbitrary nonlinear buckling or periodic wobbling. At Yuan et al. (2010)'s CCW knee ($u_K = 2/3$, $\tau_K/\tau_0 = 0.90$), $P_{\text{CCW}}(u_K) = 0.6000\,\tau_0\omega_0 = \mathbf{2.400}\,P_{\max}^{\text{lin}}$ ($2.267\text{–}2.453\,P_{\max}^{\text{lin}}$ over $\tau_K/\tau_0 \in [0.85, 0.92]$). Thus no passive hook can amplify a *memoryless linear* motor into the CCW curve.
- **Theorem 1B (Fixed-curve Cardan speed-halving and full-filament control):** For a purely elastic hook ($P_{\text{hook,int}} = 0$) with projected load resistance matrix $\overline{R} = \begin{pmatrix} R_{nn} & R_{nk} \\ R_{nk} & R_{kk} \end{pmatrix}$ (for a spherical bead of radius $a$ at axial offset $\ell$ and perpendicular offset $d$: $R_{kk} = \xi_0 + \xi_t d^2$, $R_{nn} = \xi_0 + \xi_t[\ell^2\sin^2\psi + d^2(1 - \frac{1}{2}\sin^2\psi)]$, $R_{nk} = R_{kk}\cos\psi$), Eq. (1) yields either:
  - *Branch I (locked revolution, $\omega_{\text{sp}} = 0$):* $\omega_{\text{rev}} = \omega_r$, $\tau_{\text{app}} = R_{nn}\omega_r$. For fixed intrinsic $\mathcal{T}(\omega_r)$, Ficoll viscosity sweeps preserve concavity; any geometric shift alters only $R_{nn}$, bounded in Yuan et al. (2010) Fig. 2A to $R_{nn,\text{CW}}/R_{nn,\text{CCW}} \le 1.10$ for $0.356\,\mu\text{m}$ beads ($r_{\text{CW}}/r_{\text{CCW}} = 1.14 \pm 0.13$, opposite in sign to a $2.25\times$ stiffer CW hook straightening toward $\psi \to 0$).
  - *Branch II (Cardan universal-joint rolling, $\omega_{\text{sp}} > 0$):* $\tau_{\text{drag},n} = \tau_{\text{drag},k}$ minimizes Stokes dissipation and enforces
    $$\frac{\omega_{\text{rev}}}{\omega_r} = \frac{R_{kk} - R_{nk}}{R_{nn} + R_{kk} - 2R_{nk}} \le \frac{1}{2} \qquad (R_{nn} \ge R_{kk} > R_{nk}). \tag{2}$$
    For Yuan et al.'s $0.356\,\mu\text{m}$ bead ($a = 178\text{ nm}$), $\omega_{\text{rev}}/\omega_r = 0.0826\text{–}0.2765$ across $d \in [0, 178]\text{ nm}$, $\ell \in [200, 500]\text{ nm}$, $\psi \in [45^\circ, 90^\circ]$, capping observable revolution at $23.5\text{–}78.8\text{ Hz}$ (strictly $\le 142.5\text{ Hz}$, contradicting $f_{0,\text{CW}} = 265\text{ Hz}$).
  - *Full-length fluorescent filament control:* For a normal helical filament ($L = 5\,\mu\text{m}$, pitch $2.3\,\mu\text{m}$, $R_{\text{hel}} = 200\text{ nm}$, $r_f = 10\text{ nm}$), resistive-force theory yields $R_{nn}/R_{kk} = 14.9\text{–}104.7$ ($\psi = 15^\circ\text{–}45^\circ$) and $\omega_{\text{rev}}/\omega_r = 0.00244\text{–}0.00281$ (pure spinning in *both* directions). Yuan et al. (2010) Fig. 2A observed fixed filament alignment during reversals yet the same CW/CCW speed asymmetry as beads, directly contradicting a bent-to-straight ($\psi \approx 85^\circ \to 0.7^\circ$) geometric switch.
- **Theorem 1C (Monotone internal hook dissipation bound):** Matching the equal-$f_0$ knee deficit $\Delta\tau(2/3) = 0.90 - 1/3 = 0.5667$ via passive internal hook friction $\tau_{\text{loss}}(u) \ge 0$ forces CW zero-torque speed $u_{0,\text{visc}} \le \mathbf{0.761}$ ($216.8\text{ Hz}$) for linear viscous friction and strictly $u_{0,\text{mono}} \le \mathbf{0.790}$ ($225.2\text{ Hz}$) for *any* nondecreasing $\tau_{\text{loss}}(u)$ ($0.787\text{–}0.794$ for $\tau_K \in [0.87, 0.92]$), contradicting $r_0 = 0.930$ (which would require friction to *drop* by $3.26\times$ above $f_K$). Moreover, from Zhang et al. (2023)'s bending stiffnesses ($\kappa_{h,\text{CCW}} = 3036.4\text{ pN}\cdot\text{nm/rad}$, $\kappa_{h,\text{CW}} = 6818.2\text{ pN}\cdot\text{nm/rad}$), stored bending energy $U_{\text{bend}} = M_b^2/(2\kappa_h)$ at $M_b = 1000\text{ pN}\cdot\text{nm}$ is $2.25\times$ *smaller* in CW ($73.3\text{ pN}\cdot\text{nm} = 4.89\%$ vs. $164.7\text{ pN}\cdot\text{nm}$ in CCW; even at $\pm 1\sigma$, $91.7 < 133.5\text{ pN}\cdot\text{nm}$).

**Critical scope boundary:** Theorems 1A–1C do **not** rule out the mechanism described in the abstract of Das, Xing, Sharma, & Ge (2026) and implemented in Das & Ge (2021, `arXiv:2109.01813`), in which a motor's **intrinsic** CCW plateau itself arises from elastic timescale separation between rotor stepping and load response (Xing, Bai, Berry, & Oster, 2006). We test that mechanism directly in Section 2.

---

### 2. Direct Quantitative Test of the Timescale-Separation Hook-Switch Mechanism

#### 2.1 Exact Finite-Stiffness Solution of a Calibrated Timescale-Separation Motor
Consider a mechanochemical motor whose cycle consists of (i) a downhill **power stroke** of angular step $\Delta\theta = 2\pi/N_{\text{step}}$ driven by constant active torque $\tau_0$ against small internal rotor drag $\xi_r$, followed by (ii) a **waiting phase** of mean duration $t_w = 1/k_w$ during which the rotor is held in a potential well at the step end while the external load $\xi_b$ is coupled to the rotor through a linear hook spring $\kappa$:
$$\xi_r \dot{\theta}_r = \tau_0 - \kappa(\theta_r - \theta_b) \quad (\text{power stroke}), \qquad \theta_r = \text{const} \quad (\text{waiting well}), \qquad \xi_b \dot{\theta}_b = \kappa(\theta_r - \theta_b). \tag{3}$$
Let $x(t) \equiv \theta_r(t) - \theta_b(t)$ be hook twist, with relaxation time $\tau_{\text{rel}} = \xi_b/\kappa$ during waiting and $\tau_f = \xi_r\xi_b/[\kappa(\xi_r + \xi_b)]$ during the power stroke.
- During a waiting phase of duration $t_w$, twist decays from $x_{\max}$ to $x_{\min} = x_{\max}e^{-\kappa t_w/\xi_b}$, so the bead continues to advance by $\Delta x \equiv x_{\max} - x_{\min} = x_{\max}(1 - e^{-\kappa t_w/\xi_b})$.
- During the power stroke of duration $t_m$, summing the rotor and bead equations yields the exact momentum balance $\tau_0 t_m = \xi_r\Delta\theta + \xi_b(\Delta\theta - \Delta x) = (\xi_r + \xi_b)\Delta\theta - \xi_b\Delta x$.
- Dividing by $\tau_0$, adding $t_w$, and using $\omega = \Delta\theta/(t_m + t_w)$, $\tau = \xi_b\omega$, and $1/\omega_0 = \xi_r/\tau_0 + t_w/\Delta\theta$ gives the **exact closed-form finite-stiffness torque–speed identity**:
  $$\frac{\tau}{\tau_0} = \frac{1 - \omega/\omega_0}{1 - \Delta x/\Delta\theta}, \qquad \varepsilon \equiv \frac{\xi_r k_w \Delta\theta}{\tau_0} = \frac{\xi_r\omega_0}{\tau_0 - \xi_r\omega_0}. \tag{4}$$
  Closing the periodic orbit $x(t_m) = x_{\text{eq}} + (x_{\min} - x_{\text{eq}})e^{-t_m/\tau_f} = x_{\max}$ (with $x_{\text{eq}} = \frac{\tau_0}{\kappa}\frac{\xi_b}{\xi_r + \xi_b}$) reduces Eq. (4) to a single scalar root for $x_{\max}$ at any finite $\kappa$.

Eq. (4) immediately proves **both** the validity in principle of the timescale-separation switch **and** its exact quantitative control parameter:
1. **Soft-hook limit ($\kappa \to 0$):** The bead moves at steady speed during waiting ($\Delta x = \omega t_w \implies \Delta x/\Delta\theta = u/(1 + \varepsilon)$), yielding a **concave plateau-and-knee curve** $y_{\text{soft}}(u) = 1 - \frac{\varepsilon u}{1 + \varepsilon - u}$. At $\varepsilon = 0.05$ and $f_0 = 285\text{ Hz}$, this reproduces Yuan et al. (2010)'s CCW curve: $y_{\text{soft}}(190\text{ Hz}) = 0.913$, $P_{\max} = 0.674$.
2. **Rigid-hook limit ($\kappa \to \infty$):** The hook stores zero twist ($x_{\max} \le \tau_0/\kappa \to 0 \implies \Delta x = 0$), yielding an **exact linear curve** $y_{\text{rigid}}(u) = 1 - u$ ($y_{\text{rigid}}(190\text{ Hz}) = 0.333$, $P_{\max} = 0.250$) with **identical stall torque $\tau_0$ and identical zero-load speed $\omega_0$**.
3. **Universal stiffness crossover parameter $\Lambda$:** Because $\Delta x \le x_{\max} \le \tau_0/\kappa$, the waiting-phase advance is bounded by $\Delta x/\Delta\theta \le 1/\Lambda$, where
   $$\Lambda \equiv \frac{\kappa\,\Delta\theta}{\tau_0}. \tag{5}$$
   Maintaining a CCW plateau ($y(190\text{ Hz}) \ge 0.85\text{–}0.90$) requires $\Lambda_{\text{CCW}} \lesssim 0.25\text{–}0.40$, whereas collapsing the plateau into a nearly linear CW curve ($y(190\text{ Hz}) \le 0.38$, $P_{\max} \le 0.28$) requires $\Lambda_{\text{CW}} \gtrsim 8\text{–}20$: a stiffness jump of **at least $\sim 30\text{–}100\times$**.

#### 2.2 Quantitative Evaluation Across Measured *E. coli* Stiffnesses and Full Brownian Langevin Tests
In `verify.py` (Section 2), we evaluate Eq. (4) deterministically, with **stochastic Markov waiting times** ($t_w \sim \text{Exp}(k_w)$ via exact event-driven integration), and with **full Brownian Langevin dynamics** ($k_B T = 4.11\text{ pN}\cdot\text{nm}$, using exact decoupled center-of-drag / Ornstein–Uhlenbeck transition kernels valid for arbitrary $\kappa \in (0, \infty]$ with first-half/second-half stationarity verified to $< 4\%$) across five loads ($\xi_b \in \{0.005, 0.35, 0.65, 1.13, 2.50\}\text{ pN}\cdot\text{nm}\cdot\text{s/rad}$) and six stiffnesses:

| Coupling stiffness $\kappa$ ($\text{pN}\cdot\text{nm/rad}$) | Physical origin | $\Lambda$ ($N=26$, $\tau_0=1500$) | Det. $y(190\text{ Hz})$ | Stoch. wait $y(190\text{ Hz})$ | Brownian Motor A $y(190\text{ Hz})$ | Brownian Motor B (intrinsic) $y(190\text{ Hz})$ |
|---:|---|---:|---:|---:|---:|---:|
| $400.0$ | Measured torsional $k_{\phi,\text{CCW}}$ (Block 1989; Nord 2022) | $0.064$ | $0.9112$ | $0.8799$ | $0.899$ ($f_0=287.8\text{ Hz}$) | $0.872$ ($f_0=286.3\text{ Hz}$) |
| $898.2$ | $2.246\times$ CW-stiffened torsional $k_{\phi,\text{CW}}$ | $0.145$ | $0.9046$ | $0.8521$ | $0.873$ ($-2.9\%$) | $0.849$ ($-2.6\%$) |
| $3036.4$ | Measured bending $\kappa_{h,\text{CCW}}$ (Zhang 2023) | $0.489$ | $0.8449$ | $0.7499$ | $0.771$ | $0.843$ |
| $6818.2$ | Measured bending $\kappa_{h,\text{CW}}$ (Zhang 2023) | $1.098$ | $0.7237$ | $0.6130$ | $0.659$ ($-14.5\%$) | $0.845$ ($+0.2\%$) |
| $272{,}082$ | Das & Ge (2021) CW $\kappa_{\text{sp}} = 3310\,k_B T/0.05$ | $43.83$ | $0.3404$ | $0.3471$ | $0.353$ (linear!) | — |
| $\infty$ | Rigid hook limit | $\infty$ | $0.3333$ | $0.3333$ | $0.327$ | $0.837$ ($-4.1\%$ vs. $400$) |

Four quantitative findings emerge directly from this table and `verify.py`:
1. **Why Das & Ge (2021) reproduced both curves—and why it conflicts with direct hook elasticity measurements:** In `arXiv:2109.01813`, CCW used $\kappa_{h,\text{CCW}} = 100\,k_B T = 411\text{ pN}\cdot\text{nm/rad}$ ($\psi \approx 85^\circ$), while CW used $\kappa_{h,\text{CW}} = 3310\,k_B T = 13{,}604\text{ pN}\cdot\text{nm/rad}$ ($33.1\times$ stiffer) at $\psi = 0.7^\circ$ multiplied by $1/\lambda = 20$ ($\kappa_{\text{sp}} = \kappa_h/0.05 = 272{,}082\text{ pN}\cdot\text{nm/rad}$, citing Flynn & Ma 2004's computational $EI/GJ = 0.0512$): a **$662\times$ stiffness jump** ($\Lambda = 0.066 \to 43.83$; evaluated in `verify.py` from our $400.0\text{ pN}\cdot\text{nm/rad}$ CCW reference, $\Lambda = 0.064 \to 43.83$), which indeed converts our calibrated CCW plateau into a linear CW curve ($y(190\text{ Hz}) = 0.899 \to 0.353$, ratio $2.55\times$ Brownian / $2.68\times$ deterministic). However, direct *in vivo* measurements show the opposite ordering: torsional stiffness $k_\phi = GJ/L_h \approx 400\text{ pN}\cdot\text{nm/rad}$ (Block et al., 1989; Nord et al., 2022) is **$7.59\times$ softer** than Zhang et al. (2023)'s CCW bending stiffness $\kappa_{h,\text{CCW}} = EI_{\text{CCW}}/L_h = 3036.4\text{ pN}\cdot\text{nm/rad}$ (a **$148\times$ discrepancy** against Flynn & Ma's $EI/GJ = 0.0512$), and the measured CW/CCW bending-stiffness ratio is only **$2.246\times$** ($3.75/1.67$).
2. **Insufficiency at measured $2.25\times$ stiffening:** At $k_\phi = 400 \to 898.2\text{ pN}\cdot\text{nm/rad}$, the calibrated Motor A shifts $y(190\text{ Hz})$ by only **$-0.73\%$** (deterministic), **$-2.5\%$ to $-3.2\%$** (stochastic waiting, $N_{\text{step}} = 34\text{–}26$), and **$-2.9\%$** (full Brownian Langevin, ratio $1.030\times$ vs. observed $3.180\times$). Even applying Zhang et al. (2023)'s bending stiffnesses directly as the coupling spring ($3036.4 \to 6818.2\text{ pN}\cdot\text{nm/rad}$) gives only a $1.170\times$ ratio in Brownian Langevin ($1.183\text{–}1.223\times$ stochastic waiting) while already degrading CCW ($0.75\text{–}0.77 < 0.90$) and leaving CW strongly concave ($0.61\text{–}0.66$ vs. observed $0.283$).
3. **Single-stator ($N_s = 1$) vs. full-motor ($N_s = 10$) $\Lambda \propto 1/N_s$ contradiction and CCW dynamic strain-stiffening:** Because $\tau_0 = N_s\tau_1$, decreasing $N_s$ from $10 \to 1$ raises $\Lambda$ by $10\times$. Already at $\kappa = 3036.4\text{ pN}\cdot\text{nm/rad}$, a single-stator Motor A has $\Lambda = 4.89$ ($N=26$) or $3.74$ ($N=34$), collapsing its **CCW** curve to nearly linear ($y(190\text{ Hz}) = 0.403\text{–}0.423$, $P_{\max} = 0.302\text{–}0.316$), directly contradicting Lo et al. (2013)'s observation that all 25 single-stator torque–speed curves retain the same concave-down plateau-and-knee shape as full wild-type motors. Conversely, Nord et al. (2022) directly measured $10\text{–}20\times$ dynamic bending stiffening in **CCW** motors up to $EI \sim 10^{-24}\text{ N}\cdot\text{m}^2$ ($\kappa_h \sim 1.7 \times 10^4\text{ pN}\cdot\text{nm/rad}$, exceeding Zhang et al.'s CW $3.75 \times 10^{-25}\text{ N}\cdot\text{m}^2$) while CCW retains its high-torque plateau.
4. **Intrinsic contact-gated motor control (Motor Class B):** Coupling a calibrated Erlang-2 intrinsic contact-gated motor (torque-free waiting, `arXiv:2604.00470` architecture, $f_0 \approx 286\text{ Hz}$, $y(190\text{ Hz}) = 0.872$ at $k_\phi = 400$) to the hook spring across $400 \to 898.2 \to 3036.4 \to 6818.2 \to \infty\text{ pN}\cdot\text{nm/rad}$ shifts $y(190\text{ Hz})$ by only $-2.6\%$, $+0.2\%$, and $-4.1\%$ to $\infty$, preserving the CCW plateau at every stiffness.

---

### 3. Defined Attribution Measures and Catch-Bond Stator-Remodeling Decomposition

Wadhwa, Tu, & Berg (2021) established that stator recruitment obeys a **direction-independent** catch-bond law $N_{\text{ss}}(y_1) = N_{\max}/[1 + K_0 e^{-a_{\text{cb}} y_1}]$ with $N_{\max} = 11$ and empirical *E. coli* occupancies $N_{\text{ss}}(0) \in [1.0, 2.0]$ near zero load to $N_{\text{ss}}(1) \in [9.5, 10.5]$ near stall (Nord et al., 2017; Wadhwa et al., 2019, 2021).

Because observed apparent torque at fixed speed factorizes **multiplicatively** into intrinsic single-stator torque, stator occupancy, and geometric/hook factors,
$$R_{\text{obs}} \equiv \frac{\tau_{\text{app,CCW}}(f_K)}{\tau_{\text{app,CW}}(f_K)} = R_{\text{int}} \cdot R_{\text{cb}} \cdot R_{\text{geom}} = 3.1800, \qquad R_{\text{int}} = \frac{y_{1,\text{CCW}}}{y_{1,\text{CW}}}, \quad R_{\text{cb}} = \frac{N_{\text{ss}}(y_{1,\text{CCW}})}{N_{\text{ss}}(y_{1,\text{CW}})}, \tag{6}$$
we define two explicit, well-posed attribution measures and derive every percentage directly from `verify.py`:
1. **Primary measure — Exact additive log-ratio share:**
   $$w_i^{(\ln)} \equiv \frac{\ln R_i}{\ln R_{\text{obs}}}, \qquad \sum_i w_i^{(\ln)} = 1 \qquad (\ln R_{\text{obs}} = 1.1569). \tag{7}$$
   This measure is strictly additive and order-independent for multiplicative factors.
2. **Secondary measure — Linear excess-over-1 partition (at $R_{\text{geom}} = 1$):**
   $$R_{\text{obs}} - 1 = \underbrace{(R_{\text{int}} - 1)}_{\text{intrinsic solo}} + \underbrace{(R_{\text{cb}} - 1)}_{\text{remodeling solo}} + \underbrace{(R_{\text{int}} - 1)(R_{\text{cb}} - 1)}_{\text{multiplicative cross-term}}, \tag{8}$$
   where $(R_{\text{obs}} - R_{\text{int}})/(R_{\text{obs}} - 1)$ is the marginal excess reduction upon removing remodeling (equal to the solo remodeling term plus the cross-term).

Evaluating Eqs. (6)–(8) across the full empirical occupancy bracket $N_{\text{ss}}(0) \in [1.0, 2.0]$, $N_{\text{ss}}(1) \in [9.5, 10.5]$ gives:

| Assay regime & parameters | $R_{\text{int}}$ | $R_{\text{cb}}$ | $R_{\text{geom}}$ | Log-ratio shares $w_{\text{int}}^{(\ln)} / w_{\text{cb}}^{(\ln)} / w_{\text{geom}}^{(\ln)}$ | Excess $(R-1)$ shares: int solo / cb marg (solo + cross) |
|---|---:|---:|---:|---|---|
| **Frozen-$N$ switching** (Yuan Fig. 2A, gold beads & fixed filaments) | — | $1.000$ | $1.00$ | $w_{\text{cb}}^{(\ln)} = \mathbf{0\%}$, $w_{\text{geom}}^{(\ln)} = \mathbf{0\%}$ (of $\ln S_{\text{obs}}$) | $0\%$ remodeling, $0\%$ orbit drag |
| **Frozen-$N$ switching** (Fig. 2A, $0.356\,\mu\text{m}$ bead max orbit bound) | — | $1.000$ | $\le 1.10$ | $w_{\text{cb}}^{(\ln)} = \mathbf{0\%}$, $w_{\text{geom}}^{(\ln)} \le \mathbf{19.8\%}$ of $\ln S_{\text{obs}}$ ($S_{\text{obs}} = 1.617$) | — |
| **Steady-state Fig. 1** ($R_{\text{geom}} = 1.00$, $N_0 = 1.0, N_{\text{st}} = 10.0$) | $1.837$ | $1.731$ | $1.00$ | **$52.6\%$ / $47.4\%$ / $0\%$** | $38.4\%$ / $61.6\%$ ($33.5\% + 28.1\%$) |
| **Steady-state Fig. 1** ($R_{\text{geom}} = 1.00$, $N_0 = 1.5, N_{\text{st}} = 10.0$) | $1.935$ | $1.644$ | $1.00$ | **$57.0\%$ / $43.0\%$ / $0\%$** | $42.9\%$ / $57.1\%$ ($29.5\% + 27.6\%$) |
| **Steady-state Fig. 1** ($R_{\text{geom}} = 1.00$, $N_0 = 2.0, N_{\text{st}} = 9.5$) | $1.977$ | $1.609$ | $1.00$ | **$58.9\%$ / $41.1\%$ / $0\%$** | $44.8\%$ / $55.2\%$ ($27.9\% + 27.3\%$) |
| **Steady-state Fig. 1** ($R_{\text{geom}} = 1.00$, $N_0 = 2.0, N_{\text{st}} = 10.5$) | $2.102$ | $1.513$ | $1.00$ | **$64.2\%$ / $35.8\%$ / $0\%$** | $50.6\%$ / $49.4\%$ ($23.5\% + 25.9\%$) |
| **Steady-state Fig. 1** ($R_{\text{geom}} = 1.10$ max bead bias, full bracket) | $1.757\text{–}1.991$ | $1.452\text{–}1.645$ | $1.10$ | **$48.7\text{–}59.5\%$ / $32.2\text{–}43.1\%$ / $8.2\%$** | — |

Relative to $\ln R_{\text{obs}} = 1.1569$, hook contributions alone correspond to $w_{\text{geom}}^{(\ln)} \le 8.2\%$ ($0\%$ for filaments and gold beads) and timescale-separation torsional stiffening ($400 \to 898.2\text{ pN}\cdot\text{nm/rad}$) to $w_{\text{hook,tors}}^{(\ln)} = 0.6\%$ (deterministic) to $2.6\%$ (Brownian; direct bending $3036.4 \to 6818.2$ gives $13.5\%$ while failing to maintain the CCW plateau). Furthermore, because Yuan et al. (2010) measured each Fig. 1 Ficoll step for only $30\text{ s}$ (comparable to the $\sim 30\text{–}100\text{ s}$ stator-remodeling time) and their frozen-$N$ wild-type switching data (Fig. 2A) agree directly with the Fig. 1 magenta curve (whereas full steady-state inversion shifts the predicted frozen-$N$ knee speed ratio from $1.617$ down to $1.410\text{–}1.477$, i.e., $-8.7\%$ to $-12.8\%$), full steady-state remodeling ($w_{\text{cb}}^{(\ln)} = 35.8\text{–}47.4\%$) represents an **upper bracket** on remodeling in Fig. 1. Crucially, because $N_{\text{ss}}(y_1)$ is direction-independent ($R_{\text{int}} = 1 \implies R_{\text{cb}} = 1$), catch-bond remodeling can never initiate asymmetry; the intrinsic rotor–stator cycle is the sole primary initiator and accounts for **$52.6\text{–}64.2\%$** of $\ln R_{\text{obs}}$ even at full steady-state equilibration ($48.7\text{–}59.5\%$ with $R_{\text{geom}} = 1.10$) and **$80.2\text{–}100\%$** of $\ln S_{\text{obs}}$ in frozen-$N$ switching assays.

---

### 4. Structural C34 Audit and Closed-Form Diffusive Theory of Allosteric Ion Gating

#### 4.1 C34 vs. C26 Gear-Ratio Audit and C-Ring Contraction Test
Zhu, Hu, Tu, & Cao (2026, `arXiv:2604.00470`) model the $\text{MotA}_5\text{MotB}_2$–FliG interface as a cogwheel with gear ratio $\alpha$, engagement fraction
$$\gamma \equiv \frac{\langle\omega_r\rangle}{\alpha\langle\omega_s\rangle} \approx \frac{1 - e^{-\Delta h/k_B T}}{1 + \frac{\alpha^2 \xi_r}{\xi_s}e^{-\Delta h/k_B T}}, \qquad \langle\tau_r\rangle = \frac{\langle V_s'\rangle}{\alpha} - \frac{\xi_s}{\alpha^2}\langle\omega_r\rangle. \tag{9}$$
Using $\alpha_{26} = 5/26$ ($1/\alpha_{26} = 5.20$) against Hosu, Vrabioiu, & Samuel (2025, *PNAS* 122(49):e2515291122, full text `PMC12704724`: MotA$_5$ fluorescence oscillation $14.44 \pm 1.07$, yielding $\langle\omega_s\rangle/\langle\omega_r\rangle = 14.44/2 - 1 = 6.22 \pm 0.54$, mean $\pm$ SD from CI fit to $n = 36$ motors; rounded to $6.2 \pm 0.5$ in `arXiv:2604.00470`), they obtained $\gamma_{26} = 5.20/6.2 = 0.8387$ ($0.8360$ at $6.22$) and $h_r \approx 15.4 \pm 0.5\,k_B T$. Updating to cryo-EM C34 FliG stoichiometry (Johnson et al., 2024; Hosu et al., 2025) sets $\alpha_{34} = 5/34$ ($1/\alpha_{34} = 6.80$):
- The raw ratio $6.80/6.22 = 1.0932$ (physically capped at $\gamma_{34} \le 1$) places zero slip ($r = 6.80$) just **$+1.07\,\text{SD}$** above $6.22$ ($+1.20\,\text{SD}$ above Zhu et al.'s rounded $6.2 \pm 0.5$), strengthening tight engagement: at $+2\,\text{SD}$ ($r = 7.30$), $\gamma_{34} \ge 0.9315$, shifting $\Delta h$ by **$+0.44\,k_B T$** after the $\ln[(\alpha_{34}/\alpha_{26})^2] = -0.5365\,k_B T$ drag-ratio factor (and $-0.29\,k_B T$ at $+3\,\text{SD}$, $r = 7.84$).
- Johnson et al. (2024) measured a $4.3\%$ CW upper C-ring contraction ($D_{\text{CCW}} = 466\text{ Å} \to D_{\text{CW}} = 446\text{ Å}$, $D_{\text{CW}}/D_{\text{CCW}} = 0.9571$). Continuous friction-wheel coupling ($\alpha \propto R_s/R_r$) would predict $f_{0,\text{CW}}/f_{0,\text{CCW}} = 466/446 = 1.0448 > 1$ (opposite in sign to $r_0 = 0.9298$), confirming topological tooth-count meshing ($\alpha = 5/34$).

#### 4.2 Tight-Engagement Effective Dissipative Time and Failure of Single-Channel Uniform Gating
For any tight-engagement cycle obeying Eq. (9) with active torque $\tau_+$, free traversal time $t_f = \xi_s\Delta\theta_s/\tau_+$, and torque-free waiting time $t_{\text{wait}}(\omega_r)$ per step $\Delta\theta_r = \alpha\Delta\theta_s$:
$$\frac{\langle\tau_r\rangle}{\tau_{\text{stall}}} = 1 - \frac{\omega_r}{\alpha\Delta\theta_s}\left(t_f + t_{\text{wait}}(\omega_r)\right) \quad \Longleftrightarrow \quad t_{\text{eff}}(\omega_r) \equiv \frac{\alpha\Delta\theta_s}{\omega_r}\left(1 - \frac{\tau(\omega_r)}{\tau_{\text{stall}}}\right) = t_f + t_{\text{wait}}(\omega_r). \tag{10}$$
In Yuan et al. (2010), the CCW plateau slope directly pins $\phi_m \equiv t_f/T_{0,\text{CCW}} = (1 - 0.90)/(2/3) = \mathbf{0.150}$ (so $t_{\text{eff}}^{\text{CCW}}$ rises $\sim 6.7\times$ from stall to zero load), whereas $t_{\text{eff}}^{\text{CW}}(\omega) \approx T_{0,\text{CW}} = 1.075\,T_{0,\text{CCW}}$ remains constant down to stall. A *single* uniform gating rate ($g_w = g = k_g t_f$) gives $T_{\text{cyc}}(s)/t_f = s + g^{-1}e^{-gs}$: lowering $g$ from $5.0 \to 0.05$ makes the curve *more concave* ($y(2/3): 0.3342 \to 0.7663$; $P_{\max}: 0.2503 \to 0.5122$) while crashing $\omega_0/\omega_{\text{free}}$ by $20\times$ ($0.9987 \to 0.0499$), opposite to CW linearity at $r_0 = 0.930$.

#### 4.3 Closed-Form Two-Channel Diffusive Fokker–Planck Solution and Monotonicity–Pareto Ceiling at $u_K = 2/3$
In the two-channel $\text{MotB1}/\text{MotB2}$ architecture of `arXiv:2604.00470`—an active power-stroke state on dimensionless coordinate $\theta \in [0, 1]$ with drift $v = 1/s$ and diffusion $D = 1/(\text{Pe}_f s)$ ($\text{Pe}_f = \tau_1\Delta\theta_r/k_B T \in [6.74, 11.7]$ for $\tau_1 = 150\text{ pN}\cdot\text{nm}$, $N_{\text{step}} = 34\text{–}26$, up to $\sim 2e\,\text{PMF}$), partitioned into pre-gated ($A_0$) and post-gated ($A_1$) sub-densities coupled by contact-gated rate $g_2$ ($A_0 \xrightarrow{g_2} A_1$), with trajectories reaching $\theta = 1$ in $A_0$ entering torque-free waiting state $W$ (exit rate $g_1$)—solving $D P_0'' - v P_0' - g_2 P_0 = 0$ with $P_0(1) = 0$ gives characteristic roots $r_{1,2} = \frac{1}{2}\text{Pe}_f(1 \pm \Delta)$, $\Delta = \sqrt{1 + 4g_2 s/\text{Pe}_f}$, mean active time $t_A = s\beta(\text{Pe}_f)$ ($\beta(\text{Pe}_f) = 1 - (1 - e^{-\text{Pe}_f})/\text{Pe}_f$), and the closed-form diffusive end-stop survival probability
$$S(s; g_2, \text{Pe}_f) \equiv \frac{J_0(1)}{J_{\text{tot}}} = \frac{2\Delta\,\exp\!\left(-\frac{2 g_2 s}{1 + \Delta}\right)}{(\Delta + 1) + (\Delta - 1)e^{-\text{Pe}_f \Delta}}. \tag{11}$$
Thus $T(s) = s\beta(\text{Pe}_f) + g_1^{-1}S(s; g_2, \text{Pe}_f)$, $\omega(s)/\omega_{\text{free}} = 1/T(s)$, and $y(s) = (s - 1)\beta(\text{Pe}_f)/T(s)$.
- **CW ($g_2 = 0$):** $S \equiv 1$, yielding $y_{\text{CW}}(u) = 1 - u$ identically for all $\text{Pe}_f$ and $g_1$, with identical stall torque.
- **High-Péclet profile invariance ($\text{Pe}_f \to \infty$):** For *any* nonnegative spatial gating profile $g_2(\theta)$ on $[0, 1]$, $S(s) = e^{-\bar{g}_2 s}$ depends solely on $\bar{g}_2 = \int_0^1 g_2(\theta)\,d\theta$.
- **Sharp monotonicity–Pareto ceiling at $r_0 = 265/285$ and Yuan et al.'s consistent knee $u_K = 190/285 = 2/3$:** Eliminating $g_1$ via $r_0 = T_{\text{CCW}}(1)/T_{\text{CW}}(1)$ and enforcing global monotonicity ($dT/ds \ge 0\;\forall s \ge 1$, preventing load-assisted speed-up near zero load) pins the Pareto supremum at $\bar{g}_2^* = 0.07823$, $g_1^* = 0.07235$ ($\text{Pe}_f \to \infty$):
  $$y_{\text{CCW}}(2/3) \le \mathbf{0.7751}, \qquad \frac{P_{\max}^{\text{CCW}}}{\tau_{\text{stall}}\omega_{0,\text{CCW}}} \le \mathbf{0.5196}, \qquad \int_0^1 y_{\text{CCW}}(u)\,du \le \mathbf{0.8002} \quad (\text{Pe}_f \to \infty),$$
  tightening to **$y_{\text{CCW}}(2/3) \le 0.7354\text{–}0.7485$** and $P_{\max}^{\text{CCW}} \le 0.4913\text{–}0.5006$ at physiological $\text{Pe}_f = 6.74\text{–}11.70$—a shortfall of $0.125\text{–}0.165$ below Yuan et al. (2010)'s measured $y_{\text{CCW}}(2/3) = 0.90$! Moreover, a $+8.6\%$ excursion above $\bar{g}_2^*$ ($0.07823 \to 0.0850$) collapses $y_{\text{CCW}}(2/3)$ to $0.5441$ ($P_{\max} = 0.3793$). Overcoming both the single-step ceiling and fine-tuning requires multi-step sequential gating (Erlang-2: $\lambda^* = 0.4740, g_1^* = 0.1744 \implies y_{\text{CCW}}(2/3) = \mathbf{0.8478}$, $P_{\max} = \mathbf{0.6026}$) or modest torque-modulated contact gating ($g_2(y) = g_{2,0}e^{cy}$ with $c = 1.0, g_1 = 0.12, g_{2,0} = 0.0819$: strictly monotonic, $y_{\text{CCW}}(2/3) = \mathbf{0.8638}$, $P_{\max} = \mathbf{0.6044}$)—and steady-state catch-bond amplification (Section 3) can further raise the apparent Fig. 1 knee torque from $y_{1,\text{CCW}} \approx 0.85\text{–}0.86$ toward $0.90$ while simultaneously amplifying the CCW/CW ratio.

---

### 5. Falsifiable Experimental Discriminator: Mid-Speed $\text{D}_2\text{O}$ Solvent-Isotope Asymmetry

From Yuan & Berg (2010, *Biophys. J.* 98:2121–2126), zero-load CCW speed slows in $\text{D}_2\text{O}$ by $T_0(\text{D}_2\text{O})/T_0(\text{H}_2\text{O}) = 1.53 \pm 0.14$, while water viscosity scales by $\eta_{\text{D}_2\text{O}}/\eta_{\text{H}_2\text{O}} = 1.23$ at $23^\circ\text{C}$. Decomposing $T_0(\text{D}_2\text{O})/T_0(\text{H}_2\text{O}) = \phi_m(\eta_D/\eta_H) + (1 - \phi_m)\,\text{KIE}$ across $\phi_m \in [0.0726, 0.18]$ (including Yuan et al.'s Fig. 1 slope $\phi_m = 0.150$) pins $\text{KIE} \in [1.553, 1.596]$ ($1.583$ at $\phi_m = 0.150$). By Eq. (10) (under tight engagement and equal zero-load proton-transfer KIE in CCW and CW):
- At **fixed intermediate speed $\omega = 0.50\,\omega_0(\text{H}_2\text{O})$**: on the CCW plateau ($t_{\text{wait}} \approx 0$, $t_{\text{eff}} \approx t_f \propto \eta$), $\tau_{\text{CCW}}$ drops by only **$0.87\text{–}2.27\%$** ($1.86\%$ at $\phi_m = 0.150$); in CW ($t_{\text{eff}} \approx T_0$ at all speeds), $y_{\text{CW}}$ drops by **$53.0\%$** at $0.50\,\omega_{0,\text{CW}}(\text{H}_2\text{O})$ ($39.0\text{–}67.0\%$ across $\pm 1\sigma$; $23.3\text{–}61.2\times$ larger than CCW) and by **$61.7\%$** at $0.50\,\omega_{0,\text{CCW}}(\text{H}_2\text{O})$ ($45.4\text{–}77.9\%$ across $\pm 1\sigma$).
- At **fixed CCW knee bead load** ($u_K = 2/3$, $f_b^{\text{H}} = (1 - \phi_m u_K)/u_K$, rescaled by $1.23$ in $\text{D}_2\text{O}$): CCW slows by **$1.230\times$**, whereas CW slows by **$1.359\text{–}1.365\times$** ($1.363\times$ at $\phi_m = 0.150$; $1.301\text{–}1.425\times$ across $\pm 1\sigma$).
Under a purely mechanical hook-stiffness switch without proton-transfer rate limitation in the CW mid-speed regime, $\text{D}_2\text{O}$ acts solely through the $1.23\times$ solvent viscosity rescaling, predicting $< 3\%$ torque shift at fixed speed and equal $1.23\times$ bead slowdown in both directions.

## Verification

The standalone script `verify.py` (Python 3, `numpy` and `scipy` only, deterministic seed `2026`, offline, runtime `90.14 s`, exit code `0`) checks and asserts every numerical value reported above:
1. Consistent Yuan et al. (2010) Fig. 1 RP437 dataset ($u_K = 190/285 = 2/3$, $r_0 = 265/285$, $R_{\text{obs}} = 3.180$, $R_{\text{eq}} = 2.700$), hook fluid drag ($< 0.05\%$ at $285\text{ Hz}$), and fixed-curve Theorems 1A–1C (including variational verification of Branch II speed-halving and full-filament RFT $\omega_{\text{rev}}/\omega_r < 0.003$).
2. Direct test of the timescale-separation hook mechanism on calibrated plateau-and-knee motors ($f_0 = 285\text{ Hz}$, $y(190\text{ Hz}) \approx 0.90$ at $k_\phi = 400\text{ pN}\cdot\text{nm/rad}$): exact deterministic Eq. (4) sweep ($N_s = 10$ and $N_s = 1$), stochastic Markov-waiting event-driven sweep ($N_{\text{step}} = 26, 34$; $N_s = 10, 1$), and exact OU-integrated full Brownian Langevin sweeps (stationarity verified to $< 4\%$) for both Motor Class A (timescale-separation) and Motor Class B (intrinsic Erlang-2 contact-gated).
3. Defined attribution measures (exact additive log-ratio share $w_i^{(\ln)}$ and linear excess-over-1 partition with solo and cross-terms) across the full catch-bond occupancy bracket $N_{\text{ss}}(0) \in [1.0, 2.0]$, $N_{\text{ss}}(1) \in [9.5, 10.5]$ and $R_{\text{geom}} \in \{1.00, 1.10\}$, plus frozen-$N$ Fig. 2A switching.
4. C34 structural audit against Hosu et al. (2025)'s exact $6.22 \pm 0.54$ SD ($n = 36$) and Johnson et al. (2024); Scharfetter–Gummel finite-volume PDE cross-check of Eq. (11) across $N = 200, 400, 800, 1600$ (relative error $5.935 \times 10^{-7}$, grid-doubling ratio $4.000$); monotonicity–Pareto ceiling evaluated at $u_K = 2/3$ across $\text{Pe}_f \in \{6.74, 8.82, 11.70, \infty\}$; Erlang-2 and strictly monotonic force-modulated ($c = 1.0$) extensions.
5. Asymmetric $\text{D}_2\text{O}$ mid-speed torque drop and fixed knee-bead ($u_K = 2/3$) slowdown predictions with Yuan & Berg (2010) $\pm 0.14$ sensitivity propagation.

Verbatim output of `python3 verify.py`:

```text
==============================================================================
1. CONSISTENT YUAN (2010) DATASET & FIXED-CURVE KIRCHHOFF-STOKES BOUNDS
==============================================================================
Primary consistent dataset: Yuan et al. (2010) Fig. 1 (RP437):
  f_K,CCW = 190 Hz, tau_K/tau_0 = 0.90, f_0,CCW = 285 Hz, f_0,CW = 265 Hz
  u_K = 0.666667 (2/3), r_0 = 0.929825 (53/57)
  tau_CW(f_K)/tau_0 = 0.283019 (RP437), 0.333333 (equal-f0 ref)
  Headline torque ratio at f_K=190 Hz: R_obs = 3.180 (RP437), 2.700 (equal-f0 ref)
  Sensitivity over f_K in [185, 195] Hz, tau_K in [0.87, 0.90]: R_obs in [2.88, 3.41]

Hook angular bending stiffness (Zhang et al. 2023, L_h=55 nm):
  kappa_h,CCW = 3036.4 pN*nm/rad, kappa_h,CW = 6818.2 pN*nm/rad (CW/CCW = 2.246)
  Experimental EI_CCW/GJ = 7.59 vs Flynn & Ma (2004) 0.0512 (148x discrepancy)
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
2. DIRECT TEST OF TIMESCALE-SEPARATION HOOK MECHANISM (CALIBRATED MOTORS)
==============================================================================
2A. Exact deterministic-wait timescale-separation motor (f0=285 Hz, eps=0.05):
    Universal stiffness parameter Lambda = kappa * dtheta / tau_0
  Full motor (tau0=1500, N=26):
    kappa=   400.0 (Lam= 0.064): f0=285.0 Hz | y(190Hz)=0.9112, P_max=0.6722, Area=0.8846
    kappa=   898.2 (Lam= 0.145): f0=285.0 Hz | y(190Hz)=0.9046, P_max=0.6675, Area=0.8802
    kappa=  3036.4 (Lam= 0.489): f0=285.0 Hz | y(190Hz)=0.8449, P_max=0.6132, Area=0.8435
    kappa=  6818.2 (Lam= 1.098): f0=285.0 Hz | y(190Hz)=0.7237, P_max=0.4847, Area=0.7529
    kappa= 20000.0 (Lam= 3.222): f0=285.0 Hz | y(190Hz)=0.4675, P_max=0.3433, Area=0.6116
    kappa=272082.0 (Lam=43.834): f0=285.0 Hz | y(190Hz)=0.3404, P_max=0.2556, Area=0.5065
    kappa=     inf (Lam=   inf): f0=285.0 Hz | y(190Hz)=0.3333, P_max=0.2500, Area=0.4958
  Full motor (tau0=1500, N=34):
    kappa=   400.0 (Lam= 0.049): f0=285.0 Hz | y(190Hz)=0.9119, P_max=0.6727, Area=0.8851
    kappa=   898.2 (Lam= 0.111): f0=285.0 Hz | y(190Hz)=0.9079, P_max=0.6698, Area=0.8824
    kappa=  3036.4 (Lam= 0.374): f0=285.0 Hz | y(190Hz)=0.8676, P_max=0.6364, Area=0.8580
    kappa=  6818.2 (Lam= 0.840): f0=285.0 Hz | y(190Hz)=0.7740, P_max=0.5316, Area=0.7921
    kappa= 20000.0 (Lam= 2.464): f0=285.0 Hz | y(190Hz)=0.5235, P_max=0.3712, Area=0.6392
    kappa=272082.0 (Lam=33.520): f0=285.0 Hz | y(190Hz)=0.3427, P_max=0.2573, Area=0.5097
    kappa=     inf (Lam=   inf): f0=285.0 Hz | y(190Hz)=0.3333, P_max=0.2500, Area=0.4958
  Single stator (tau0=150, N=26):
    kappa=   400.0 (Lam= 0.644): f0=285.0 Hz | y(190Hz)=0.8134, P_max=0.5768, Area=0.8218
    kappa=   898.2 (Lam= 1.447): f0=285.0 Hz | y(190Hz)=0.6603, P_max=0.4411, Area=0.7095
    kappa=  3036.4 (Lam= 4.892): f0=285.0 Hz | y(190Hz)=0.4114, P_max=0.3096, Area=0.5776
    kappa=  6818.2 (Lam=10.985): f0=285.0 Hz | y(190Hz)=0.3638, P_max=0.2739, Area=0.5357
    kappa= 20000.0 (Lam=32.221): f0=285.0 Hz | y(190Hz)=0.3431, P_max=0.2576, Area=0.5102
    kappa=272082.0 (Lam=438.344): f0=285.0 Hz | y(190Hz)=0.3340, P_max=0.2505, Area=0.4969
    kappa=     inf (Lam=   inf): f0=285.0 Hz | y(190Hz)=0.3333, P_max=0.2500, Area=0.4958
  Exact deterministic ratio at 190 Hz (N=26, tau0=1500): 400->898 = 1.0073x (-0.73%), 3036->6818 = 1.1675x (-14.34%), 400->272k (Das&Ge) = 2.677x

2B. Stochastic Markov-waiting (t_w ~ Exp) full-motor vs single-stator scaling:
  N_s=10 (tau0=1500, N=26):
    kappa=   400.0 (Lam= 0.064): y(190Hz)=0.8799, P_max=0.6208
    kappa=   898.2 (Lam= 0.145): y(190Hz)=0.8521, P_max=0.5882
    kappa=  3036.4 (Lam= 0.489): y(190Hz)=0.7499, P_max=0.5003
    kappa=  6818.2 (Lam= 1.098): y(190Hz)=0.6130, P_max=0.4187
    kappa=272082.0 (Lam=43.834): y(190Hz)=0.3471, P_max=0.2590
    kappa=     inf (Lam=   inf): y(190Hz)=0.3333, P_max=0.2481
  N_s=10 (tau0=1500, N=34):
    kappa=   400.0 (Lam= 0.049): y(190Hz)=0.8857, P_max=0.6283
    kappa=   898.2 (Lam= 0.111): y(190Hz)=0.8633, P_max=0.6010
    kappa=  3036.4 (Lam= 0.374): y(190Hz)=0.7858, P_max=0.5239
    kappa=  6818.2 (Lam= 0.840): y(190Hz)=0.6640, P_max=0.4475
    kappa=272082.0 (Lam=33.520): y(190Hz)=0.3492, P_max=0.2609
    kappa=     inf (Lam=   inf): y(190Hz)=0.3333, P_max=0.2481
  N_s= 1 (tau0= 150, N=26):
    kappa=   400.0 (Lam= 0.644): y(190Hz)=0.7083, P_max=0.4741
    kappa=   898.2 (Lam= 1.447): y(190Hz)=0.5564, P_max=0.3895
    kappa=  3036.4 (Lam= 4.892): y(190Hz)=0.4032, P_max=0.3023
    kappa=  6818.2 (Lam=10.985): y(190Hz)=0.3677, P_max=0.2761
    kappa=272082.0 (Lam=438.344): y(190Hz)=0.3411, P_max=0.2536
    kappa=     inf (Lam=   inf): y(190Hz)=0.3333, P_max=0.2481
  N_s= 1 (tau0= 150, N=34):
    kappa=   400.0 (Lam= 0.493): y(190Hz)=0.7488, P_max=0.4996
    kappa=   898.2 (Lam= 1.107): y(190Hz)=0.6115, P_max=0.4178
    kappa=  3036.4 (Lam= 3.741): y(190Hz)=0.4232, P_max=0.3158
    kappa=  6818.2 (Lam= 8.400): y(190Hz)=0.3763, P_max=0.2829
    kappa=272082.0 (Lam=335.204): y(190Hz)=0.3413, P_max=0.2538
    kappa=     inf (Lam=   inf): y(190Hz)=0.3333, P_max=0.2481
  Stochastic-wait N_s=10 (N=26) 190 Hz ratios: 400->898 = 1.033x (-3.2%), 3036->6818 = 1.223x (-18.3%), 400->272k = 2.535x
  Stochastic-wait N_s=10 (N=34) 190 Hz ratios: 400->898 = 1.026x (-2.5%), 3036->6818 = 1.183x (-15.5%)

2C-A. Full Brownian Langevin (Exact OU) — Calibrated Timescale-Separation Motor:
  kp=   400.0 | y(190Hz)=0.899 | 287.8Hz:0.006 | 278.7Hz:0.409 | 255.8Hz:0.696 | 189.9Hz:0.899 |  94.4Hz:0.989
  kp=   898.2 | y(190Hz)=0.873 | 287.6Hz:0.006 | 276.0Hz:0.405 | 248.9Hz:0.678 | 186.7Hz:0.884 |  94.4Hz:0.989
  kp=  3036.4 | y(190Hz)=0.771 | 287.0Hz:0.006 | 265.8Hz:0.390 | 230.5Hz:0.628 | 174.4Hz:0.826 |  93.2Hz:0.976
  kp=  6818.2 | y(190Hz)=0.659 | 286.8Hz:0.006 | 247.9Hz:0.363 | 211.5Hz:0.576 | 162.1Hz:0.767 |  90.0Hz:0.942
  kp=272082.0 | y(190Hz)=0.353 | 286.6Hz:0.006 | 204.6Hz:0.300 | 164.0Hz:0.447 | 124.2Hz:0.588 |  74.6Hz:0.781
  kp=     inf | y(190Hz)=0.327 | 279.6Hz:0.006 | 200.1Hz:0.293 | 158.4Hz:0.431 | 120.6Hz:0.571 |  72.1Hz:0.755
  Brownian Motor A 190 Hz torque ratios: 400->898 = 1.030x (-2.9%), 3036->6818 = 1.170x (-14.5%), 400->272k (Das&Ge) = 2.548x

2C-B. Full Brownian Langevin (Exact OU) — Intrinsic Contact-Gated Motor (Erlang-2):
  kp=   400.0 | y(190Hz)=0.872 | 286.3Hz:0.006 | 282.2Hz:0.414 | 259.4Hz:0.706 | 186.2Hz:0.881 |  91.6Hz:0.960
  kp=   898.2 | y(190Hz)=0.849 | 286.1Hz:0.006 | 283.2Hz:0.415 | 255.3Hz:0.695 | 183.0Hz:0.866 |  92.2Hz:0.966
  kp=  3036.4 | y(190Hz)=0.843 | 285.6Hz:0.006 | 280.3Hz:0.411 | 249.1Hz:0.678 | 182.5Hz:0.864 |  91.9Hz:0.962
  kp=  6818.2 | y(190Hz)=0.845 | 286.0Hz:0.006 | 278.3Hz:0.408 | 247.1Hz:0.673 | 183.0Hz:0.866 |  92.3Hz:0.966
  kp=     inf | y(190Hz)=0.837 | 287.4Hz:0.006 | 276.3Hz:0.405 | 245.3Hz:0.668 | 181.9Hz:0.861 |  91.2Hz:0.955
  Brownian Motor B 190 Hz shifts: 400->898 = -2.6%, 3036->6818 = +0.2%, 400->inf = -4.1% (plateau preserved at all kappa!)

==============================================================================
3. DEFINED ATTRIBUTION MEASURES & CATCH-BOND REMODELING (u_K = 190/285)
==============================================================================
Observed RP437 knee ratio: R_obs = 3.1800 (ln R_obs = 1.1569, R_obs - 1 = 2.1800)
Naive Fig.1 -> Fig.2A same-bead switching speed ratio at CCW knee: 1.6170

Primary measure: exact additive log-ratio share w_i^(ln) = ln(R_i) / ln(R_obs)
Secondary measure: excess-over-1 decomposition R_obs - 1 = (R_int - 1) + (R_cb - 1) + (R_int - 1)(R_cb - 1)

Hook log-ratio shares (relative to ln R_obs = 1.1569):
  Max 0.356 um bead-orbit drag bias (R_geom <= 1.10): 8.2% (0% for filaments/gold beads)
  Timescale-separation torsional stiffening (400->898): 0.6% (det) to 2.6% (Brownian)
  Timescale-separation direct bending (3036->6818):     13.5% (Brownian; degrades CCW plateau)

Steady-state locked Fig. 1 inversion — R_geom = 1.00 (no orbit-drag bias: filaments / gold / large beads):
  N(0)=1.0, N(st)=10.0: R_int=1.837, R_cb=1.731 | ln-share: int=52.6%, cb=47.4% | exc(R-1): int=38.4%, cb_marg=61.6% (solo 33.5% + cross 28.1%) | frozen-N=1.410 (-12.8%)
  N(0)=1.5, N(st)=10.0: R_int=1.935, R_cb=1.644 | ln-share: int=57.0%, cb=43.0% | exc(R-1): int=42.9%, cb_marg=57.1% (solo 29.5% + cross 27.6%) | frozen-N=1.431 (-11.5%)
  N(0)=2.0, N(st)= 9.5: R_int=1.977, R_cb=1.609 | ln-share: int=58.9%, cb=41.1% | exc(R-1): int=44.8%, cb_marg=55.2% (solo 27.9% + cross 27.3%) | frozen-N=1.432 (-11.4%)
  N(0)=2.0, N(st)=10.5: R_int=2.102, R_cb=1.513 | ln-share: int=64.2%, cb=35.8% | exc(R-1): int=50.6%, cb_marg=49.4% (solo 23.5% + cross 25.9%) | frozen-N=1.477 (-8.7%)

Steady-state locked Fig. 1 inversion — R_geom = 1.10 (max 0.356 um bead orbit-drag upper bound):
  N(0)=1.0, N(st)=10.0: R_int=1.757, R_cb=1.645 | ln-share: int=48.7%, cb=43.1%, geom=8.2%
  N(0)=1.5, N(st)=10.0: R_int=1.841, R_cb=1.570 | ln-share: int=52.7%, cb=39.0%, geom=8.2%
  N(0)=2.0, N(st)= 9.5: R_int=1.873, R_cb=1.544 | ln-share: int=54.2%, cb=37.5%, geom=8.2%
  N(0)=2.0, N(st)=10.5: R_int=1.991, R_cb=1.452 | ln-share: int=59.5%, cb=32.2%, geom=8.2%

Frozen-N switching (Fig. 2A, R_cb = 1 -> w_cb = 0%): speed ratio S_obs = 1.617
  Max 0.356 um bead orbit-drag share of ln(S_obs): 19.8% (0% for gold beads and fixed-alignment fluorescent filaments)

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

Secondary note (earlier Intro literature benchmark 170/300 Hz, NOT used as primary):
  u_K_intro = 170/300 = 0.5667 -> equal-f0 ratio 0.90/(1-17/30) = 2.077

==============================================================================
ALL ASSERTIONS PASSED IN 90.14 s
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
8. **Flynn, T. C., & Ma, J.** (2004). Theoretical analysis of twist/bend ratio and mechanical moduli of bacterial flagellar hook and filament. *Biophysical Journal* **86**(5), 3204–3210. DOI: `10.1016/S0006-3495(04)74368-4` · PMCID: `PMC1304185` · <https://doi.org/10.1016/S0006-3495(04)74368-4>
9. **Riley, E. E., Das, D., & Lauga, E.** (2018). Swimming of peritrichous bacteria is enabled by an elastohydrodynamic instability. *Scientific Reports* **8**, 10728. DOI: `10.1038/s41598-018-28319-8` · PMCID: `PMC6048115` · <https://doi.org/10.1038/s41598-018-28319-8>
10. **Ryu, W. S., Berry, R. M., & Berg, H. C.** (2000). Torque-generating units of the flagellar motor of *Escherichia coli* have a high duty ratio. *Nature* **403**(6768), 444–447. DOI: `10.1038/35000233` · <https://doi.org/10.1038/35000233>
11. **Xing, J., Bai, F., Berry, R., & Oster, G.** (2006). Torque–speed relationship of the bacterial flagellar motor. *Proc. Natl. Acad. Sci. U.S.A.* **103**(5), 1260–1265. DOI: `10.1073/pnas.0507959103` · PMCID: `PMC1360542` · <https://doi.org/10.1073/pnas.0507959103>
12. **Bai, F., Lo, C.-J., Berry, R. M., & Xing, J.** (2009). Model studies of the dynamics of bacterial flagellar motors. *Biophysical Journal* **96**(8), 3154–3167. DOI: `10.1016/j.bpj.2009.01.023` · PMCID: `PMC2718300` · <https://doi.org/10.1016/j.bpj.2009.01.023>
13. **Meacci, G., Lan, G., & Tu, Y.** (2011). Dynamics of the bacterial flagellar motor: the effects of stator compliance, back steps, temperature, and rotational asymmetry. *Biophysical Journal* **100**(8), 1986–1995. DOI: `10.1016/j.bpj.2011.02.045` · PMCID: `PMC3077703` · <https://doi.org/10.1016/j.bpj.2011.02.045>
14. **Yuan, J., & Berg, H. C.** (2010). Thermal and solvent-isotope effects on the flagellar rotary motor near zero load. *Biophysical Journal* **98**(10), 2121–2126. DOI: `10.1016/j.bpj.2010.01.061` · PMCID: `PMC2872210` · <https://doi.org/10.1016/j.bpj.2010.01.061>
15. **Lo, C.-J., Sowa, Y., Pilizota, T., & Berry, R. M.** (2013). Mechanism and kinetics of a sodium-driven bacterial flagellar motor. *Proc. Natl. Acad. Sci. U.S.A.* **110**(28), E2544–E2551. DOI: `10.1073/pnas.1301664110` · PMCID: `PMC3710797` · <https://doi.org/10.1073/pnas.1301664110>
16. **Nord, A. L., Gachon, E., Perez-Carrasco, R., Nirody, J. A., Barducci, A., Berry, R. M., & Pedaci, F.** (2017). Catch bond drives stator mechanosensitivity in the bacterial flagellar motor. *Proc. Natl. Acad. Sci. U.S.A.* **114**(49), 12952–12957. DOI: `10.1073/pnas.1716002114` · PMCID: `PMC5724282` · <https://doi.org/10.1073/pnas.1716002114>
17. **Wadhwa, N., Phillips, R., & Berg, H. C.** (2019). Torque-dependent remodeling of the bacterial flagellar motor. *Proc. Natl. Acad. Sci. U.S.A.* **116**(24), 11764–11769. DOI: `10.1073/pnas.1904577116` · PMCID: `PMC6576217` · <https://doi.org/10.1073/pnas.1904577116>
18. **Wadhwa, N., Tu, Y., & Berg, H. C.** (2021). Mechanosensitive remodeling of the bacterial flagellar motor is independent of direction of rotation. *Proc. Natl. Acad. Sci. U.S.A.* **118**(15), e2024608118. DOI: `10.1073/pnas.2024608118` · PMCID: `PMC8054018` · <https://doi.org/10.1073/pnas.2024608118>
19. **Wang, B., Yue, G., Zhang, R., & Yuan, J.** (2022). Direct measurement of the stall torque of the flagellar motor in *Escherichia coli* with magnetic tweezers. *mBio* **13**(3), e00782-22. DOI: `10.1128/mbio.00782-22` · PMCID: `PMC9426426` · <https://doi.org/10.1128/mbio.00782-22>
20. **Johnson, S., Deme, J. C., Furlong, E. J., et al.** (2024). Structural basis of directional switching by the bacterial flagellum. *Nature Microbiology* **9**(5), 1282–1292. DOI: `10.1038/s41564-024-01630-z` · <https://doi.org/10.1038/s41564-024-01630-z>
21. **Hosu, B. G., Vrabioiu, A. M., & Samuel, A. D. T.** (2025). Torque-generating units of the bacterial flagellar motor are rotary motors. *Proc. Natl. Acad. Sci. U.S.A.* **122**(49), e2515291122. DOI: `10.1073/pnas.2515291122` · PMCID: `PMC12704724` · <https://doi.org/10.1073/pnas.2515291122>

## Comparison with known results

- **Prior OpenRSI Physics Commons submission (Issue #11644):** Issue #11644 mixed earlier CCW literature values ($170/300\text{ Hz}$) with Yuan et al. (2010)'s RP437 dataset ($285/265\text{ Hz}$) to report a ratio of $2.08\text{–}2.43$, claimed an unqualified no-go exclusion of Das et al. (2026) and a $< 1\%$ torsional-compliance bound using a miscalibrated motor ($f_0 \approx 140\text{ Hz}$, no plateau), and stated un-derived attribution percentages (hook $\le 10\%$, catch bond $15\text{–}30\%$, intrinsic $\ge 70\text{–}90\%$). This revision replaces all three with one consistent Yuan et al. (2010) dataset ($f_K = 190\text{ Hz}$, $f_{0,\text{CCW}} = 285\text{ Hz}$, $f_{0,\text{CW}} = 265\text{ Hz}$, $R_{\text{obs}} = 3.180$), directly tests the timescale-separation hook mechanism on calibrated plateau-and-knee motors across loads and stiffnesses (withdrawing the blanket no-go claim and $< 1\%$ bound while establishing the exact $\Lambda = \kappa\Delta\theta/\tau_0$ obstruction at measured stiffnesses), defines explicit additive log-ratio and excess-over-1 attribution measures, and fixes two literature metadata errors (Hosu et al. 2025's exact $6.22 \pm 0.54$ SD and Nord et al. 2022's true PMCID `PMC9133114`).
- **Das, Xing, Sharma, & Ge (2026) (*Biophys. J.* 125:5243–5253, abstract; full precursor `arXiv:2109.01813`):** Propose that a compliant bent CCW hook preserves timescale separation and the torque plateau, while a straightened, stiffened CW hook collapses timescale separation into a linear curve. *What is new here:* We validate in closed form (Eq. 4) and full Brownian Langevin simulation that this mechanism *does* work mathematically for extreme stiffness jumps ($\Lambda \lesssim 0.25 \to \Lambda \gtrsim 8\text{–}40$, e.g., Das & Ge 2021's $662\times$ jump $411 \to 272{,}082\text{ pN}\cdot\text{nm/rad}$), but identify four quantitative obstructions at directly measured *E. coli* parameters: (i) measured torsional stiffness ($400\text{ pN}\cdot\text{nm/rad}$) is $7.59\times$ softer than measured CCW bending stiffness ($3036.4\text{ pN}\cdot\text{nm/rad}$), contradicting Flynn & Ma (2004)'s $EI/GJ = 0.0512$ by $148\times$, and $2.25\times$ torsional stiffening yields only a $-2.9\%$ Brownian shift ($1.030\times$ vs. $3.180\times$; direct bending $3036 \to 6818$ yields only $1.170\times$ while degrading CCW below $0.90$); (ii) $\Lambda \propto 1/N_s$ conflicts with single-stator CCW plateaus (Lo et al., 2013); (iii) Nord et al. (2022) measured $10\text{–}20\times$ dynamic bending stiffening *during CCW rotation* without losing the plateau; and (iv) Yuan et al. (2010) Fig. 2A bead orbits ($r_{\text{CW}}/r_{\text{CCW}} = 1.14 \pm 0.13$) and fixed-alignment full-length filaments contradict the $\psi \approx 85^\circ \to 0.7^\circ$ geometric switch.
- **Zhu, Hu, Tu, & Cao (2026) (`arXiv:2604.00470`):** Attribute the asymmetry to contact-dependent allosteric ion gating in a rigid-transmission $\text{MotA}_5\text{MotB}_2$–FliG cogwheel model using $\alpha = 5/26$, without evaluating finite hook compliance, catch-bond stator remodeling, or the monotonicity–Pareto ceiling at Yuan et al.'s consistent knee. *What is new here:* (1) We test their intrinsic-gating architecture coupled to finite hook stiffness (Motor Class B), confirming plateau preservation across $400 \to \infty\text{ pN}\cdot\text{nm/rad}$ ($-4.1\%$ total); (2) we quantify the steady-state catch-bond amplification bracket under defined log-ratio ($35.8\text{–}47.4\%$) and excess-over-1 ($49.4\text{–}61.6\%$ marginal) measures vs. $0\%$ in frozen-$N$ switching; (3) we audit $\alpha = 5/26 \to 5/34$ against Hosu et al. (2025)'s exact $6.22 \pm 0.54$ SD ($+1.07\,\text{SD}$ to zero slip) and Johnson et al. (2024)'s $4.3\%$ CW C-ring contraction; (4) we solve the two-channel diffusive Fokker–Planck PDE in closed form (Eq. 11) and show that at $u_K = 2/3$ and $r_0 = 265/285$, single-step ($m=1$) contact gating hits a sharp monotonicity–Pareto ceiling $y_{\text{CCW}}(2/3) \le 0.7354\text{–}0.7485$ at physiological $\text{Pe}_f$ ($0.7751$ deterministic) vs. Yuan et al.'s $0.90$, showing why multi-step (Erlang-2: $0.8478$) or torque-modulated ($c=1.0$: $0.8638$) gating—potentially amplified by catch-bond remodeling—is required; and (5) we derive an asymmetric mid-speed $\text{D}_2\text{O}$ kinetic isotope test ($1.86\%$ CCW vs. $53.0\text{–}61.7\%$ CW torque drop; $1.230\times$ vs. $1.363\times$ knee-bead slowdown) cleanly discriminating ion gating from hook mechanics.
