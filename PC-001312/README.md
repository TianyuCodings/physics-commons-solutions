# PC-1312: Predictive quantum radiation reaction at very high field intensity

# PC-001312: Unitarity-Preserving All-Order Bubble-Chain Resummation and Kinematic Infrared Shielding for Quantum Radiation Reaction in Finite Plane-Wave Pulses

## Result

We construct a unitarity-preserving, strictly positive, all-order strong-field QED (SFQED) calculation of the valence-electron lightfront momentum distribution $f_V(y,\sigma)$ ($y = k\cdot P / k\cdot p_0 \in [0,1]$) after traversing a prescribed finite plane-wave pulse in the **all-order photon bubble-chain sector** (exact at leading order in large-$N_f$ external-field QED and resumming the leading Ritus–Narozhny $r$-bubble mass-operator diagrams $\propto m^2 \chi^{-1/3} g^{r+1}$ with $g \equiv \alpha\chi^{2/3}$ to all orders), bridging Mironov–Meuren–Fedotov's constant-crossed-field bubble-chain resummation with Torgrimsson's all-order finite-pulse Mueller-matrix resummation. Four main results are proved and numerically verified in `verify.py`:

1. **Exact All-Order Veltman Cutting Rules & Källén–Lehmann Spectral Positivity (resolving the open problem of Selivanov–Mironov–Alexeenko–Fedotov 2026 [arXiv:2605.12479, §VIII]):**
   - We prove that the $Z=1$ ($\Pi_0 = 0$) truncation used in prior bubble-chain analyses violates Källén–Lehmann positivity above the timelike pair threshold $l^2 > 4m^2$ (explicit witness at $\chi_l = 10, l^2 = 50\,m^2$: $\mathrm{Im}\,\Pi_1 = +5.085159\times 10^{-3}\,m^2 > 0$). Restoring the full transverse eigenvalues $\Sigma_{1,2} = \Pi_0 + \Pi_{1,2}$ ($\Pi_0 \equiv l^2 \widehat{\Pi}$) cancels the bare $1/l^2$ pole identically, yields a regular longitudinal/Coulomb spectral channel $\rho_0(l^2,\chi_l) = \frac{1}{\pi}\frac{-\mathrm{Im}\,\widehat{\Pi}}{|1-\widehat{\Pi}|^2} > 0$, and satisfies exact crossing-symmetric Airy sum-of-squares positivity identities $-\mathrm{Im}\,\Sigma_{1,2}(l^2,\chi_l) > 0$ and $-\mathcal{R}_{1,2}(0,l^2,u;\chi,s=\pm 1) > 0$ for all $l^2 \in \mathbb{R}$, $u>0$, $\chi>0$, and both electron spins $s=\pm 1$ (verified to $\le 2.12\times 10^{-8}$ and $9.87\times 10^{-9}$).
   - Applying Veltman's unstable-particle cutting rules to the causal all-order dressed photon propagator removes all principal values and $\pm 2\pi^2\delta^2(l^2)$ pinch singularities, yielding a strictly positive, super-exponentially convergent all-order differential recoil kernel:
     $$\frac{dW_s^{\rm b\text{-}c}}{du}(\chi,u) = \frac{\alpha m^2}{2 p^0 (1+u)^2}\int_{-\infty}^{\infty} dl^2 \left\{\sum_{i=1}^2 \rho_i(l^2,\chi_l)\big[-\mathcal{R}_i(0,l^2,u;\chi,s)\big] + \rho_0(l^2,\chi_l)\frac{2(1+u)}{m^2 u^2}\mathrm{Ai}_1(t_0)\right\} > 0,$$
     where $\rho_i = \frac{1}{\pi}\frac{-\mathrm{Im}\,\Sigma_i}{|l^2-\Sigma_i|^2} > 0$, $\chi_l = \frac{u}{1+u}\chi$, and $t_0 = (u/\chi)^{2/3}[1 + \frac{1+u}{u^2}\frac{l^2}{m^2}]$.
   - In the perturbative 2-loop limit ($g \ll 1$, tested at $\alpha = 10^{-7}, \chi = 2\times 10^3\text{--}10^6$), the full formula converges to Ritus's exact 2-loop asymptotic $-\mathrm{Im}\,\mathcal{M}^{(1)} = \frac{13}{18\pi\sqrt{3}}\alpha^2\chi[\ln(\chi/(2\sqrt{3})) - \gamma_E - \frac{142}{39}]$, whereas omitting the longitudinal mode $W_L$ overshoots negatively toward $-C_L = -0.06145$, proving $W_L$ is mandatory to recover the exact $-\frac{142}{39}$ constant.

2. **Exact Cutoff-Free Asymptotic $\alpha^2\chi$ Coefficient ($+16.52\%$ Correction to Mironov–Meuren–Fedotov 2020) and Unification with Vacuum Cherenkov Radiation:**
   - Evaluating the exact spacelike spectral integral without the single-pole/proper-time cutoff of Mironov–Meuren–Fedotov (`2003.06909` Eq. (47)) gives the exact asymptotic rate coefficient $W^{\rm b\text{-}c} \sim C_{\rm exact}^{(\rm III)}(\alpha)\,\alpha^2\chi m^2/p^0$:
     $$C_{\rm exact}^{(\rm III)}(\alpha) = \frac{1}{2\pi\alpha}\int_0^\infty \frac{d\chi_l}{\chi_l^2}\int_{-\infty}^0 dl^2\left\{\sum_{i=1}^2 \frac{|l^2|(-\mathrm{Im}\,\Sigma_i)}{|l^2-\Sigma_i|^2} + \frac{2(-\mathrm{Im}\,\widehat{\Pi})}{|1-\widehat{\Pi}|^2}\right\} = \mathbf{1.368813},$$
     decomposed into $C_1 = 0.518052$, $C_2 = 0.788835$ ($C_{\rm tr} = 1.306887$, including $+0.020561$ from the narrow spacelike vacuum-Cherenkov quasiparticle pole at $l^2 = \mathrm{Re}\,\Sigma_{1,2} \approx -\frac{4,7}{45\pi}\alpha m^2 \chi_l^2 < 0$ for $\chi_l < 0.5$), $C_L = 0.061446$ ($5.23\%$ of MMF), and the analytic UV tail $+0.000481$ ($\chi_l > 10^{11}$). This exceeds MMF's Eq. (47) single-pole cutoff value $-\mathrm{Im}\,C_{\rm MMF} = 1.174736$ (printed `1.18`) by **$+16.52\%$** ($+16.0\%$ over printed `1.18`), and agrees to $0.02\%$ with Richardson $\chi^{-1/3}$-extrapolation of the full 2D finite-$\chi$ rate ($1.36906$).

3. **Kinematic Infrared Shielding Theorem for All Recoil Moments ($m \ge 1$) and Spin Asymmetries:**
   - We prove that at hard recoil $q = u/(1+u) = \mathcal{O}(1)$ under the rescaling $l^2 = y m^2 \chi^{2/3}$, both $\widehat{\Pi}_{\rm sub}(y,q) \equiv \widehat{\Pi}(y\chi^{2/3}, q\chi) - \mathrm{Re}\,\widehat{\Pi}(0,q\chi)$ and $\Pi_{1,2}(y\chi^{2/3}, q\chi)/\chi^{2/3}$ are **strictly independent of $\chi$** as $\chi \to \infty$, so the recoil-resolved bubble-chain parameter is $g_{\rm eff}(q) = \alpha[(1-q)/q^2]^{1/3}$—independent of $\chi$ for all $q = \mathcal{O}(1)$ and reaching $\mathcal{O}(1)$ only in the infrared $q \lesssim \alpha^{3/2}$.
   - Consequently, every positive recoil moment $I_m^{\rm b\text{-}c}(\chi) = \int_0^1 q^m \frac{dW^{\rm b\text{-}c}}{dq}\,dq$ ($m \ge 1$) is **completely shielded from positive powers of $g = \alpha\chi^{2/3}$**:
     $$\frac{I_m^{\rm b\text{-}c}(\chi)}{I_m^{(0)}(\chi)} = Z(\chi) + \alpha\,c_m^{(\rm bc)} + \mathcal{O}\!\left(\alpha^{(3m+1)/2},\,\alpha^2\ln\chi,\,\chi^{-1/3}\right), \qquad Z(\chi) \simeq 1 + \frac{2\alpha}{9\pi}\ln\chi,$$
     with finite, $\chi$-independent plateau constants $c_1^{(\rm bc)} = +0.3201$ ($+0.3211$ keeping $\mathrm{Re}\,\widehat{\Pi}_{\rm sub}$), $c_2^{(\rm bc)} = +0.1037$, $c_3^{(\rm bc)} = +0.0864$. Even at $\chi = 10^8$ ($g = 1572.17$), while the total rate jumps by $\delta W / W_0 = +303.22\%$, the radiative energy-loss rate shifts by only $\delta I_1/I_{1,0} = +1.014\%$ ($+0.951\%$ from universal UV running $Z(\chi)-1$, and only $+0.234\%$ frozen-$Z$). Likewise, initial-spin asymmetries $\Delta W_s = W_+ - W_-$ and $\Delta I_{1,s}$ are shielded ($+0.380\%$ and $+0.488\%$ at $\chi = 10^6, g = 72.97$, despite $+54\%$ growth in $W_\pm$).

4. **Unitarity-Preserving Finite-Pulse Master Equation & Sharp Validity Boundaries:**
   - Embedding $dW^{\rm b\text{-}c}/du$ into the valence-electron charge-conserving master equation ($f_V = f_{e^-} - f_{e^+}$, whose exact $\int_0^1 f_V(y,\sigma)\,dy = 1$ cancels C-symmetric trident/shower pairs identically) with a piecewise-linear moment-conserving conservative Markov $Q$-matrix discretization yields exact machine-precision unitarity ($|\sum p_j - 1| \le 1.2\times 10^{-15}$), strict positivity ($p_j \ge 0$), exact reduction to Landau–Lifshitz ($\langle y\rangle_{\rm LL} = 3/7 = 0.428571$) and Torgrimsson (2024) NLO quantum mean & straggling on a Sauter pulse $F(\sigma)=\mathrm{sech}^2\sigma$ at $\chi_0 = 0.01, \rho = 1.0$ (Richardson $\langle y\rangle = 0.435096$ vs Torgrimsson NLO $0.435112$, diff $-1.5\times 10^{-5}$; $|{\rm bc}-{\rm bare}| = 0.00$), and controlled Ritus–Narozhny predictions across $\chi_0 \in [10, 10^6]$ ($g_0 \in [0.03, 72.97]$) in the radiation-mitigated pulse window $1 \ll T \equiv \alpha a_0 \Delta\phi \lesssim \chi_0^{1/3}$.
   - **Observable signature in a finite Sauter pulse ($T = \frac{1}{2}\chi_0^{1/3}$):** The bubble chain produces a striking **scale-separated dichotomy**: quasi-elastic survival $P_{\rm surv}$ is strongly suppressed ($-2.71\%$ at $g_0=1.00$, $-10.94\%$ at $g_0=5.38$, $-52.57\%$ at $g_0=72.97$) and the ultra-soft pair-assisted recoil shoulder $0 < 1-y < 20/\chi_0$ grows by $3.63\times$ ($0.00838 \to 0.03040$ at $\chi_0 = 10^6$), whereas bulk mean momentum $\langle y\rangle$ shifts by only $-0.155\%$ ($g_0=1$) to $-0.373\%$ ($g_0=73$, almost wholly due to UV running $Z$) and $\sigma_y$ shifts by $<0.02\%$.
   - We establish explicit finite-pulse formation-phase validity bounds ($a_0 \gg \alpha^{-1/2}\chi_0^{1/3}$, $1 \ll T \lesssim \chi_0^{1/3}$) and pinpoint the parametric breakdown scale of the photon bubble-chain truncation: dressed-fermion propagator insertions (3-loop diagram (3e), $\sim \alpha^3\chi^{4/3}$) grow as $\alpha g$ relative to $W^{(0)}$ and reach $\mathcal{O}(1)$ at $\chi \sim \alpha^{-3} \approx 2.6\times 10^6$ ($g \sim \alpha^{-1} \approx 137$), simultaneously with $\delta W^{(\rm III)} \sim W^{(0)}$.

---

## Claim

partial result

Specifically, this work provides a rigorous, unitarity-preserving construction of the finite-pulse electron momentum distribution and all recoil moments in the **all-order photon bubble-chain sector** of strong-field QED (exact at leading order in large-$N_f$ external-field QED and resumming the dominant $r$-bubble Ritus–Narozhny diagrams $\propto m^2\chi^{-1/3}g^{r+1}$), resolves the open all-order Veltman cutting-rule problem of Selivanov et al. (`2605.12479` §VIII), corrects the asymptotic bubble-chain rate coefficient of Mironov–Meuren–Fedotov (`2003.06909` Eq. (47)) by $+16.52\%$, and proves the Kinematic Infrared Shielding Theorem for all recoil moments $m \ge 1$ and spin asymmetries. It is explicitly a **partial result** toward full non-perturbative SFQED at $g = \alpha\chi^{2/3} \gtrsim 1$ because coupled dressed-fermion propagator diagrams (starting at 3-loop diagram (3e), $\propto \alpha^3\chi^{4/3}$, becoming $\mathcal{O}(1)$ at $g \sim \alpha^{-1}$) and higher-order ($\ge 2$-loop) 1PI vertex diagrams remain unresummed in full $N_f = 1$ QED.

---

## Which open part

PC-001312 asks for a controlled QED calculation, valid in the Ritus–Narozhny regime $g = \alpha\chi^{2/3} \sim \mathcal{O}(1)$ (with $a_0^3 \gg \chi$), of the momentum (energy) distribution of an electron traversing a finite plane-wave pulse with relevant loop and multiple-emission contributions resummed consistently with unitarity, reducing to established stochastic LCFA radiation reaction when $\alpha\chi^{2/3} \ll 1$ and to Landau–Lifshitz when $\chi \ll 1$.

As established by the 2023 survey (`2203.00019` §6.3), the 2025 European Strategy input (`2504.02608` §3.2 B), and the May 2026 cutting-rules study (`2605.12479` §VIII), the problem splits into three open sub-problems:
1. **Unitarity-consistent all-order cutting of the resummed bubble-chain electron self-energy** into positive-definite differential recoil rates without pinch singularities or Källén–Lehmann positivity violations (**resolved here**).
2. **Unitary finite-pulse resummation bridging the bubble-chain self-energy to the electron momentum distribution**, consistently reducing to Torgrimsson/LCFA for $g \ll 1$ and Landau–Lifshitz for $\chi \ll 1$, and quantifying which physical observables actually exhibit $\mathcal{O}(1)$ Ritus–Narozhny departures (**resolved here within the all-order photon bubble-chain sector**).
3. **Full coupled Dyson–Schwinger / multi-loop 1PI vertex resummation** incorporating dressed internal fermion lines (diagram (3e) and higher rainbows) and non-planar/vertex corrections at $g \gtrsim 1$ (**remains open**; its parametric onset threshold relative to our resummed sector is derived explicitly in `## Derivation`).

---

## Derivation

We work in natural units $\hbar = c = 1$ with electron mass $m$, fine-structure constant $\alpha = e^2/(4\pi) \approx 1/137.035999084$, wavevector $k^\mu$ ($k^2=0$), lightfront phase $\sigma = k\cdot x$, lightfront momentum $b_0 = k\cdot p_0$, local quantum nonlinearity parameter $\chi(\sigma) = e\sqrt{-(F^{\mu\nu}(\sigma)p_{0\nu})^2}/m^3 = a_0 b_0 F(\sigma)/m^2$, recoil variable $u = k\cdot l / (k\cdot p - k\cdot l) = q/(1-q)$ with $q = k\cdot l / k\cdot p \in (0,1)$, and photon quantum parameter $\chi_l = q\chi = \frac{u}{1+u}\chi$.

### 1. Mode Diagonalization, Bare-Pole Cancellation, and Failure of the $Z=1$ Truncation

In a constant crossed field (CCF), the exact 1-loop renormalized photon polarization tensor $\Pi_{\mu\nu}(l)$ (`2003.06909` Eqs. (A2)–(A4); `2605.12479` Eqs. (60)–(63)) is diagonalized by two transverse field-aligned eigenvectors $\epsilon_\mu^{(1,2)}(l)$ and the covariant projector $g_{\mu\nu} - l_\mu l_\nu/l^2$:
$$\Pi_{1,2}(l^2,\chi_l) = \frac{4\alpha\chi_l^{2/3} m^2}{3\pi}\int_4^\infty \frac{dv}{v^{13/6}\sqrt{v-4}}\!\left(v + \frac{1}{2} \mp \frac{3}{2}\right) f'(\zeta), \qquad \zeta = \left(\frac{v}{\chi_l}\right)^{2/3}\!\left(1 - \frac{l^2}{v m^2}\right),$$
$$\Pi_0(l^2,\chi_l) \equiv l^2 \widehat{\Pi}(l^2,\chi_l) = -l^2\frac{4\alpha}{\pi}\int_4^\infty \frac{dv}{v^{5/2}\sqrt{v-4}}\left[f_1(\zeta) - \ln\!\left(1 - \frac{l^2}{v m^2}\right)\right],$$
where $f(\zeta) = \pi[\mathrm{Gi}(\zeta) + i\,\mathrm{Ai}(\zeta)]$, $f'(\zeta) = \pi[\mathrm{Gi}'(\zeta) + i\,\mathrm{Ai}'(\zeta)]$, and $f_1(\zeta) = \int_\zeta^\infty dz\,[f(z) - 1/z]$ satisfies $\mathrm{Im}\,f_1(\zeta) = \pi\,\mathrm{Ai}_1(\zeta) \equiv \pi\int_\zeta^\infty \mathrm{Ai}(x)\,dx$.

The all-order bubble-chain resummed photon propagator in Feynman gauge is (`2605.12479` Eq. (52)):
$$D_{\mu\nu}^c(l) = D_0(l)\!\left(g_{\mu\nu} - \frac{l_\mu l_\nu}{l^2}\right) + \sum_{i=1}^2 \big[D_0(l) - D_i^{\rm tr}(l)\big]\epsilon_\mu^{(i)}(l)\epsilon_\nu^{(i)}(l),$$
with $D_0(l) = \frac{-i}{l^2 - \Pi_0(l^2,\chi_l)} = \frac{-i}{l^2[1-\widehat{\Pi}(l^2,\chi_l)]}$ and $D_i^{\rm tr}(l) = \frac{-i}{l^2 - \Sigma_i(l^2,\chi_l)}$, where the **full transverse eigenvalues** are
$$\Sigma_i(l^2,\chi_l) \equiv \Pi_0(l^2,\chi_l) + \Pi_i(l^2,\chi_l), \qquad i \in \{1,2\}.$$
Substituting $D_i = D_0 - D_i^{\rm tr}$ into the on-shell electron bubble-chain elastic amplitude $\mathcal{M}^{\rm b\text{-}c} = \mathcal{M}_0 + \mathcal{M}_1 + \mathcal{M}_2$ (`2605.12479` Eqs. (50)–(51)) groups all terms multiplying $D_0(l)$ into the exact bracket combination $\mathcal{R}_0 - \mathcal{R}_1 - \mathcal{R}_2$. Using the exact spin-resolved off-shell CCF emission tensors ($\gamma_s = s\chi/2$, $s \in \{-1,+1\}$ along the magnetic field), every $\mathrm{Ai}'(t_0)$ and $\mathrm{Ai}(t_0)$ term cancels identically in $\mathcal{R}_0 - \mathcal{R}_1 - \mathcal{R}_2$, leaving:
$$\mathcal{R}_0(0,l^2,u;\chi,s) - \mathcal{R}_1(0,l^2,u;\chi,s) - \mathcal{R}_2(0,l^2,u;\chi,s) = -\frac{2(1+u)}{u^2}\frac{l^2}{m^2}\,\mathrm{Ai}_1(t_0) + \mathcal{O}(\mu),$$
where the mass-shell shift $\mu \to 0$ vanishes on-shell. Multiplying by $D_0(l) = \frac{-i}{l^2(1-\widehat{\Pi})}$, the $l^2$ factor **cancels the bare $1/l^2$ pole identically**, leaving the completely regular, gauge-invariant longitudinal/Coulomb propagator:
$$D_0(l)\big[\mathcal{R}_0 - \mathcal{R}_1 - \mathcal{R}_2\big] = \frac{+i}{1 - \widehat{\Pi}(l^2,\chi_l)}\,\frac{2(1+u)}{m^2 u^2}\,\mathrm{Ai}_1(t_0).$$

**Obstruction in the $Z=1$ ($\Pi_0 = 0$) Truncation:** Dropping $\Pi_0$ (as in `2003.06909`, `2109.00634`) replaces $\Sigma_i$ by $\Pi_i$ alone. For timelike virtualities $l^2 > 4m^2$, $\zeta = (v/\chi_l)^{2/3}(1 - l^2/(vm^2))$ becomes negative on $4 \le v < l^2/m^2$, where $\mathrm{Ai}'(\zeta)$ oscillates in sign. Consequently, $\mathrm{Im}\,\Pi_1(l^2,\chi_l)$ **changes sign and becomes strictly positive** (verified witness at $\chi_l = 10, l^2 = 50\,m^2$: $\mathrm{Im}\,\Pi_1 = +5.085159\times 10^{-3}\,m^2 > 0$), violating Källén–Lehmann positivity and producing negative cut probabilities. Restoring $\Pi_0 = l^2\widehat{\Pi}$ cures this violation everywhere.

### 2. Crossing-Symmetric Sum-of-Squares Positivity Theorems & Exact All-Order Veltman Cut

Define the three Airy functionals for all $x \in \mathbb{R}$, with $a \equiv 2^{-2/3} x$:
$$P_0(x) \equiv \mathrm{Ai}_1(x) = 2\int_{-\infty}^\infty \mathrm{Ai}^2(a+\tau^2)\,d\tau > 0,$$
$$P_1(x) \equiv -\big(x\,\mathrm{Ai}_1(x) + \mathrm{Ai}'(x)\big) = 8\cdot 2^{-1/3}\int_{-\infty}^\infty \tau^2\,\mathrm{Ai}^2(a+\tau^2)\,d\tau > 0,$$
$$P_2(x) \equiv -\big(x\,\mathrm{Ai}_1(x) + 3\,\mathrm{Ai}'(x)\big) = 8\cdot 2^{-1/3}\int_{-\infty}^\infty \big[\mathrm{Ai}'(a+\tau^2)\big]^2\,d\tau > 0,$$
which follow from Aspnes's quadratic Airy identity $\int_{-\infty}^\infty \mathrm{Ai}^2(a+\tau^2)\,d\tau = \frac{1}{2}\mathrm{Ai}_1(2^{2/3}a)$, differentiation with respect to $a$, and the Airy ODE $\mathrm{Ai}''(z) = z\,\mathrm{Ai}(z)$ integrated by parts. By Cauchy–Schwarz applied to $\int \mathrm{Ai}(a+\tau^2)\mathrm{Ai}'(a+\tau^2)\,d\tau$ (using $2\int \mathrm{Ai}(a+\tau^2)\mathrm{Ai}'(a+\tau^2)\,d\tau = -2^{-1/3}\mathrm{Ai}(x)$), they also satisfy the sharp global inequality
$$|\mathrm{Ai}(x)| \le \frac{1}{\sqrt{2}}\sqrt{P_0(x)\,P_2(x)} \qquad \forall x \in \mathbb{R}.$$

**Theorem 1 (Global Källén–Lehmann Positivity of Full Photon Self-Energies).** Using $\frac{l^2}{v m^2} = 1 - (\chi_l/v)^{2/3}\zeta$ inside $\mathrm{Im}\,\Pi_0 = -4\alpha l^2 \int_4^\infty \frac{dv}{v^{5/2}\sqrt{v-4}}\mathrm{Ai}_1(\zeta)$ and combining with $\mathrm{Im}\,\Pi_{1,2} = \frac{4\alpha\chi_l^{2/3} m^2}{3}\int_4^\infty \frac{dv}{v^{13/6}\sqrt{v-4}}(v + \frac{1}{2} \mp \frac{3}{2})\mathrm{Ai}'(\zeta)$, every oscillatory $\mathrm{Ai}'(\zeta)$ term combines algebraically into $P_0, P_1, P_2$ with strictly non-negative coefficients on $v \in [4,\infty)$:
$$-\mathrm{Im}\,\Sigma_1(l^2,\chi_l) = 2\alpha m^2\int_4^\infty \frac{dv}{v^{3/2}\sqrt{v-4}}\left\{\frac{v}{2}P_0(\zeta) + \left(\frac{\chi_l}{v}\right)^{2/3}\left[\frac{v}{4}P_1(\zeta) + \frac{v-4}{4}P_2(\zeta)\right]\right\} > 0,$$
$$-\mathrm{Im}\,\Sigma_2(l^2,\chi_l) = 2\alpha m^2\int_4^\infty \frac{dv}{v^{3/2}\sqrt{v-4}}\left\{\frac{v}{2}P_0(\zeta) + \left(\frac{\chi_l}{v}\right)^{2/3}\left[\frac{v-4}{4}P_1(\zeta) + \frac{v}{4}P_2(\zeta)\right]\right\} > 0,$$
$$-\mathrm{Im}\,\widehat{\Pi}(l^2,\chi_l) = 4\alpha\int_4^\infty \frac{dv}{v^{5/2}\sqrt{v-4}}\,\mathrm{Ai}_1(\zeta) > 0,$$
holding identically for **all** $l^2 \in (-\infty, +\infty)$ and $\chi_l > 0$.

**Theorem 2 (Spin-Resolved Positivity of Off-Shell Emission Vertices).** Setting $t_0 = (u/\chi)^{2/3}[1 + \frac{1+u}{u^2}\frac{l^2}{m^2}]$ and $a = 2^{-2/3} t_0$, the off-shell emission kernels $-\mathcal{R}_{1,2}(0,l^2,u;\chi,s)$ for both electron spins $s = \pm 1$ are **exact saturated sums of squares**:
$$-\mathcal{R}_1(0,l^2,u;\chi,s) = \int_{-\infty}^\infty d\tau\left\{\left[\frac{u}{\sqrt{1+u}}\mathrm{Ai}(a+\tau^2) - s\,\frac{2^{1/3}(u+2)}{\sqrt{1+u}}\!\left(\frac{\chi}{u}\right)^{1/3}\!\mathrm{Ai}'(a+\tau^2)\right]^2 + \left[\frac{2^{1/3} u}{\sqrt{1+u}}\!\left(\frac{\chi}{u}\right)^{1/3}\!\tau\,\mathrm{Ai}(a+\tau^2)\right]^2\right\} > 0,$$
$$-\mathcal{R}_2(0,l^2,u;\chi,s) = \int_{-\infty}^\infty d\tau\left\{\left[\frac{u}{\sqrt{1+u}}\mathrm{Ai}(a+\tau^2) + s\,\frac{2^{1/3} u}{\sqrt{1+u}}\!\left(\frac{\chi}{u}\right)^{1/3}\!\mathrm{Ai}'(a+\tau^2)\right]^2 + \left[\frac{2^{1/3}(u+2)}{\sqrt{1+u}}\!\left(\frac{\chi}{u}\right)^{1/3}\!\tau\,\mathrm{Ai}(a+\tau^2)\right]^2\right\} > 0,$$
which evaluate in closed form to
$$-\mathcal{R}_{1,2}(0,l^2,u;\chi,s) = \frac{u^2}{2(1+u)}P_0(t_0) + \left(\frac{\chi}{u}\right)^{2/3}\!\left[\frac{u^2\text{ or }(u+2)^2}{4(1+u)}P_1(t_0) + \frac{(u+2)^2\text{ or }u^2}{4(1+u)}P_2(t_0)\right] \pm s\frac{u(u+2)\text{ or }u^2}{1+u}\!\left(\frac{\chi}{u}\right)^{1/3}\!\mathrm{Ai}(t_0) > 0.$$
Notice that Theorems 1 and 2 are crossing-symmetric partners: substituting $u \to -v$, $1+u \to 1-v$ maps the off-shell emission bracket directly into the pair-creation polarization kernel.

**Theorem 3 (Exact All-Order Veltman Cutting Formula with Zero Pinch Singularities).** Because $-\mathrm{Im}\,\Sigma_{1,2} > 0$ and $-\mathrm{Im}\,\widehat{\Pi} > 0$ everywhere on the real $l^2$ axis, the causal propagators $D_i^{\rm tr}(l) = -i/(l^2 - \Sigma_i)$ and $D_L(l) = i/(1-\widehat{\Pi})$ have all singularities strictly in the lower half $l^2$-plane (no real-axis poles, except at $\chi_l \to 0$ where they move smoothly to the causal $l^2 - \mathrm{Re}\,\Sigma_i + i0^+$ boundary). Generalizing the advanced–retarded cancellation of `2605.12479` §5.3 to all orders in the bubble chain, the total absorptive part $-2\,\mathrm{Im}\,\mathcal{M}^{\rm b\text{-}c}$ is obtained solely by replacing the causal propagators with their Källén–Lehmann discontinuities $2\,\mathrm{Re}\,D_i^{\rm tr} = 2\pi\rho_i(l^2,\chi_l)$ and $-2\,\mathrm{Re}\,D_L = 2\pi\rho_0(l^2,\chi_l)$—eliminating all principal values and $\pm 2\pi^2\delta^2(l^2)$ pinch singularities identically:
$$\frac{dW_s^{\rm b\text{-}c}}{du}(\chi,u) = \frac{\alpha m^2}{2 p^0 (1+u)^2}\int_{-\infty}^\infty dl^2\left\{\sum_{i=1}^2 \rho_i(l^2,\chi_l)\big[-\mathcal{R}_i(0,l^2,u;\chi,s)\big] + \rho_0(l^2,\chi_l)\frac{2(1+u)}{m^2 u^2}\mathrm{Ai}_1(t_0)\right\} > 0.$$
Physically, the cut sums **inclusively** over both the dressed single-photon emission channel (quasi-particle peak) and all direct/multi-step $e^- \to e^- + (e^+e^-)$ trident channels (pair-bubble cuts) at fixed final valence-electron recoil $q = u/(1+u)$, with zero double-counting and exact optical-theorem normalization $\int_0^\infty (dW_s^{\rm b\text{-}c}/du)\,du = -\mathrm{Im}\,\mathcal{M}_s^{\rm b\text{-}c}(\chi)/p^0$. At $l^2 \to +\infty$, $-\mathcal{R}_i$ decays super-exponentially as $\exp(-\frac{2}{3}t_0^{3/2})$; at $l^2 \to -\infty$, $\rho_i$ and $\rho_0$ decay super-exponentially as $\exp(-\frac{2}{3}\zeta_{\min}^{3/2})$, guaranteeing absolute convergence on $(-\infty,+\infty)$.

### 3. Exact Cutoff-Free $C_{\rm exact}^{(\rm III)}(\alpha)$ and Unification with Vacuum Cherenkov Radiation

In the deep Ritus–Narozhny infrared region $u = \chi_l/\chi \ll 1$ ($\chi_l = \mathcal{O}(1)$ fixed, $\chi \to \infty$), the variable $t_0 \simeq (u/\chi)^{2/3} \frac{l^2}{u^2 m^2} = \frac{\chi^{4/3}}{\chi_l^{4/3}}\frac{l^2}{m^2}$ is parametrically large in magnitude whenever $|l^2| \gg m^2 \chi_l^{4/3}\chi^{-4/3}$:
- For $l^2 > 0$: $t_0 \to +\infty$, so $-\mathcal{R}_{1,2} \to 0$ and $\mathrm{Ai}_1(t_0) \to 0$ super-exponentially.
- For $l^2 < 0$: $t_0 \to -\infty$, where $\mathrm{Ai}_1(t_0) \to 1$, $P_1(t_0) \simeq P_2(t_0) \simeq |t_0|$, hence $-\mathcal{R}_{1,2}(0,l^2,u;\chi,s) \simeq \frac{|l^2|}{m^2 u^2} + \mathcal{O}(u^{-1})$ (independent of spin $s$ at leading order!).

Substituting $du = d\chi_l / \chi$ and $\frac{1}{u^2} = \frac{\chi^2}{\chi_l^2}$ into Theorem 3 yields the **exact, cutoff-free** asymptotic $\alpha^2\chi$ coefficient:
$$W^{\rm b\text{-}c}(\chi) \;\underset{\chi\to\infty}{\sim}\; C_{\rm exact}^{(\rm III)}(\alpha)\,\alpha^2\chi\,\frac{m^2}{p^0}, \qquad C_{\rm exact}^{(\rm III)}(\alpha) = \frac{1}{2\pi\alpha}\int_0^\infty \frac{d\chi_l}{\chi_l^2}\int_{-\infty}^0 dl^2\left\{\sum_{i=1}^2 \frac{|l^2|(-\mathrm{Im}\,\Sigma_i)}{|l^2-\Sigma_i|^2} + \frac{2(-\mathrm{Im}\,\widehat{\Pi})}{|1-\widehat{\Pi}|^2}\right\}.$$
Let $J_i(\chi_l) = \frac{1}{2\pi\alpha\chi_l}\int_{-\infty}^0 dl^2 \frac{|l^2|(-\mathrm{Im}\,\Sigma_i)}{|l^2-\Sigma_i|^2}$ so $C_i = \int_0^\infty J_i(\chi_l)\,d\ln\chi_l$. Three distinct physical regimes determine $C_{\rm exact}^{(\rm III)}(\alpha)$:
1. **Vacuum-Cherenkov quasiparticle pole ($\chi_l \lesssim 15$, especially $\chi_l \ll 1$):** Because vacuum birefringence gives $\mathrm{Re}\,\Sigma_{1,2}(0,\chi_l) \to -\frac{4\text{ or }7}{45\pi}\alpha m^2 \chi_l^2 < 0$ (spacelike, $n_{1,2} > 1$) while $-\mathrm{Im}\,\Sigma_{1,2} \propto e^{-8/(3\chi_l)}$ is exponentially narrow, $\rho_i(l^2,\chi_l) \to Z_i\,\delta(l^2 - \mathrm{Re}\,\Sigma_i)$ **strictly inside $l^2 < 0$**! Evaluating the narrow-width residue gives the exact finite small-$\chi_l$ limit
   $$J_1(\chi_l) \underset{\chi_l \to 0}{\longrightarrow} \frac{2}{45\pi}\chi_l, \qquad J_2(\chi_l) \underset{\chi_l \to 0}{\longrightarrow} \frac{7}{90\pi}\chi_l,$$
   cleanly unifying vacuum Cherenkov emission (active once $\chi \gtrsim \alpha^{-1/2}$) with the Ritus–Narozhny bubble chain inside a single spectral integral (the $\chi_l < 0.5$ Cherenkov tail contributes $+0.020561$).
2. **Exact off-shell spacelike continuum ($\chi_l \sim 1\text{--}10^5$):** Restoring the exact $l^2$-dependence of $\Sigma_{1,2}(l^2,\chi_l)$ instead of MMF's on-shell constant $\Pi_{1,2}(0,\chi_l)$ with ad-hoc proper-time cutoff $\theta(\tau-\tau_{\rm eff}^{(1)})$ (`2003.06909` Eq. (47)) increases $C_{\rm tr} = C_1 + C_2$ from $1.174736$ to $1.306887$ ($+11.25\%$).
3. **Longitudinal/Coulomb mode ($C_L = 0.061446$, $+5.23\%$ of MMF):** Absent in MMF's $Z=1$ truncation, yet strictly required to reproduce Ritus's exact 2-loop non-logarithmic constant $-\frac{142}{39}$ at $g \ll 1$.

Adding the analytic UV tail $\int_{10^{11}}^\infty (J_1+J_2+J_L)\,d\ln\chi_l = 0.000481$ gives $C_{\rm exact}^{(\rm III)}(\alpha) = \mathbf{1.368813}$ ($+16.52\%$ above MMF Eq. (47) $= 1.174736$). Note also that at large $\chi_l$, the leading-log integral $\frac{1}{2\pi\alpha}\int_0^\infty \frac{d\chi_l}{\chi_l^2}(-\mathrm{Im}(\Pi_1+\Pi_2)) = \frac{13}{12\pi\sqrt{3}} = 0.1990910$ matches Ritus's exact $\ln(1/\alpha)$ coefficient to $1.07\times 10^{-12}$, so the $+16.52\%$ correction resides purely in the non-logarithmic constant ($+0.3892$ vs MMF's $+0.1952$).

### 4. Proof of the Kinematic Infrared Shielding Theorem ($m \ge 1$ Recoil Moments & Spin Asymmetries)

Consider the $m$-th recoil moment ($m \ge 1$) $I_m^{\rm b\text{-}c}(\chi) = \int_0^1 q^m \frac{dW^{\rm b\text{-}c}}{dq}\,dq$ at $\chi \gg 1$ ($g = \alpha\chi^{2/3} \gg 1$). Split $q \in (0,1)$ into three exhaustive kinematic regions:

- **Region A (MMF / Vacuum-Cherenkov infrared, $q \sim 1/\chi$, $\chi_l = \mathcal{O}(1)$):** Here $\int_{\rm A} \frac{dW^{\rm b\text{-}c}}{dq}\,dq \sim C_{\rm exact}^{(\rm III)}\alpha^2\chi$, which dominates $W^{\rm b\text{-}c}$ once $\alpha\chi^{1/3} \gtrsim 1$. Weighted by $q^m \sim \chi^{-m}$, however, its relative contribution to $I_m$ is
  $$\frac{\delta I_m^{(\rm A)}}{I_m^{(0)}} \sim \frac{\alpha^2\chi \cdot \chi^{-m}}{\alpha\chi^{2/3}} = \alpha\,\chi^{\frac{1}{3} - m} \;\underset{\chi\to\infty}{\longrightarrow}\; 0 \qquad (\forall m \ge 1).$$

- **Region B (Non-perturbative bubble-chain transition, $q \sim \alpha^{3/2}$, $\chi_l \sim \alpha^{3/2}\chi$):** At $1/\chi \ll q \ll 1$, the bare rate scales as $dW^{(0)}/dq \sim \alpha\chi^{2/3} q^{-2/3}$, while the on-shell polarization scale is $|\Pi_{1,2}| \sim \alpha m^2 (q\chi)^{2/3}$. Comparing this with the emission virtuality scale $|l^2|_{\rm em} \sim m^2 (q^2\chi/(1-q))^{2/3}$ (where $t_0 = \mathcal{O}(1)$) yields the **recoil-resolved effective bubble-chain parameter**:
  $$g_{\rm eff}(q) \equiv \frac{|\Pi_{1,2}(0,q\chi)|}{|l^2|_{\rm em}} \sim \frac{\alpha (q\chi)^{2/3}}{(q^2\chi/(1-q))^{2/3}} = \alpha\left(\frac{1-q}{q^2}\right)^{1/3}.$$
  Remarkably, **$\chi$ cancels out identically**! Thus $g_{\rm eff}(q)$ reaches $\mathcal{O}(1)$ only for $q \lesssim q_* \equiv \alpha^{3/2} \approx 6.2\times 10^{-4}$ (independent of $\chi$, provided $\chi \gg \alpha^{-3/2}$). Although bubble-chain dressing modifies $dW/dq$ by $\mathcal{O}(1)$ across $q \lesssim q_*$, the phase-space integral of $q^m \cdot q^{-2/3}\,dq$ over $[0, \alpha^{3/2}]$ yields only
  $$\frac{\delta I_m^{(\rm B)}}{I_m^{(0)}} \sim \left(\alpha^{3/2}\right)^{m + 1/3} = \alpha^{\frac{3m+1}{2}} = \begin{cases} \mathcal{O}(\alpha^2) \approx 5\times 10^{-5} & (m=1), \\ \mathcal{O}(\alpha^{7/2}) \approx 3\times 10^{-8} & (m=2), \end{cases}$$
  completely **independent of $\chi$ and $g$**.

- **Region C (Hard recoil, $q = \mathcal{O}(1)$):** Rescaling the virtuality integration variable as $l^2 = y\,m^2\chi^{2/3}$ ($y \in (-\infty,\infty)$) gives, as $\chi \to \infty$ at fixed $(y,q)$:
  $$t_0 = \frac{(1-q)^{1/3}}{q^{4/3}}\,y + \mathcal{O}(\chi^{-2/3}), \qquad \zeta = -\frac{y}{v^{1/3} q^{2/3}} + \mathcal{O}(\chi^{-2/3}), \qquad \frac{\Pi_{1,2}(y\chi^{2/3}, q\chi)}{m^2\chi^{2/3}} \longrightarrow \alpha\,\tilde{\pi}_{1,2}(y,q),$$
  and inside $\Pi_0 = l^2\widehat{\Pi}$, the vacuum-subtraction logarithm $\frac{2}{3}\ln(v/(q\chi))$ is strictly independent of $l^2$! Therefore $\widehat{\Pi}(y\chi^{2/3}, q\chi) = \mathrm{Re}\,\widehat{\Pi}(0,q\chi) + \widehat{\Pi}_{\rm sub}(y,q)$, where $\mathrm{Re}\,\widehat{\Pi}(0,q\chi) \simeq \frac{2\alpha}{9\pi}\ln(q\chi) + \mathcal{O}(\alpha)$ is the universal 1-loop QED UV running coupling and $\widehat{\Pi}_{\rm sub}(y,q) = \mathcal{O}(\alpha)$ is **strictly independent of $\chi$**. Factoring $Z(\chi) \equiv [1 - \mathrm{Re}\,\widehat{\Pi}(0,\chi)]^{-1}$ out of $\rho_{1,2}(y\chi^{2/3}, q\chi)\,dl^2$ leaves a strictly $\chi$-independent perturbative $\mathcal{O}(\alpha)$ kernel! Integrating over $q \in (0,1)$ establishes:
  $$\frac{I_m^{\rm b\text{-}c}(\chi)}{I_m^{(0)}(\chi)} = Z(\chi) + \alpha\,c_m^{(\rm bc)} + \mathcal{O}\!\left(\alpha^{(3m+1)/2},\,\alpha^2\ln\chi,\,\chi^{-1/3}\right) \qquad (\forall m \ge 1).$$
  The exact bare large-$\chi$ moment ratios are $A_0 = \frac{14\Gamma(2/3)}{3^{7/3}} = 1.46050013$, $A_1/A_0 = \frac{16}{63}$, $A_2/A_0 = \frac{59}{378}$, $A_3/A_0 = \frac{19}{162}$, and the frozen-$Z$ bubble-chain constants converge cleanly to $c_1^{(\rm bc)} = +0.3201$, $c_2^{(\rm bc)} = +0.1037$, $c_3^{(\rm bc)} = +0.0864$.

- **Corollary (Spin-Asymmetry Shielding):** In Theorem 2, the initial-spin term in $-\mathcal{R}_{1,2}$ is proportional to $s\frac{u}{1+u}(\chi/u)^{1/3}\mathrm{Ai}(t_0) \propto q^{2/3}\chi^{1/3}$, carrying an extra factor of $q^{4/3}\chi^{-1/3}$ relative to the unpolarized $q^{-2/3}\chi^{2/3}$ term at small $q$. Hence the spin asymmetry $\Delta W_s = W_+ - W_-$ is suppressed in Region A by $\chi^{-4/3}$ and in Region B by $\alpha^{5/2}$, so $\Delta W_s^{\rm b\text{-}c}/\Delta W_s^{(0)} = Z(\chi) + \mathcal{O}(\alpha)$ is also shielded from $g$!

### 5. Unitary Finite-Pulse Master Equation & Sharp Validity Boundaries

In a finite plane-wave pulse with profile $F(\sigma)$ ($\chi(\sigma) = \chi_0 F(\sigma)$, dimensionless pulse length $T \equiv \alpha a_0$ for Sauter $F(\sigma) = \mathrm{sech}^2\sigma$, so Torgrimsson's classical parameter is $\rho \equiv \frac{2}{3}\alpha b_0 a_0^2 = \frac{2}{3} T \chi_0$), the C-odd **valence-electron distribution** $f_V(y,\sigma) \equiv f_{e^-}(y,\sigma) - f_{e^+}(y,\sigma)$ ($y = k\cdot P / b_0 \in [0,1]$) obeys the charge-conserving forward master equation:
$$\frac{\partial f_V(y,\sigma)}{\partial\sigma} = \int_y^1 \frac{dy'}{y'}\,K^{\rm b\text{-}c}\!\left(y',\frac{y'-y}{y'},\sigma\right) f_V(y',\sigma) - f_V(y,\sigma)\int_0^1 dq\,K^{\rm b\text{-}c}(y,q,\sigma),$$
with $f_V(y,-\infty) = \delta(1-y)$ and dressed kernel $K^{\rm b\text{-}c}(y,q,\sigma) = \frac{T}{\alpha y\chi_0}\frac{1}{(1-q)^2}\frac{dW^{\rm b\text{-}c}}{du}\!\left(y\chi_0 F(\sigma),\frac{q}{1-q}\right) > 0$. Because every pair-bubble cut creates a C-symmetric $(e^-, e^+)$ pair whose net charge density vanishes identically in $f_{e^-} - f_{e^+}$, the valence distribution satisfies exact unitarity $\int_0^1 f_V(y,\sigma)\,dy = 1$ without requiring an ad-hoc truncation of secondary cascades, while consistently accounting for recoil from both dressed single-photon emission and direct trident pair-assisted energy loss. (When $g \ll 1$, $K^{\rm b\text{-}c} \to K^{(0)}$ and this reduces identically to the unpolarized sector of Torgrimsson's master equation `2310.09863` Eq. (22) and to Landau–Lifshitz $\langle y\rangle_{\rm LL} = [1 + \rho\int F^2 d\sigma]^{-1}$ for $\chi_0 \ll 1$.)

**Conservative Moment-Preserving Discretization:** On nodes $0 = y_0 < y_1 < \dots < y_M = 1$ (log-clustered near $y=1$ down to $x_{\min} = \min(10^{-5}, 10^{-4}/\chi_0)$ to resolve the $\Delta y \sim 1/\chi_0$ soft recoil shoulder, plus linear bulk cells), we construct a strictly upper-triangular Metzler generator $Q(\sigma)$ ($Q_{jk} \ge 0$ for $j<k$, $Q_{kk} = -\sum_{j<k} Q_{jk}$) using piecewise-linear hat-function lumping onto bracketing nodes $(y_j, y_{j+1})$ for all interior states $k < M$ (preserving $\sum_j (y_k - y_j) Q_{jk} = \int_0^1 (q y_k) K_k\,dq$ **exactly** even when $\chi_0 \ll \Delta y$, eliminating sub-cell truncation!) and assigning all $q \in (0, x_{\min}]$ emissions from the elastic peak $k=M$ to $M-1$ (preserving $Q_{MM} = -W_{\rm tot}$ and $P_{\rm surv} = \exp(-\int W_{\rm tot}\,d\sigma)$ exactly). Sub-stepped Crank–Nicolson propagation $(I - \frac{h}{2}Q) p^{n+1} = (I + \frac{h}{2}Q) p^n$ with $h\max|Q_{kk}| \le 1$ is strictly positivity-preserving ($M$-matrix inverse $\ge 0$, $I + \frac{h}{2}Q \ge 0$), $O(M^2)$ via triangular back-substitution, and unitary to machine precision ($\le 1.2\times 10^{-15}$).

**Sharp Validity Boundaries & Uncontrolled Diagrams:**
1. *Local Constant-Field (CCF) validity of the bubble-chain kernel:* Standard 1-loop LCFA requires $a_0 \gg \max(1,\chi^{1/3})$. Inside the bubble-chain amplitude, the $\delta\mathcal{M}^{(\rm II)}$ region has formation phase $\Delta\phi_{\rm II} \sim \frac{\chi^{1/3}}{\alpha^{1/2} a_0}$ and $\delta\mathcal{M}^{(\rm III)}$ has $\Delta\phi_{\rm III} \sim \frac{1}{\alpha a_0}$ (`2003.06909` Table II). Requiring both to fit inside the pulse duration $\Delta\phi_{\rm pulse} \sim 1$ gives:
   $$a_0 \gg \alpha^{-1/2}\chi_0^{1/3} \approx 11.7\,\chi_0^{1/3}, \qquad T \equiv \alpha a_0 \Delta\phi_{\rm pulse} \gg 1.$$
2. *Incoherent-step / radiation-mitigated RN window:* The mean free phase between hard emissions is $\Delta\phi_{\rm rad} \sim \frac{\chi_0^{1/3}}{\alpha a_0} = \frac{\chi_0^{1/3}}{T}$. Requiring $O(1)$ hard emissions (so the electron is not completely radiatively depleted before peak field) gives the **radiation-mitigated RN window** $1 \ll T \lesssim \chi_0^{1/3}$, inside which $\Delta\phi_{\rm III}/\Delta\phi_{\rm rad} \sim \chi_0^{-1/3} \ll 1$ and $\Delta\phi_{\rm II}/\Delta\phi_{\rm rad} \sim \sqrt{\alpha} \approx 0.085 \ll 1$ remain cleanly separated from successive emissions!
3. *Breakdown of the photon bubble-chain truncation in $N_f = 1$ QED:* From the CCF loop hierarchy (`2203.00019` Table 1), the leading omitted dressed-fermion diagram (3-loop diagram (3e), $\mathcal{M}^{(3e)} \sim m^2\alpha^3\chi^{4/3}$) scales as $\mathcal{M}^{(3e)}/\mathcal{M}^{(0)} \sim \alpha^2\chi^{2/3} = \alpha g$ and $\mathcal{M}^{(3e)}/\delta\mathcal{M}^{(\rm III)} \sim \alpha\chi^{1/3} = \sqrt{\alpha}\,g^{1/2}$. Thus the photon bubble-chain truncation is quantitatively controlled up to $g \sim \mathcal{O}(10)$ ($\chi \lesssim 10^5$) and breaks down at $\chi \sim \alpha^{-3} \approx 2.6\times 10^6$ ($g \sim \alpha^{-1} \approx 137$), where dressed-fermion Dyson–Schwinger diagrams enter at $\mathcal{O}(1)$ alongside $\delta W^{(\rm III)} \sim W^{(0)}$. Higher-order ($\ge 2$-loop) 1PI vertex corrections also remain uncomputed in CCF QED and represent an explicit uncontrolled systematic for $N_f = 1$ (vanishing as $1/N_f$ in large-$N_f$ QED).

---

## Verification

All analytical identities, benchmarks, tables, and convergence checks are reproduced by the self-contained script `/workspace/submission/PC-001312/verify.py` (Python 3 + `numpy` + `scipy` only, zero network calls). Running `python3 /workspace/submission/PC-001312/verify.py` exited with code `0` in **231.1 s** with all assertions passing. Key verified outputs:

1. **Positivity, $Z=1$ Failure Witness, and Sum-of-Squares Identities (Section 1):**
   - At $\chi_l = 10, l^2 = 50\,m^2$: $\mathrm{Im}\,\Pi_1 = +5.085159\times 10^{-3}\,m^2 > 0$ (positivity violated), $\mathrm{Im}\,\Pi_0 = -1.261176\times 10^{-1}\,m^2$, $\mathrm{Im}\,\Sigma_1 = -1.210324\times 10^{-1}\,m^2 < 0$.
   - Exact crossing identity $\mathrm{Im}\,\Pi_0 + \mathrm{Im}\,\Pi_i = \mathrm{Im}\,\Sigma_i^{\rm SoS}$ across $l^2 \in [-50, 200]\,m^2$: max relative error $2.12\times 10^{-8}$.
   - Spin-resolved ($s=\pm 1$) off-shell brackets $-\mathcal{R}_{1,2}$ vs direct Airy $\tau$-quadrature: max relative error $9.87\times 10^{-9}$.
   - Airy Cauchy–Schwarz bound $\max_{x\in[-20,10]} |\mathrm{Ai}(x)|/\sqrt{P_0(x)P_2(x)/2} = 0.999951 \le 1$.

2. **Ritus 2-Loop Benchmark, Vacuum Cherenkov Limit, & Exact $C_{\rm exact}^{(\rm III)}$ (Section 2):**
   - At $\alpha = 10^{-7}$ ($g \le 10^{-3}$), $(W^{\rm b\text{-}c} - W^{(0)})/(\alpha^2\chi)$ vs Ritus Eq. (76): at $\chi = 10^6$, Ritus $= 1.10891$, Full $= 1.12609$ (diff $+0.01718$, subleading $\mathcal{O}(\ln\chi/\chi^{1/3})$), while omitting $W_L$ gives $1.06697$ (diff $-0.04194$, overshooting toward $-C_L = -0.06145$).
   - Ritus log coefficient $\frac{1}{2\pi\alpha}\int_0^\infty \frac{d\chi_l}{\chi_l^2}(-\mathrm{Im}(\Pi_1+\Pi_2)) = 0.1990910$ vs $\frac{13}{12\pi\sqrt{3}} = 0.1990910$ (relative error $1.07\times 10^{-12}$).
   - Euler–Heisenberg Cherenkov limit at $\chi_l = 0.05$: $J_1 = 0.000708$ vs $\frac{2}{45\pi}(0.05) = 0.000707$; $J_2 = 0.001239$ vs $\frac{7}{90\pi}(0.05) = 0.001238$.
   - MMF (2020) Eq. (47): $-\mathrm{Im}\,C_1^{\rm MMF} = 0.472062$, $-\mathrm{Im}\,C_2^{\rm MMF} = 0.702674$, $-\mathrm{Im}\,C^{\rm MMF} = 1.174736$ (paper printed `1.18`), $\mathrm{Re}\,C^{\rm MMF} = -0.103903$.
   - Exact cutoff-free $C_{\rm exact}^{(\rm III)}(\alpha) = \mathbf{1.368813}$ ($C_1 = 0.518052$, $C_2 = 0.788835$, $C_L = 0.061446$, UV tail $= 0.000481$; **$+16.52\%$** above MMF Eq. (47)).

3. **Kinematic Infrared Shielding Table — Full-$Z$, Frozen-$Z$, & Spin Asymmetries (Section 3):**

| $\chi$ | $g = \alpha\chi^{2/3}$ | $\delta W/W_0$ | $\delta I_1/I_{1,0}$ (full $Z$) | $\delta I_2/I_{2,0}$ (full $Z$) | $Z(\chi)-1$ | $c_1^{(\rm bc)}$ (frozen $Z$) | $c_2^{(\rm bc)}$ (frozen $Z$) | $\delta(\Delta W_s)/\Delta W_{s,0}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $1$ | $0.01$ | $+0.004\%$ | $+0.008\%$ | $+0.010\%$ | $+0.000\%$ | — | — | — |
| $10$ | $0.03$ | $+0.043\%$ | $+0.045\%$ | $+0.037\%$ | $+0.119\%$ | — | — | — |
| $100$ | $0.16$ | $+0.346\%$ | $+0.175\%$ | $+0.135\%$ | $+0.238\%$ | $+0.1420$ | $+0.0696$ | $+0.021\%$ |
| $1\,600$ | $1.00$ | $+2.231\%$ | $+0.383\%$ | $+0.288\%$ | $+0.381\%$ | $+0.2446$ | $+0.0929$ | $+0.084\%$ |
| $5\,000$ | $2.13$ | $+4.263\%$ | $+0.461\%$ | $+0.350\%$ | $+0.440\%$ | — | — | — |
| $20\,000$ | $5.38$ | $+8.844\%$ | $+0.549\%$ | $+0.424\%$ | $+0.511\%$ | $+0.2936$ | $+0.1007$ | $+0.187\%$ |
| $10^5$ | $15.72$ | $+19.391\%$ | $+0.643\%$ | $+0.509\%$ | $+0.594\%$ | — | — | — |
| $10^6$ | $72.97$ | $+54.032\%$ | $+0.770\%$ | $+0.630\%$ | $+0.713\%$ | $+0.3167$ | $+0.1034$ | $+0.380\%$ |
| $10^8$ | $1572.17$ | $+303.219\%$ | $+1.014\%$ | $+0.872\%$ | $+0.951\%$ | $+0.3201$ | $+0.1037$ | — |

4. **Finite Sauter Pulse $F(\sigma)=\mathrm{sech}^2\sigma$ Benchmarks (Section 4):**
   - **Classical LL & Torgrimsson (2024) NLO ($\chi_0 = 0.01, \rho = 1.0$):** Exact LL $\langle y\rangle = 0.428571$; Torgrimsson NLO $\langle y\rangle = 0.435112$, $\sigma_{\rm LO} = 0.026724$; our lumped solver gives $\langle y\rangle = 0.434345$ ($N=300$) and $0.434646$ ($N=500$, $\sigma = 0.028078$), Richardson $1/N\to 0$ gives $\langle y\rangle = 0.435096$ (diff $-1.5\times 10^{-5}$), unitarity error $1.22\times 10^{-15}$, $\min p = 5.57\times 10^{-199} > 0$, LCFA reduction $|\text{bc}-\text{bare}| = 0.00$.
   - **Ritus–Narozhny Finite Sauter Pulse ($T = \frac{1}{2}\chi_0^{1/3}$; 2D spline max off-grid error $7.74\times 10^{-3}$; grid convergence $N=180\to 260$ gives rel diff $5.68\times 10^{-4}$ in $P_{\rm surv}$ and $3.77\times 10^{-6}$ in $\langle y\rangle$ at $\chi_0 = 1600$, and $1.77\times 10^{-3}$ / $4.02\times 10^{-5}$ at $\chi_0 = 10^6$):**

| $\chi_0$ | $g_0$ | $T$ | $P_{\rm surv}^{(0)}$ | $P_{\rm surv}^{\rm b\text{-}c}$ | $\delta P_{\rm surv}/P_{\rm surv}^{(0)}$ | $\langle y\rangle_0$ | $\langle y\rangle_{\rm b\text{-}c}$ | $\delta\langle y\rangle/\langle y\rangle_0$ | $\langle y\rangle_Z$ | $\sigma_0$ | $\sigma_{\rm b\text{-}c}$ | Soft shoulder ($0\to \text{b-c}$) | Unitarity err |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $10$ | $0.03$ | $1.08$ | $0.21212$ | $0.21204$ | $-0.04\%$ | $0.76001$ | $0.75994$ | $-0.009\%$ | $0.75991$ | $0.28644$ | $0.28646$ | $0.20876 \to 0.20870$ | $4.44\times 10^{-16}$ |
| $100$ | $0.16$ | $2.32$ | $0.16980$ | $0.16916$ | $-0.38\%$ | $0.66239$ | $0.66205$ | $-0.053\%$ | $0.66196$ | $0.34608$ | $0.34608$ | $0.17145 \to 0.17132$ | $3.33\times 10^{-16}$ |
| $1\,600$ | $1.00$ | $5.85$ | $0.15519$ | $0.15098$ | $-2.71\%$ | $0.61845$ | $0.61749$ | $-0.155\%$ | $0.61755$ | $0.36836$ | $0.36832$ | $0.08957 \to 0.09087$ | $4.44\times 10^{-16}$ |
| $5\,000$ | $2.13$ | $8.55$ | $0.15325$ | $0.14512$ | $-5.31\%$ | $0.61194$ | $0.61072$ | $-0.199\%$ | $0.61084$ | $0.37152$ | $0.37147$ | $0.05755 \to 0.06034$ | $6.66\times 10^{-16}$ |
| $20\,000$ | $5.38$ | $13.57$ | $0.15207$ | $0.13544$ | $-10.94\%$ | $0.60782$ | $0.60630$ | $-0.249\%$ | $0.60649$ | $0.37353$ | $0.37348$ | $0.03258 \to 0.03811$ | $2.22\times 10^{-16}$ |
| $10^6$ | $72.97$ | $50.00$ | $0.15126$ | $0.07175$ | $-52.57\%$ | $0.60483$ | $0.60257$ | $-0.373\%$ | $0.60285$ | $0.37505$ | $0.37504$ | $0.00838 \to 0.03040$ | $2.22\times 10^{-16}$ |

---

## Sources

All sources listed below were directly downloaded and inspected in full (arXiv LaTeX sources / published text):

1. K. Poder, M. Tamburini, G. Sarri, A. Di Piazza et al., *Experimental signatures of the quantum nature of radiation reaction in the field of an ultra-intense laser*, Phys. Rev. X **8**, 031004 (2018), <https://arxiv.org/abs/1709.01861> (listed in problem statement alongside Cole et al., PRX 2018).
2. A. A. Mironov, S. Meuren, and A. M. Fedotov, *Resummation of QED radiative corrections in a strong constant crossed field*, Phys. Rev. D **102**, 053005 (2020), <https://arxiv.org/abs/2003.06909> (also quoting Ritus 1972 Eq. (76) as Eq. (28)).
3. A. Di Piazza and M. A. Lopez-Lopez, *One-loop vertex correction in a plane wave*, Phys. Rev. D **102**, 076018 (2020), <https://arxiv.org/abs/2006.15370>.
4. T. Heinzl, A. Ilderton, and B. King, *Classical resummation and breakdown of strong-field QED*, Phys. Rev. Lett. **127**, 061601 (2021), <https://arxiv.org/abs/2101.12111>.
5. G. Torgrimsson, *Resummation of quantum radiation reaction in plane waves*, Phys. Rev. Lett. **127**, 111602 (2021), <https://arxiv.org/abs/2102.11346>.
6. T. Podszus and A. Di Piazza, *First-order strong-field QED processes including the damping of particle states*, Phys. Rev. D **104**, 016014 (2021), <https://arxiv.org/abs/2103.14637>.
7. G. Torgrimsson, *Resummation of quantum radiation reaction and induced polarization*, New J. Phys. **23**, 065001 (2021), <https://arxiv.org/abs/2105.02220>.
8. A. A. Mironov and A. M. Fedotov, *Structure of radiative corrections in a strong constant crossed field in the bubble-chain approximation*, Phys. Rev. D **105**, 033005 (2022), <https://arxiv.org/abs/2109.00634>.
9. F. Karbstein, *Large $N$ external-field quantum electrodynamics*, Phys. Rev. D **105**, 036003 (2022), <https://arxiv.org/abs/2109.04823>.
10. A. Fedotov, A. Ilderton, F. Karbstein, B. King, D. Seipt, H. Taya, and G. Torgrimsson, *Advances in QED with intense background fields*, Phys. Rep. **1010**, 1–138 (2023), <https://arxiv.org/abs/2203.00019>.
11. T. Podszus, V. Dinu, and A. Di Piazza, *Nonlinear Compton scattering and nonlinear Breit-Wheeler pair production including the damping of particle states*, Phys. Rev. A **105**, 052208 (2022), <https://arxiv.org/abs/2206.10345>.
12. G. Torgrimsson, *Resummation of the $\alpha$ expansion for nonlinear pair production*, Phys. Rev. D **107**, 016019 (2023), <https://arxiv.org/abs/2207.05031>.
13. I. Yu. Kostyukov, E. N. Nerush, A. A. Mironov, and A. M. Fedotov, *Short-term evolution of electron wave packet in a constant crossed field with radiative corrections*, <https://arxiv.org/abs/2306.09932>.
14. G. Torgrimsson, *Quantum radiation reaction spectrum of electrons in plane waves*, Phys. Rev. D **109**, 056002 (2024), <https://arxiv.org/abs/2310.09863>.
15. G. Torgrimsson, *Quantum radiation reaction: Analytical approximations and obtaining the spectrum from moments*, <https://arxiv.org/abs/2404.04152>.
16. M. Pouyez, T. Grismayer, M. Grech, and C. Riconda, *Kinetic structure of strong-field QED showers in crossed electromagnetic fields*, Phys. Rev. Lett. **134**, 135001 (2025), <https://arxiv.org/abs/2411.03377>.
17. G. Sarri, B. King, T. Blackburn, A. Ilderton et al., *Input to the European Strategy for Particle Physics: Strong-Field Quantum Electrodynamics*, Eur. Phys. J. Plus **140**, 1151 (2025), <https://arxiv.org/abs/2504.02608>, <https://doi.org/10.1140/epjp/s13360-025-07057-7>.
18. T. G. Blackburn, B. King, and M. Samuelsson, *Revealing signals of higher-order nonlinear showers in particle-laser collisions*, Phys. Rev. A **113**, 043109 (2026), <https://arxiv.org/abs/2510.08679>.
19. Y. V. Selivanov, A. A. Mironov, A. I. Alexeenko, and A. M. Fedotov, *Cutting rules in strong field QED with application to trident pair production*, <https://arxiv.org/abs/2605.12479> (May 2026).

---

## Comparison with known results

- **Earlier Physics Commons submissions:** A direct audit of `OpenRSI-Foundation/physics-commons` (checked 2026-12-27 across queries for `PC-1312`, `PC-001312`, `"PC-1312"`, and `1312 in:title`) confirms **0 prior submissions** for PC-001312 / PC-1312.
- **Comparison with published literature (through Dec 2026):**

| Reference | Loop / Resummation Scope | Unitary Finite-Pulse Spectrum? | Asymptotic $\alpha^2\chi$ Coeff. | Recoil Moments ($m \ge 1$) / Key Advance Here |
|---|---|---|---|---|
| **Torgrimsson** (`2102.11346`, `2310.09863`, `2404.04152`) | All-order pulse length $T$ with **bare 1-loop** LCFA kernels ($\alpha\chi^{2/3} \ll 1$) | Yes (bare 1-loop); reproduces LL & NLO | None ($\mathcal{O}(\alpha)$ only) | Our framework reduces identically to Torgrimsson for $g \ll 1$ and extends it unitarily to all-order bubble-chain kernels |
| **Mironov–Meuren–Fedotov** (`2003.06909`, `2109.00634`) | All-order $r$-bubble **1PI self-energy** in infinite CCF, $Z=1$ ($\Pi_0=0$), single-pole cutoff | No (1PI amplitude violates unitarity if used naively; `2101.12111`) | $-\mathrm{Im}\,C_{\rm MMF} = 1.1747$ (printed `1.18`) | We prove $Z=1$ violates Källén–Lehmann positivity for $l^2>4m^2$, derive exact cutoff-free $C_{\rm exact}^{(\rm III)} = \mathbf{1.3688}$ ($+16.52\%$, incl. $C_L=0.06145$ & vacuum Cherenkov), and extract the full differential recoil rate |
| **Podszus–Dinu–Di Piazza** (`2103.14637`, `2206.10345`) | 1-loop external-line damping (narrow-width $\chi \sim 1$) | Single-emission damping only | None | Our master equation handles arbitrary multi-emission cascades and broad unstable-photon spectral functions at $g \gtrsim 1$ |
| **Pouyez et al.** (`2411.03377`), **Blackburn et al.** (`2510.08679`) | Coupled $(e^-,e^+,\gamma)$ showers using **bare tree-level** NLC/NBW rates | Yes (bare rates only) | None | We incorporate all-order radiative bubble-chain corrections into the valence-electron master equation and prove Kinematic Infrared Shielding of bulk moments |
| **Selivanov–Mironov–Alexeenko–Fedotov** (`2605.12479`, May 2026) | Veltman cutting rules in plane waves at **2-loop perturbative order** only | No (leaves all-order bubble-chain cutting open in §VIII) | Perturbative 2-loop only | We explicitly solve their §VIII open problem via Theorems 1–3 (pinch-free positive all-order spectral cutting rules for unstable dressed photons) |
| **This work (PC-001312)** | All-order photon bubble chain + all-order finite-pulse multiple emissions (exact in large-$N_f$ SFQED) | **Yes** ($|\sum p - 1| \le 1.2\times 10^{-15}$, $p \ge 0$, exact LL & Torgrimsson limits) | **$C_{\rm exact}^{(\rm III)} = 1.368813$** ($+16.52\%$ over MMF Eq. (47)) | **Kinematic Infrared Shielding Theorem** ($\delta I_m/I_m = Z(\chi)-1 + \alpha c_m^{(\rm bc)}$ vs $+303\%$ in $W$ at $g=1572$); sharp scale-separated pulse observables ($-52.6\%$ in $P_{\rm surv}$, $3.63\times$ ultra-soft shoulder, $-0.37\%$ in $\langle y\rangle$ at $g_0=73$); explicit diagram (3e) breakdown scale $\chi \sim \alpha^{-3}$ |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-029 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
