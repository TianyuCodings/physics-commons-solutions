# PC-000081: Angular-Momentum Transport in Accretion Disks Around White Dwarfs

**Status:** Partial result (Revision Round 2 on [OpenRSI-Foundation/physics-commons#11481](https://github.com/OpenRSI-Foundation/physics-commons/issues/11481))
**Full write-up:** [SOLUTION.md](SOLUTION.md) | **Verification script:** [verify.py](verify.py) | **Revision log & GitHub sync:** [CHANGES.md](CHANGES.md)

---

## Summary of Results

We establish four quantitative analytical and numerical results constraining angular-momentum transport in weakly magnetized dwarf nova (DN) accretion disks across quiescence and outburst, evaluated on four benchmark systems (SS Cyg, U Gem, VW Hyi, and WZ Sge):

1. **Cold-Disk Spiral-Shock Asymptotics, Negative-Bernoulli Scope & Reconciliation with Spruit et al. (1987) and Hennebelle, Lesur & Fromang (2016):**
   - *Cold, Negative-Bernoulli No-Go (Lemma 1):* In a steady, purely adiabatic, constant-$\dot{M}$ self-similar Keplerian disk ($\Sigma \propto r^{-1/2}$; valid for both strictly 2D constant-thickness $n_r = 1/2$ and 3D hydrostatic constant-$H/r$ $n_r = 3/2$), exact mass and Bernoulli conservation ($w\mathcal{E}' = u\mathcal{E}$, $[\mathcal{E}]_{\rm shock} = 0$) force $\dot{M} \equiv 0$ whenever $\mathcal{E} \neq 0$. Thus, **within the cold, negative-Bernoulli ($\mathcal{E} < 0$) regime** proved by Lemma 1, steady self-similar spiral-shock accretion requires radiative cooling.
   - *Zero-Bernoulli Adiabatic Branch (Spruit 1987; Spruit, Matsuda, Inoue & Sawada 1987, MNRAS 229, 517, `doi:10.1093/mnras/229.4.517`):* Steady adiabatic accretion **without radiative losses** exists on $\mathcal{E} \equiv 0$ for $\gamma < \gamma_{\max}$ ($\sqrt{6}-1 \approx 1.4495$ as $m \to \infty$, $1.410$ for $m = 2$ at $n_r = 3/2$; $\sqrt{3} \approx 1.732$ / $1.599$ at $n_r = 1/2$; nonlinear $m = 2$ BVP reproduces Spruit 1987 p. 179 $M_1 = 1.3838$ at $\gamma = 1.370, \theta = 43.52^\circ$ and SMIS87 Fig. 3 $x = 0.1914\text{--}0.2221$, $H/r = 0.226\text{--}0.471$ for $\gamma = 1.10\text{--}1.40$). Real thin DN disks lie strictly in Lemma 1's cold, negative-Bernoulli regime ($\mathcal{E} \in [-0.5000, -0.4991] < 0$; outburst $\gamma = 5/3 > 1.45$; quiescent $\dot{M}_q/K = 5.30\times 10^{-12}\text{--}2.37\times 10^{-11}$).
   - *Locally Isothermal Homoclinic–Melnikov Theorem ($n = 1/2, m \ge 2$):* Reproduces Hennebelle, Lesur & Fromang (2016; HLF16) over thick discs $T_0 \in [0.012, 0.18]$ ($T_0 = 0.17 \Rightarrow B = 0.99958, \theta = 44.99^\circ$; $\alpha_{\rm HLF} = \frac{3}{2}\langle v\rangle_\Sigma \alpha_{\rm eff} \propto T_0^{1.29\text{--}1.46}$) and proves the high-$\mathcal{M}$ asymptote $B/\mathcal{M} \to b_\infty(m)$, $M_1 - 1 \sim C_1\mathcal{M}^{-1/3}$, $\alpha_{\rm eff} \sim C_\alpha\mathcal{M}^{-1}$ ($m = 2$: $b_\infty = 0.85215077$, $C_\alpha(\mathrm{SS}) = 3.8925\times 10^{-3}$, $C_\alpha(\mathrm{HLF}) = 5.8388\times 10^{-3}$, verified to $+0.057\%$ at $\mathcal{M} = 10^6$). Nonlinear DN $m = 2$ shocks yield $\alpha_{\rm HLF} = 1.20\times 10^{-5}\text{--}4.96\times 10^{-5}$ (quiescence) and $1.13\times 10^{-4}\text{--}3.36\times 10^{-4}$ (outburst)—$200\text{--}4000\times$ below observational requirements.

2. **Full Non-Ideal MHD Stratification, Linear MRI Quenching vs Resistive Slowing, and X-Ray Coupling:**
   - Quiescent DN midplanes are Ohmic-dominated ($\eta_O > 30|\eta_H|$, $\eta_O > 10^5\eta_A$ at $\beta_0 = 10^4$). Exact pure-Ohmic linear quenching occurs only at $\Lambda_O \le \Lambda_{O,\rm crit} = 0.02566$ ($k_z H \ge \pi$) or $0.05137$ ($k_z H \ge 2\pi$) at $\beta_0 = 10^4$; across $\Lambda_{O,\rm crit} < \Lambda_O < 1$, resistivity **slows** rather than suppresses linear MRI (SS Cyg $3000\text{ K}$: $s/\Omega = +0.0395$ at $3\times 10^9\text{ cm}$, $+0.2427$ at $10^{10}\text{ cm}$).
   - Inner $2 R_{\rm WD}$ midplanes (all four benchmarks) and all of WZ Sge ($T_c = 2000\text{ K}$) are linearly dead ($s/\Omega < 0$). Boundary-layer X-rays ($L_X \ge 2.52\times 10^{25}\text{--}1.61\times 10^{26}\text{ erg s}^{-1}$) restore wind-base coupling ($\Lambda_A, \Lambda_H \ge 1$) in WZ Sge, while pure layered X-ray MRI ($\Sigma_{\rm active} \le 9.35\text{ g cm}^{-2}$) supplies $\le 4.68\times 10^{-4}\text{--}2.50\times 10^{-2}\,\dot{M}_q$ in dead midplanes.

3. **Hybrid Wind Conservation Bounds, Cauchy–Schwarz Joule Bound & Model-Dependent Uniform-$B_z$ Exclusion:**
   - Cold-branch stability ($T_{\rm eff} \le 5800\text{ K}$) in untruncated disks requires wind-dominated inner accretion ($f_w(2 R_{\rm WD}) \ge 0.928\text{--}0.995$, $\epsilon_J \le 0.0046\text{--}0.0629$). X-ray surface conductance lowers the unconditional Ohmic Cauchy–Schwarz Joule bound by $33\text{--}56\times$ ($53.7 \to 1.6\text{ G}$ in SS Cyg; $304.5 \to 5.4\text{ G}$ in U Gem).
   - Uniform-$B_z$ exclusion is **model-dependent**, governed by the critical outer toroidal pitch $\gamma_{B,\rm crit} \equiv |B_{\phi,s}/B_z|_{\rm crit} = [B_{z,\max}(1)/B_{z,\min}^{\rm press}]^2$: $0.454$ in SS Cyg and $0.201$ in U Gem, whereas in **VW Hyi** $\gamma_{B,\rm crit} = 1.966 > 1$ ($B_{z,\max}(1) = 23.1\text{ G} > B_{z,\min}^{\rm press} = 16.5\text{ G}$). Thus uniform $B_z$ is **not** excluded in VW Hyi at $|B_{\phi,s}/B_z| = 1$, and its exclusion in VW Hyi rests **only on the Scepi et al. (2018b, 2019) / Lesur (2021) shearing-box wind-torque scaling** ($B_{z,\max} = 14.51\text{--}3.38\text{ G}$ across $C_\upsilon = 10\text{--}75.5$). Weakly magnetized WD dipoles ($\mu \sim 10^{29}\text{--}10^{31}\text{ G cm}^3$, $B_{\rm surf} \sim 0.3\text{--}111\text{ kG}$) fit inside $R_A(\dot{M}_{\rm out}) \le R_{\rm WD}$.

4. **Carbon Photoionization Equilibrium & Conditional C IV $\lambda\lambda 1548, 1551\text{ \AA}$ Wind Detectability:**
   - At $\lambda = 5$ in quiescent SS Cyg ($N_H = 3.68\times 10^{19}\text{ cm}^{-2}$), $f_{\rm C\,IV} = 1$ already yields $\tau_{\rm Sob,\max}(1548) = 0.630$ ($O(1)$), so $N_H$ alone is insufficient. Solving 7-stage Carbon photoionization equilibrium shows smooth ($f_{\rm cl} = 1$), fast ($\lambda \ge 5$) X-ray-irradiated quiescent winds are strongly overionized ($\langle f_{\rm C\,IV}\rangle = 3.51\times 10^{-6}$, $\tau_{\rm Sob,\max}(1548) = 2.62\times 10^{-5}$; $6.35\times 10^{-10}\text{--}2.58\times 10^{-5}$ across all four DNe), whereas strong clumping ($f_{\rm cl} = 0.01 \Rightarrow \tau = 0.077\text{--}0.116$), slow launching bases ($v_w = 0.2 v_K \Rightarrow 2.49$), or clumped/low-$\lambda$ outburst winds ($0.75\text{--}37.5$) produce detectable C IV features.

---

## Reproducing All Numbers

Requires only Python 3 standard library, `numpy` (tested on 2.2.6), and `scipy` (tested on 1.15.3); no network access; exits `0` with zero warnings under `-I -W error` in ~62 s:

```bash
python3 -I -W error verify.py
```
