## Result

For an energetic electron ($p^2 = m^2$, $\eta = k\cdot p / m^2$) crossing a smooth, finite, non-unipolar plane-wave laser pulse $e\bm{A}_\perp(\varphi)/m = \xi\bm{\psi}_\perp(\varphi)$ ($\varphi = k\cdot x$, $\bm{\psi}_\perp(\pm\infty)=0$, phase duration $\Phi$, integrated intensity invariant $W_\psi \equiv \int_{-\infty}^\infty |\bm{\psi}_\perp(\varphi)|^2\,d\varphi < \infty$), consider the benchmark inclusive observable $P_{\rm inc}(\mathcal{I})$: the probability to observe at least one photon of momentum $q$ with lightfront momentum fraction $s = k\cdot q/(k\cdot p)$ in a fixed nonzero interval $\mathcal{I} = [s_1, s_2] \subset (0, 1)$, inclusive over all unobserved radiation (noting that for $s_1 \ge 1/2$, lightfront momentum conservation enforces $P_{\rm inc}(\mathcal{I}) \equiv N_{\rm inc}(\mathcal{I}) = \int_{s_1}^{s_2} ds\, dN_\gamma/ds$ to all orders in $\alpha$).

When $\chi = \xi\eta \gg 1$ outside the locally constant field approximation (LCFA), the constant-crossed-field (CCF) Ritus–Narozhny parameter $g_{\rm RN} = \alpha\chi^{2/3}$ ceases to control the Furry expansion, and intensity $\xi$ and energy $\eta$ control successive orders in $\alpha$ through **distinct physical mechanisms and expansion parameters** across four regimes in the $(\xi, \eta)$ plane:

1. **LCFA-boundary regime ($\xi,\eta \to \infty$ at fixed $\lambda \equiv \eta/\xi^2 = \mathcal{O}(1)$, so $\chi = \lambda\xi^3 \to \infty$):**
   - **$\mathcal{O}(\alpha)$ universal collinear transition-radiation theorem (NLC, NBW, and 1-loop mass/polarization operators):** Even with zero net transverse kick ($\Delta\bm{p}_\perp = 0$), the ponderomotive lightfront phase shift across the finite pulse produces a universal collinear logarithm ($\rho_\perp \in [1, \min(\xi, \eta/\xi)]$) for both differential nonlinear Compton (NLC) and nonlinear Breit–Wheeler (NBW):
     $$\frac{dP_{\rm NLC}^{(1)}}{ds} = \frac{\alpha}{\pi}\frac{1+(1-s)^2}{s}\left[1 - \cos\!\left(\frac{u W_\psi}{2\lambda}\right)\right]\ln(\xi^2) + \alpha\,\mathcal{C}_{\rm NLC}(\lambda, s; [\bm{\psi}_\perp]) + \mathcal{O}(\xi^{-2}\ln\xi),$$
     $$\frac{dP_{\rm NBW}^{(1)}}{dv} = \frac{\alpha}{\pi}\left[v^2 + (1-v)^2\right]\left[1 - \cos\!\left(\frac{W_\psi}{2\lambda_\gamma v(1-v)}\right)\right]\ln(\xi^2) + \alpha\,\mathcal{C}_{\rm NBW}(\lambda_\gamma, v; [\bm{\psi}_\perp]) + \mathcal{O}(\xi^{-2}\ln\xi),$$
     where $u = s/(1-s)$ and $\lambda_\gamma = \eta_\gamma/\xi^2 = s\lambda$. The same $\alpha\ln(\xi^2)$ scaling governs **both real (dispersive) and imaginary (absorptive) parts** of the 1-loop polarization operator $P_{e,b}(q)$ and mass operator $M(p)$:
     $$-\frac{1}{m^2\eta_\gamma}\frac{dP_{e,b}(q)}{dv} = \frac{\alpha}{\pi}\left[v^2+(1-v)^2\right]\left[\sin\!\left(\frac{W_\psi}{2\lambda_\gamma v(1-v)}\right) - i\left(1 - \cos\!\left(\frac{W_\psi}{2\lambda_\gamma v(1-v)}\right)\right)\right]\ln(\xi^2) + \mathcal{O}(\alpha),$$
     with an exact cancellation of $\ln^2(\xi^2)$ in $\operatorname{Re} P_{e,b}$ and $\operatorname{Re} M$. At the exact **destructive-interference zeros** $u W_\psi/(2\lambda) = 2\pi k$ ($k\in\mathbb{Z}_{>0}$) for NLC and $W_\psi/(2\lambda_\gamma v(1-v)) = 2\pi k$ for NBW, the $\alpha\ln(\xi^2)$ term vanishes identically. Integrating over $s$ (or $v$) yields convergent pulse-universal coefficients $\mathcal{A}_{\rm NLC}(w)$ and $\mathcal{A}_{\rm NBW}(w_\gamma)$ depending on the pulse only through $w = W_\psi/(2\lambda) = \xi^2 W_\psi/(2\eta)$. Away from destructive zeros, the fixed-$s$ collinear logarithm opens once $\eta \gg \xi$ (with argument $\ln[\eta^2/(u^2\xi^2)]$) and dominates local LCFA ($\sim\alpha\lambda^{-1/3}$) whenever $\lambda^{1/3}\ln[\eta^2/(u^2\xi^2)] \gg 1$, tightening the fixed-$s$ LCFA validity condition from $\eta \ll \xi^2$ to $\eta \ll \xi^2 / \ln^3(\xi^2)$.
   - **$\mathcal{O}(\alpha^2)$ radiative corrections to $P_{\rm inc}(\mathcal{I})$ at $\lambda = \mathcal{O}(1)$:** Outgoing-electron 1-loop damping cancels post-emission real radiation in $N_{\rm inc}^{(2)}(\mathcal{I})$ (up to an explicit double-occupancy subtraction in $P_{\rm inc}^{(2)}$ if $s_1 < 1/2$), whereas incoming-electron damping/recoil, uncompensated outgoing-photon NBW attenuation (`radpol`), and the 1-loop dispersive phase shift $\delta\Phi^{(1)}(s) = \delta\Phi_e^{(1)}(1) - \delta\Phi_e^{(1)}(1-s) - \delta\Phi_\gamma^{(1)}(s)$ in the coherent pre-/post-pulse collinear interference amplitude $\mathcal{M}_{\rm col} \propto \tilde\rho^{-1}[e^{i\Delta\Phi_0(s)}S_e(1) - S_e(1-s)S_\gamma(s)]$ all scale as:
     $$\frac{\delta P_{\rm 1PR+disp}^{(2)}(\mathcal{I})}{P^{(1)}(\mathcal{I})} = \mathcal{O}\!\left(\alpha\ln(\xi^2)\right),$$
     and lift destructive-interference zeros by $\mathcal{O}(\alpha^3\ln^3(\xi^2))$. Thus hard-sector ($s = \mathcal{O}(1)$) cascades and external-leg dressings are governed at $\mathcal{O}(\alpha^n)$ by the logarithmic parameter $g_{\rm col}(\xi) = \alpha\ln(\xi^2)$.
   - **Exact finite-pulse saturation of multi-loop $r$-bubble chains ($\mathcal{O}(\alpha^{r+1})$ in $T_{\rm bub}^{(r+1)}(p)$, $\mathcal{O}(\alpha^{r+2})$ in $P_{\rm inc}(\mathcal{I})$):** Solving the exact lightfront Dyson equation for $r$ local polarization-bubble insertions along a soft virtual photon ($s_l \sim 1/\chi$, $\chi_l = s_l\chi = \mathcal{O}(1)$) in a finite plane wave of duration $\Phi$ with $\xi\Phi \gg 1$ yields the exact $(r+1)$-loop $r$-bubble electron forward scattering amplitude $T_{\rm bub}^{(r+1)}(p)$. Whereas in a CCF ($\eta \ll \Phi^{3/2}\xi^{1/2}$) the outer formation phase $\Delta\varphi_{\rm ext}^{\rm CCF} \sim \chi^{2/3}/\xi = \eta^{2/3}/\xi^{1/3} \ll \Phi$ gives Mironov–Fedotov scaling $T_{\rm CCF}^{(r+1)} \propto \alpha(\xi\Phi/\chi^{2/3})(\alpha\chi^{2/3})^r$ ($r \ge 2$), for all $\eta \gg \Phi^{3/2}\xi^{1/2}$ (Regimes II, III, and $\xi \gg 1$ inside IV) the finite pulse caps the inter-bubble support at $\Phi$ and produces the exact asymptotic formula for every $r \ge 2$:
     $$T_{\rm bub}^{(r+1)}(\xi,\eta; [\psi]) = -\frac{i\alpha}{2\pi r!}\,(\alpha\xi)^r\left[\mathcal{I}_r[\psi]\,\ln\!\left(\frac{2\xi\eta^2}{\Phi}\right) + \mathcal{J}_r[\psi]\right]\big(1 + o(1)\big),$$
     where $\mathcal{I}_r[\psi] \equiv \int_0^\infty \frac{d\chi_l}{\chi_l}\sum_{j=1}^2\big(-i\mathcal{B}_j(\chi_l;[\psi])\big)^r \propto \Phi^r$ with $\mathcal{B}_j(\chi_l;[\psi]) = \frac{1}{2\chi_l}\int_{-\infty}^\infty d\varphi\,\Pi_j^{\rm CCF}(0,\chi_l|\psi'(\varphi)|)/(\alpha m^2)$. Furthermore, by an **exact Kramers–Kronig causality sum rule**, $\operatorname{Im}\mathcal{I}_r[\psi] \equiv 0$ identically for every $r \ge 1$ and every smooth pulse shape: thus $\mathcal{I}_r[\psi] \in \mathbb{R}$ (with alternating signs $(-1)^r$), the $\ln(2\xi\eta^2/\Phi)$ enhancement is **purely imaginary** (resumming unitarily into the optical-depth factor $1 - \operatorname{Re}e^{-i\bar\Psi_j}$), and $\operatorname{Re} T_{\rm bub}^{(r+1)} = \mathcal{O}(\frac{\alpha}{r!}(\alpha\xi\Phi)^r)$ is $\eta$-independent at leading order (so the leading dispersive phase difference $\operatorname{Re}[T_{\rm bub}^{(r+1)}(\eta) - T_{\rm bub}^{(r+1)}((1-s)\eta)]$ cancels at leading order). The bubble-chain expansion parameter therefore saturates continuously from CCF to finite pulse as
     $$g_{\rm bub}(\xi,\eta,\Phi) \sim \begin{cases} \alpha\chi^{2/3} = \alpha(\xi\eta)^{2/3}, & \eta \ll \Phi^{3/2}\xi^{1/2},\\ \alpha\xi\Phi, & \eta \gg \Phi^{3/2}\xi^{1/2}. \end{cases}$$
     In $P_{\rm inc}(\mathcal{I})$ at $\lambda = \mathcal{O}(1)$, inclusive soft trident cancels virtual absorptive damping up to $\mathcal{O}(1/\chi)$, while the absorptive damping asymmetry $\operatorname{Im}[T_{\rm bub}^{(r+1)}(\eta)-T_{\rm bub}^{(r+1)}((1-s)\eta)] = -\frac{\alpha}{\pi r!}(\alpha\xi)^r\mathcal{I}_r[\psi]\ln[1/(1-s)]$ and coherent radiative trident ($e^- \to [e^-+\gamma(s\in\mathcal{I})]+e^+e^-$ with soft pair $\chi_{\rm pair}\sim 1$ plus $r-1$ bubbles) enter at $\mathcal{O}(\alpha^3)$ with $P_{\rm RT}^{(3)}(\mathcal{I}) \sim \alpha^3\xi\Phi$ (relative correction $\sim \alpha^2\xi\Phi/\ln(\xi^2)$) and advance by $g_{\rm bub} \sim \alpha\xi\Phi$ per additional bubble. Consequently, at $\lambda = \mathcal{O}(1)$ the bubble-chain and collinear sectors satisfy the strict hierarchy $\alpha\ln(\xi^2) \ll \alpha\xi\Phi \ll \alpha\chi^{2/3} = \alpha\lambda^{2/3}\xi^2$: **bubble-chain perturbation theory** does not break down at $\alpha\chi^{2/3}\sim 1$, surviving up to $\alpha\xi\Phi \sim 1$; **conditionally** on uncomputed non-bubble 1PI diagrams (crossed-photon, rainbow, and vertex-ladder graphs) not parametrically exceeding $\alpha\xi\Phi$, full Furry perturbation theory likewise survives up to $\alpha\xi\Phi \sim 1$.

2. **Fixed-$\xi$, high-energy regime ($\eta \to \infty$ at fixed $\xi$, i.e. $\lambda = \eta/\xi^2 \to \infty$):**
   - **$\mathcal{O}(\alpha)$ tree benchmark:** $P^{(1)}(\mathcal{I}) = \frac{\alpha\xi^2 W_\psi}{2\eta}\int_{s_1}^{s_2} g(s)\,ds + \mathcal{O}(\alpha\xi^4\eta^{-2}\ln\eta)$ ($g(s)=1+\frac{s^2}{2(1-s)}$), falling as $1/\eta$ with **no $\ln\eta$** (unlike total NLC $\simeq \frac{\alpha\xi^2 W_\psi}{4\eta}\ln(2\eta)$, whose log comes solely from $1-s\sim 1/\eta$).
   - **$\mathcal{O}(\alpha^2)$ radiative corrections:** Field-induced 1PR leg-damping and incoherent cascade terms fall as $\delta P_{\rm 1PR+radpol}^{(2)}/P^{(1)} = \mathcal{O}(\alpha\frac{\xi^2}{\eta}\ln\eta)$, with leading outgoing-photon `radpol` attenuation $-\frac{\alpha\xi^2 W_\psi}{4\eta}\ln(\eta)\frac{\int_{s_1}^{s_2} ds\,g(s)/s}{\int_{s_1}^{s_2} ds\,g(s)}$ (from the exact phase-ordering identity $\int d\varphi\,\psi^2(\varphi)\int_\varphi^\infty d\varphi'\,\psi^2(\varphi') = \frac{1}{2}W_\psi^2$). **However**, contrary to naive extrapolations of 1-loop 2-point functions, the **dominant** $\mathcal{O}(\alpha^2)$ correction to $P_{\rm inc}(\mathcal{I})$ does **not** fall with $\eta$: coherent 1-step double Compton $e^- + \gamma_{\rm laser} \to e^- + \gamma_1(s\in\mathcal{I}) + \gamma_2$ re-opens the backward-Compton endpoint ($s_{\rm rem} = 1-s_1-s_2 \sim 1/(2\eta)$) via three uncompensated double-logarithmic channels (I: $\gamma_1\parallel p$, $\gamma_2$ backward; II: $\gamma_2\parallel p$, $\gamma_1$ backward; III: $\gamma_{\rm laser}\to e^-e^{*+}$ followed by $e^-e^{*+}\to\gamma_1\gamma_2$), producing a **$\xi$-independent double logarithm** with exact leading closed-form coefficient:
     $$\frac{\delta P_{\rm DC}^{(2)}(\mathcal{I})}{P^{(1)}(\mathcal{I})} = \frac{\alpha}{2\pi}\ln^2(2\eta)\,\frac{\left[\ln\frac{s}{1-s} - s\right]_{s_1}^{s_2}}{\int_{s_1}^{s_2} ds\,g(s)} + \mathcal{O}(\alpha\ln\eta).$$
     (Soft-collinear Sudakov double logarithms in virtual 1-loop Compton cancel against soft real emission by KLN.)
   - **$\mathcal{O}(\alpha^3)$ power-law overtaking via $t$-channel photon exchange (exact closed-form impact-factor spectrum):** Coherent radiative trident $e^- + \gamma_{\rm laser} \to [e^- + \gamma(s\in\mathcal{I})] + [e^+e^-]$ proceeds via $t$-channel spin-1 exchange between the exact gauge-invariant lowest-order QED impact factors $\frac{d\Phi_{e\to e\gamma}}{ds}(\bm{l}_\perp^2, s)$ and $\Phi_{\gamma\to e^+e^-}(\bm{l}_\perp^2)$. Both impact factors vanish as $\mathcal{O}(\bm{l}_\perp^2)$ at $\bm{l}_\perp \ll m$ (reproducing the exact Bethe–Heitler bremsstrahlung and pair-production coefficients) and **grow logarithmically** as $\ln(\bm{l}_\perp^2/m^2)$ at $\bm{l}_\perp \gg m$; the transverse-momentum integral $\frac{1}{4\pi^2}\int \frac{d^2\bm{l}_\perp}{(\bm{l}_\perp^2 + l_{\min}^2)^2}\frac{d\Phi_{e\to e\gamma}}{ds}\Phi_{\gamma\to e^+e^-}$ (with inelastic $l_{\min}^2 = \frac{(M_{e\gamma}^2-m^2)M_{ee}^2}{2\nu\eta m^2} \propto \eta^{-1}$) still converges UV- and IR-finitely at $l_\perp \sim m$ to an **exact closed-form $\eta$-independent** differential cross section:
     $$\frac{d\sigma_{\rm RT}}{ds}(\eta\to\infty) = \frac{\alpha^4}{6\pi m^2 s}\left[(1-s)\big(35\,\zeta(3) + 14\big) + s^2\big(35\,\zeta(3) - 4\big)\right] \equiv \frac{\alpha^4}{m^2}\,C_{\rm RT}(s).$$
     Inserting this into the exact single-laser-photon flux gives $P_{\rm RT}^{(3)}(\mathcal{I}) = \frac{\alpha^3\xi^2}{2\pi^2}[\int_0^\infty d\nu\,\nu\,|\tilde\psi(\nu)|^2] C_{\rm RT}(\mathcal{I})\,\eta^0$ for $\xi \ll 1$ (and $P_{\rm RT}^{(3)}(\mathcal{I}) = \alpha^3 f_{\rm RT}(\xi,\mathcal{I})\,\eta^0$ for general fixed $\xi$, with $f_{\rm RT} \propto \xi\Phi$ at $\xi\gg 1$). Relative to tree-level Compton $P^{(1)}(\mathcal{I}) \propto \alpha\xi^2/\eta$, this $\mathcal{O}(\alpha^3)$ correction **grows linearly with $\eta$** ($\sim \alpha^2\eta$ for $\xi \lesssim 1$), overtaking the $\mathcal{O}(\alpha)$ benchmark completely once $\eta \gtrsim \alpha^{-2}$.

| Regime ($\chi = \xi\eta \gg 1$) | Boundaries | Tree $P^{(1)}(\mathcal{I})$ | $\delta P_{\rm inc}^{(2)} / P^{(1)}$ | $\delta P_{\rm inc}^{(3)} / P^{(1)}$ | Multi-order scaling parameters |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **I. Deep CCF / RN** | $\eta \ll \Phi^{3/2}\xi^{1/2}$ | $\alpha \Phi \lambda^{-1/3}$ | $\alpha\Phi\lambda^{-1/3}$ (cascade/damping); $\alpha\chi^{1/3}\ln\chi$ (1PI/bub) | $(\alpha\Phi\lambda^{-1/3})^2$; $(\alpha\chi^{2/3})^2$ (bub) | $g_{\rm cas} = \alpha\Phi\lambda^{-1/3}$, $g_{\rm RN}^{\rm bub} = \alpha\chi^{2/3}$ (non-bubble 1PI open) |
| **II. Hybrid LCFA** | $\Phi^{3/2}\xi^{1/2} \ll \eta \ll \xi^2/\ln^3\xi^2$ | $\alpha\Phi\lambda^{-1/3} + \alpha A_{\log}\ln(\frac{\eta^2}{u^2\xi^2})$ | $\alpha\Phi\lambda^{-1/3}$ (cascade/damping) | $\alpha^2\xi\Phi / (\Phi\lambda^{-1/3})$ (bub/RT) | $g_{\rm cas} = \alpha\Phi\lambda^{-1/3}$, $g_{\rm bub} = \alpha\xi\Phi$ (saturated; non-bubble 1PI open) |
| **III. LCFA Boundary** | $\lambda = \eta/\xi^2 = \mathcal{O}(1)$, $\xi \to \infty$ | $\alpha A_{\log}(w)\ln(\xi^2) + \alpha\mathcal{C}(\lambda)$ | $\alpha\ln(\xi^2)$ (1PR, `radpol`, dispersion) | $\alpha^2\xi\Phi/\ln(\xi^2)$ (RT & bub); $(\alpha\ln\xi^2)^2$ | $g_{\rm col} = \alpha\ln(\xi^2) \ll g_{\rm bub} = \alpha\xi\Phi \ll \alpha\chi^{2/3}$ (full PT survival to $\alpha\xi\Phi\sim 1$ conditional on non-bubble 1PI) |
| **IV. High-Energy Non-LCFA** | Fixed $\xi$, $\eta \to \infty$ ($\lambda \to \infty$) | $\frac{\alpha\xi^2 W_\psi}{2\eta}\int_{\mathcal{I}} g(s)\,ds$ | $\alpha c_{\rm DL}(\mathcal{I})\ln^2(2\eta)$ (1-step DC, $\xi$-indep.); $\alpha\frac{\xi^2}{\eta}\ln\eta$ (1PR/`radpol`) | $\alpha^2\eta\,\frac{f_{\rm RT}(\xi,\mathcal{I})}{\xi^2}$ (exact $C_{\rm RT}(\mathcal{I})$ at $\xi\ll 1$, overtaking!) | Vacuum DGLAP $\alpha\ln\eta$, $t$-channel RT $\alpha^3\eta^0$, Cheng–Wu $(\alpha^2\ln\eta)^m$ |

## Claim

partial result

## Which open part

This addresses the remaining open question of **PC-007478** (*"When this product $\xi\eta$ is large outside the regime where the field can be treated as constant during formation, how do successive corrections in the fine-structure constant scale? For a benchmark observable take the probability to observe a photon of momentum $q$ in a specified nonzero interval of the emitted fraction $k\cdot q/(k\cdot p)$, inclusive over unobserved radiation. Determine how energy and intensity separately control the correction, both at fixed $\xi$ as $\eta$ increases and when $\eta/\xi^2$ is of order one near the boundary of the locally constant approximation"*):

- **Rigorously derived and numerically verified:**
  1. Leading $\mathcal{O}(\alpha)$ LCFA-boundary ($\lambda = \eta/\xi^2 = \mathcal{O}(1), \xi\to\infty$) asymptotic formulas (with exact closed-form $\ln(\xi^2)$ coefficients) for differential and integrated NLC, NBW, and both real and imaginary parts of the 1-loop polarization and mass operators in arbitrary smooth finite pulses, including destructive-interference zeros, exact $\ln^2(\xi^2)$ cancellation in the real parts, and crossover curves bridging LCFA ($\lambda \ll 1$) and high-energy Klein–Nishina ($\lambda \gg 1$).
  2. Leading $\mathcal{O}(\alpha)$, $\mathcal{O}(\alpha^2)$, and $\mathcal{O}(\alpha^3)$ scaling laws and real–virtual cancellation structure for $P_{\rm inc}(s_1, s_2)$ in Regime IV (fixed $\xi$, $\eta \to \infty$), including the exact double-logarithmic coefficient $c_{\rm DL}(s)$ of 1-step double Compton, the phase-ordering coefficient of outgoing-photon `radpol` attenuation, and the **exact derived & normalized QED impact factors** (including $\ln(\bm{l}_\perp^2/m^2)$ growth at $\bm{l}_\perp \gg m$ and direct 4×4 Dirac + Cheng–Wu normalization checks) yielding the exact closed-form $\eta$-independent radiative-trident cross section $C_{\rm RT}(s) = \frac{1}{6\pi s}[(1-s)(35\zeta(3)+14)+s^2(35\zeta(3)-4)]$.
  3. Leading $\mathcal{O}(\alpha^2)$ external-leg damping, `radpol`, and dispersive phase-shift scaling ($\sim \alpha\ln(\xi^2)$) at the LCFA boundary $\lambda = \mathcal{O}(1)$, together with an **explicit lightfront-QED derivation and full 2D $(\varphi_1,\varphi_2)$ numerical calculation of the finite-pulse $r$-bubble chain** $T_{\rm bub}^{(r+1)}(\xi,\eta;[\psi])$ for $r = 1, 2, 3, 4$, proving exact saturation of the bubble-chain parameter $g_{\rm bub}: \alpha\chi^{2/3} \to \alpha\xi\Phi$ across $\eta \sim \Phi^{3/2}\xi^{1/2}$ and an exact Kramers–Kronig causality theorem $\operatorname{Im}\mathcal{I}_r[\psi] \equiv 0$.
- **Explicitly remaining open (why the claim is `partial result`, not `full solution`, and why full Furry-perturbation-theory survival up to $\alpha\xi\Phi \sim 1$ is conditional):**
  1. Direct asymptotic evaluation of **non-bubble 1PI multi-loop diagrams** (such as the full 1-loop plane-wave vertex [Di Piazza & Lopez-Lopez 2020] and higher-loop crossed-photon, rainbow, and vertex-ladder graphs) at $\lambda = \mathcal{O}(1)$, $\xi \gg 1$ and in Regimes I–II. Our derivation establishes the exact scaling of the external-leg, dispersive, cascade, and **bubble-chain** sectors (where perturbation theory survives up to $\alpha\xi\Phi \sim 1$), and expects hard-vertex 1PI corrections to remain logarithmic by collinear factorization; however, because non-bubble 1PI multi-loop topologies remain open (just as in the CCF analysis of Mironov, Meuren & Fedotov `2003.06909`), the conclusion that **full Furry perturbation theory** survives up to $\alpha\xi\Phi \sim 1$ is explicitly **conditional** on non-bubble 1PI diagrams not parametrically exceeding $g_{\rm bub} \sim \alpha\xi\Phi$.
  2. Exact non-perturbative evaluation of the finite-$\xi$ radiative-trident coefficient $f_{\rm RT}(\xi, \mathcal{I})$ at intermediate $\xi = \mathcal{O}(1)$ (we prove exact closed-form $C_{\rm RT}(s)$ at $\xi \ll 1$ and $\eta^0$ scaling for arbitrary fixed $\xi$, with local-pair scaling $\propto \xi\Phi$ at $\xi \gg 1$).

## Derivation

### 1. Leading $\mathcal{O}(\alpha)$ LCFA-Boundary Theorem ($\lambda = \eta/\xi^2 = \mathcal{O}(1)$, $\xi \to \infty$)

Let a smooth, localized, non-unipolar plane-wave pulse have vector potential $e\bm{A}_\perp(\varphi)/m = \xi\bm{\psi}_\perp(\varphi)$ with $\bm{\psi}_\perp(\pm\infty) = 0$ and finite $W_\psi = \int_{-\infty}^\infty |\bm{\psi}_\perp(\varphi)|^2\,d\varphi$, $W_{\psi'} = \int_{-\infty}^\infty |\bm{\psi}'_\perp(\varphi)|^2\,d\varphi$. Define primitives $\bm{F}_1(\varphi) = \int_{-\infty}^\varphi \bm{\psi}_\perp(\varphi')\,d\varphi'$ and $F_2(\varphi) = \int_{-\infty}^\varphi |\bm{\psi}_\perp(\varphi')|^2\,d\varphi'$ (so $F_2(-\infty)=0$, $F_2(+\infty)=W_\psi$).

#### 1.1 Differential NLC and NBW in Transverse-Momentum Representation

In the exact Volkov $S$-matrix representation, introduce rescaled transverse momentum $\tilde{\bm{\rho}} \equiv \bm{\rho}_\perp/\xi$ (where $\bm{\rho}_\perp = (\bm{q}_\perp - s\bm{p}_\perp)/(sm)$ for NLC and $(\bm{p}'_\perp - v\bm{q}_\perp)/m$ for NBW), with $\lambda \equiv \eta/\xi^2$, $\lambda_\gamma \equiv \eta_\gamma/\xi^2 = s\lambda$, $u \equiv s/(1-s)$, $g(s) \equiv 1 + \frac{s^2}{2(1-s)}$, and $h(v) \equiv \frac{v^2+(1-v)^2}{2v(1-v)}$. Setting $\kappa_{\rm NLC} = \frac{u}{2\lambda}$ and $\kappa_{\rm NBW} = \frac{1}{2\lambda_\gamma v(1-v)}$, both exact spin-summed, polarization-averaged differential probabilities take the unified form:
$$\frac{dP_{\rm NLC}^{(1)}}{ds} = \frac{\alpha u}{4\pi^2\lambda^2}\int d^2\tilde{\bm{\rho}}\left[-\frac{1}{\xi^2}|I_0|^2 + g(s)\left(|\bm{I}_1|^2 - \operatorname{Re}(I_0^* I_2)\right)\right],$$
$$\frac{dP_{\rm NBW}^{(1)}}{dv} = \frac{\alpha}{4\pi^2\lambda_\gamma^2 v(1-v)}\int d^2\tilde{\bm{\rho}}\left[+\frac{1}{\xi^2}|I_0|^2 + h(v)\left(|\bm{I}_1|^2 - \operatorname{Re}(I_0^* I_2)\right)\right],$$
where $I_n(\tilde{\bm{\rho}}) = \int_{-\infty}^\infty d\varphi\,\bm{\psi}_\perp^n(\varphi)\,e^{i\Phi(\varphi)}$ and the exact Volkov phase is
$$\Phi(\varphi) = \kappa\left[(\xi^{-2} + \tilde\rho^2)\varphi - 2\tilde{\bm{\rho}}\cdot\bm{F}_1(\varphi) + F_2(\varphi)\right].$$
Regularizing $I_0$ by exact integration by parts (using $\Phi'(\varphi) = \kappa[\xi^{-2} + \tilde\rho^2 - 2\tilde{\bm{\rho}}\cdot\bm{\psi}_\perp + \bm{\psi}_\perp^2]$ and $\bm{\psi}_\perp(\pm\infty)=0$) gives the exact gauge-invariant identity
$$I_0(\tilde{\bm{\rho}}) = \frac{2\tilde{\bm{\rho}}\cdot\bm{I}_1(\tilde{\bm{\rho}}) - I_2(\tilde{\bm{\rho}})}{\xi^{-2} + \tilde\rho^2}.$$

Fixing $\lambda = \mathcal{O}(1)$ and $s \in (0,1)$ (so $\kappa = \mathcal{O}(1)$) and taking $\xi \to \infty$ ($\xi^{-2} \to 0$), the $\tilde{\bm{\rho}}$-integral develops a logarithmic pinch as $\tilde\rho \to 0$ controlled by $\xi^{-2}$:
- For $\tilde\rho \ll \min(1, \kappa^{-1})$, the linear and quadratic terms inside $\Phi(\varphi)$ vanish over the support of $\bm{\psi}_\perp(\varphi)$, so $I_2(\tilde{\bm{\rho}})$ evaluates in **closed form for any smooth pulse**:
  $$I_2(\tilde{\bm{\rho}} \to 0) = \int_{-\infty}^\infty d\varphi\,|\bm{\psi}_\perp(\varphi)|^2\,e^{i\kappa F_2(\varphi)} = \int_0^{W_\psi} dw\,e^{i\kappa w} = \frac{e^{i\kappa W_\psi} - 1}{i\kappa} \equiv I_2^{(0)},$$
  with $|I_2^{(0)}|^2 = \frac{2}{\kappa^2}\left[1 - \cos(\kappa W_\psi)\right]$, while $\bm{I}_1(\tilde{\bm{\rho}}\to 0) = \mathcal{O}(1)$ is finite.
- Substituting into $I_0$, in the collinear region $\tilde\rho \ll \min(1, \kappa^{-1})$:
  $$I_0(\tilde{\bm{\rho}}) = -\frac{I_2^{(0)}}{\xi^{-2} + \tilde\rho^2} + \mathcal{O}(\tilde\rho^{-1}), \qquad -\operatorname{Re}(I_0^* I_2) = +\frac{|I_2^{(0)}|^2}{\xi^{-2} + \tilde\rho^2} + \mathcal{O}(\tilde\rho^{-1}), \qquad \frac{|I_0|^2}{\xi^2} = \frac{\xi^{-2}|I_2^{(0)}|^2}{(\xi^{-2}+\tilde\rho^2)^2} + \mathcal{O}(\xi^{-2}\tilde\rho^{-3}).$$
- Integrating over an inner disk $\tilde\rho < \delta$ ($\xi^{-1} \ll \delta \ll \min(1, \kappa^{-1})$):
  $$\int_0^\delta \frac{2\pi\tilde\rho\,d\tilde\rho}{\xi^{-2}+\tilde\rho^2} = \pi\ln(\xi^2\delta^2) + \mathcal{O}(\xi^{-2}\delta^{-2}), \qquad \int_0^\delta \frac{2\pi\tilde\rho\,\xi^{-2}\,d\tilde\rho}{(\xi^{-2}+\tilde\rho^2)^2} = \pi + \mathcal{O}(\xi^{-2}\delta^{-2}).$$
  In the outer region $\tilde\rho > \delta$, setting $\xi^{-2} = 0$ cancels $\ln\delta^2$ identically, leaving a finite $\xi$-independent remainder $\mathcal{C}(\lambda, x; [\bm{\psi}_\perp])$.
- Multiplying by the prefactors yields (using $\frac{2g(s)}{u} = \frac{1+(1-s)^2}{s}$):
  - NLC: $\frac{\alpha}{\pi}\frac{1+(1-s)^2}{s}\left[1-\cos\!\left(\frac{u W_\psi}{2\lambda}\right)\right]\ln(\xi^2) + \alpha\,\mathcal{C}_{\rm NLC}(\lambda, s; [\bm{\psi}_\perp])$.
  - NBW: $\frac{\alpha}{\pi}\left[v^2+(1-v)^2\right]\left[1-\cos\!\left(\frac{W_\psi}{2\lambda_\gamma v(1-v)}\right)\right]\ln(\xi^2) + \alpha\,\mathcal{C}_{\rm NBW}(\lambda_\gamma, v; [\bm{\psi}_\perp])$.

Physically, for $1 \ll \rho_\perp \ll \min(\xi, \eta/(u\xi))$, the formation phase $\Delta\varphi_{\rm form} \sim 2\eta/(u\rho_\perp^2) \gg \Phi$, so the photon forms coherently as the difference of post- and pre-pulse collinear bremsstrahlung amplitudes, $\mathcal{M}_{\rm col} \propto \tilde\rho^{-1}(e^{i\kappa W_\psi} - 1)$, where $\Delta\Phi_0 = \kappa W_\psi$ is the total ponderomotive lightfront phase kick across the pulse. When $\kappa W_\psi = 2\pi k$ ($k \in \mathbb{Z}_{>0}$), the $\ln(\xi^2)$ term cancels identically. For $\lambda \ll 1$, the matching radius shrinks to $\tilde\rho_{\rm match} \sim \lambda/u$, giving $\ln[\eta^2/(u^2\xi^2)]$; LCFA dominates fixed-$s$ emission only when $\lambda^{-1/3} \gg \ln[\eta^2/(u^2\xi^2)]$, i.e. $\eta \ll \xi^2/\ln^3(\xi^2)$ away from destructive zeros. Along the destructive zeros $\lambda_k = u W_\psi/(4\pi k)$, $A_{\log}=0$ identically and the exact spectrum converges monotonically to massless LCFA, $dP_{\rm LCFA}/(\alpha ds) = 2|\operatorname{Ai}'(0)|g(s) u^{-2/3}\lambda^{-1/3}\int_{-\infty}^\infty |\psi'(\varphi)|^{2/3}d\varphi$, with $\mathcal{O}(\lambda_k^{2/3})$ finite-pulse corrections.

#### 1.2 Leading 1-Loop Polarization and Mass Operator Asymptotics (Real and Imaginary Parts)

Consider the exact finite-pulse 1-loop photon polarization eigenvalues $P_{e,b}(q)$ from Podszus & Di Piazza [`1812.08673`, Sec. II]. Changing $\rho = [4v(1-v)]^{-1}$ ($v\in(0,1)$), the differential integrand per unit $v$ for $-P_l(q)/(m^2\eta_\gamma)$ ($l=e,b$) is:
$$-\frac{1}{m^2\eta_\gamma}\frac{dP_l}{dv} = \frac{\alpha}{\pi}\int_{-\infty}^\infty d\varphi\int_0^\infty\frac{d\tau}{\tau}\left[\left(\frac{2\delta_{l,e} v(1-v)}{\lambda_\gamma} X + \frac{1}{2\lambda_\gamma v(1-v)} Z\right)e^{-i\tau a(\xi^{-2}+Q^2)} - \frac{i v(1-v)}{\tau}\left(e^{-i\tau a(\xi^{-2}+Q^2)} - e^{-i\tau a\xi^{-2}}\right)\right],$$
where $a \equiv [\lambda_\gamma v(1-v)]^{-1}$, $Z(\varphi,\tau) = \frac{1}{2}[\psi(\varphi+\tau)-\psi(\varphi-\tau)]^2$, and $Q^2(\varphi,\tau) = \frac{1}{2\tau}\int_{-\tau}^\tau \psi^2(\varphi-\tau')d\tau' - \left(\frac{1}{2\tau}\int_{-\tau}^\tau \psi(\varphi-\tau')d\tau'\right)^2$.

At fixed $\lambda_\gamma = \mathcal{O}(1)$ and $\xi \to \infty$, evaluate the $\varphi$-integral in the large-separation window $\Phi \ll \tau \ll \xi^2/a$:
1. **Bulk region $|\varphi| < \tau - \mathcal{O}(\Phi)$:** $Z \to 0$, $X = \mathcal{O}(\tau^{-2})$, and $2\tau Q^2(\varphi,\tau) \to W_\psi$. Integrating the second term over $\varphi \in (-\tau, \tau)$ gives $-2i v(1-v) e^{-i\tau a\xi^{-2}}(e^{-i\Delta}-1)$, where $\Delta \equiv \frac{a W_\psi}{2} = \frac{W_\psi}{2\lambda_\gamma v(1-v)}$.
2. **Two edge strips $\varphi = \pm\tau + y$ ($y = \mathcal{O}(\Phi)$):** On the right strip, $Z \to \frac{1}{2}\psi^2(y)$ and $2\tau Q^2 \to \int_y^\infty \psi^2(\varphi')d\varphi'$ (and symmetrically on the left strip). Each integrates in closed form to $\frac{a}{4}\int_0^{W_\psi} dw\,e^{-i\frac{a}{2}w} = \frac{i}{2}(e^{-i\Delta}-1)$, summing to $+i e^{-i\tau a\xi^{-2}}(e^{-i\Delta}-1)$, while $\int d\varphi\,X \to 0$.
3. **Combining bulk + edges:**
   $$I_{\rm plateau}(\Delta) = i\left[1 - 2v(1-v)\right](e^{-i\Delta}-1) = \left[v^2+(1-v)^2\right]\left[\sin\Delta - i(1-\cos\Delta)\right].$$
   Integrating $\int_{\Phi}^\infty \frac{d\tau}{\tau} e^{-i\tau a\xi^{-2}} = E_1(i\Phi a\xi^{-2}) = \ln(\xi^2) - \ln(\Phi a) - \gamma_E - i\frac{\pi}{2} + \mathcal{O}(\xi^{-2})$ proves the complex formula in `## Result`. In particular, **no $\ln^2(\xi^2)$ term exists** in $\operatorname{Re} P_{e,b}$ at fixed $\lambda_\gamma$: when matching onto the large-$\lambda_\gamma$ limit of `1812.08673` Sec. II & IV.A, the unevaluated nonlinear integral $\frac{2}{W_\psi}\tilde{\mathscr{I}}_Z(\xi) \to -\ln^2(\xi^2)$ cancels the $\ln^2(\xi^2)$ inside $\ln^2(\eta_\gamma) = [\ln(\xi^2)+\ln\lambda_\gamma]^2$, leaving $\ln(\lambda_\gamma)\ln(\lambda_\gamma\xi^4)$. The identical derivation applied to $M_\zeta(p)$ (`1812.08673`, Sec. III & IV.B) gives:
   $$-\frac{2}{m\eta}\frac{dM_0(p)}{ds} = \frac{\alpha}{\pi}\frac{1+(1-s)^2}{s}\left[\sin\!\left(\frac{u W_\psi}{2\lambda}\right) + i\left(1-\cos\!\left(\frac{u W_\psi}{2\lambda}\right)\right)\right]\ln(\xi^2) + \mathcal{O}(\alpha).$$

#### 1.3 Universal Integrated Coefficients $\mathcal{A}_{\rm NLC}(w)$ and $\mathcal{A}_{\rm NBW}(w_\gamma)$

Integrating over $s\in(0,1)$ and $v\in(0,1)$ is both IR- and UV-convergent and depends on the pulse shape **exclusively** through $w = W_\psi/(2\lambda) = \xi^2 W_\psi/(2\eta)$ (resp. $w_\gamma = W_\psi/(2\lambda_\gamma)$):
$$\mathcal{A}_{\rm NLC}(w) = \frac{1}{\pi}\int_0^1 ds\,\frac{1+(1-s)^2}{s}\left[1-\cos\!\left(\frac{sw}{1-s}\right)\right], \qquad \mathcal{A}_{\rm NBW}(w_\gamma) = \frac{1}{\pi}\int_0^1 dv\,[v^2+(1-v)^2]\left[1-\cos\!\left(\frac{w_\gamma}{v(1-v)}\right)\right].$$
- **Small $w$ ($\lambda \gg 1$):** $\mathcal{A}_{\rm NLC}(w) \to \frac{w}{2} = \frac{\xi^2 W_\psi}{4\eta}$ and $\mathcal{A}_{\rm NBW}(w_\gamma) \to w_\gamma = \frac{\xi^2 W_\psi}{2\eta_\gamma}$, matching Podszus & Di Piazza [`1812.08673`, Sec. II & IV] identically when combined with the $\ln\lambda$ remainder.
- **Large $w$ ($\lambda \ll 1$):** $\mathcal{A}_{\rm NLC}(w) = \frac{2}{\pi}(\ln w + \gamma_E - \frac{3}{4}) + \mathcal{O}(w^{-1})$ and $\mathcal{A}_{\rm NBW}(w_\gamma) = \frac{2}{3\pi} + \mathcal{O}(w_\gamma^{-1/2})$, recovering Ilderton's ultra-short-pulse NBW coefficient $\frac{4\alpha}{3\pi}\ln\xi$ [`1909.02484`] in the decoherent limit $w_\gamma \gg 1$.

---

### 2. Regime IV: Fixed $\xi$, $\eta \to \infty$ ($\lambda = \eta/\xi^2 \to \infty$) for Benchmark $P_{\rm inc}(\mathcal{I})$

#### 2.1 Tree Benchmark and 1PR / `radpol` Decomposition

At fixed $\xi$, fixed $s \in [s_1, s_2] \subset (0,1)$, and $\eta \to \infty$ ($\kappa = u\xi^2/(2\eta) \ll 1$), hard transverse momenta $\rho_\perp \sim \sqrt{2\nu\eta/u} \gg \xi$ dominate ($\nu = u\rho_\perp^2/(2\eta) = \mathcal{O}(1/\Phi)$), so $|I_1|^2 \simeq |\tilde\psi(\nu)|^2$ gives by Parseval's theorem ($\int_0^\infty d\nu\,|\tilde\psi(\nu)|^2 = \pi W_\psi$):
$$\frac{dP^{(1)}}{ds} = \frac{\alpha\xi^2 W_\psi}{2\eta}\,g(s) + \mathcal{O}\!\left(\frac{\alpha\xi^4}{\eta^2}\ln\eta\right), \qquad P^{(1)}(\mathcal{I}) = \frac{\alpha\xi^2 W_\psi}{2\eta}\int_{s_1}^{s_2} g(s)\,ds + \mathcal{O}\!\left(\frac{\alpha\xi^4}{\eta^2}\ln\eta\right).$$
Matching tree linear Compton ($d\sigma_C/ds = \frac{2\pi\alpha^2}{2\nu\eta m^2}g(s)$) fixes the exact single-laser-photon flux conversion:
$$P_{e\to X}^{\text{1-laser-}\gamma} = \frac{m^2\xi^2}{2\pi^2\alpha}\int_0^\infty d\nu\,\nu\,|\tilde\psi(\nu)|^2\,\sigma(e^-+\gamma(\nu k)\to X).$$

Applying the plane-wave cutting rules [Selivanov et al., `2605.12479`, Sec. IV] separates the $\mathcal{O}(\alpha^2)$ mechanisms:
1. **Outgoing-$e^-$ damping vs. post-emission real double Compton:** Cancels identically in $N_{\rm inc}^{(2)}(\mathcal{I})$ by unitarity/KLN (leaving an $\mathcal{O}(\alpha^2\xi^4/\eta^2)$ double-occupancy subtraction in $P_{\rm inc}^{(2)}$ only if $s_1 < 1/2$).
2. **Incoming-$e^-$ damping + pre-emission recoil cascade:** Scales as $\mathcal{O}(\alpha\frac{\xi^2}{\eta}\ln\eta)$ relative to $P^{(1)}(\mathcal{I})$.
3. **Uncompensated outgoing-$\gamma$ NBW attenuation (`radpol`):** Using the universal phase-ordering identity $\int_{-\infty}^\infty d\varphi\,\psi^2(\varphi)\int_\varphi^\infty d\varphi'\,\psi^2(\varphi') = \frac{1}{2}W_\psi^2$ and $P_{\rm NBW}^{(1)}(s\eta,\xi) \simeq \frac{\alpha\xi^2 W_\psi}{2s\eta}\ln(s\eta)$ yields:
   $$\frac{\delta P_{\rm radpol}^{(2)}(\mathcal{I})}{P^{(1)}(\mathcal{I})} = -\frac{\alpha\xi^2 W_\psi}{4\eta}\ln(\eta)\,\frac{\int_{s_1}^{s_2} ds\,g(s)/s}{\int_{s_1}^{s_2} ds\,g(s)} + \mathcal{O}\!\left(\frac{\alpha\xi^2}{\eta}\right).$$

#### 2.2 Leading $\mathcal{O}(\alpha\ln^2\eta)$ Double Logarithm in Coherent 1-Step Double Compton

At $\mathcal{O}(\alpha^2)$, coherent single-laser-photon radiative corrections reduce at fixed $\xi, \eta\to\infty$ to the vacuum-QED NLO correction to inclusive Compton scattering $e^-(p)+\gamma(\nu k)\to \gamma(q_1\in\mathcal{I})+X$ ($\xi$-independent relative to $P^{(1)}(\mathcal{I})$). While virtual 1-loop soft-collinear Sudakov double logarithms cancel against soft real emission by KLN, real **double Compton scattering** $e^-(p)+\gamma(\nu k)\to e^-(p')+\gamma_1(q_1)+\gamma_2(q_2)$ opens the hard backward-Compton region $s_{\rm rem} \equiv 1 - s_1 - s_2 \in [(2\nu\eta+1)^{-1}, \mathcal{O}(1)]$, which has no virtual counterpart when $s_1 \in \mathcal{I}$ is bounded away from $1$.

In lightfront coordinates ($m=1$), exact 3-body phase space gives:
$$\frac{d\sigma_{\rm DC}/ds_1}{d\sigma_C/ds_1} = \frac{\alpha}{16\pi s_1(1-s_1)g(s_1)}\int_{(2\eta+1)^{-1}}^{1-s_1}\frac{ds_{\rm rem}}{s_{\rm rem}}\int_0^{q_{1,\max}^2}\frac{dq_1^2}{q_1^2}\int_0^{2\pi}\frac{d\phi}{2\pi}\,\left(s_{\rm rem}\,q_1^2\,|\mathcal{M}_{\rm DC}|^2/e^6\right).$$
In logarithmic coordinates $u = \ln(2\eta s_{\rm rem}) \in [0, L]$ and $v = \ln(q_1^2) \in [0, L]$ ($L = \ln(2\eta)$), the exact 6-diagram QED matrix element forms three flat triangular plateaus, each of area $\frac{1}{2}L^2$:
1. **Channel I ($1 \ll v \ll u \ll L$, $\gamma_1\parallel p$, $\gamma_2$ backward):** $C_{\rm I}(s) = \frac{1+(1-s)^2}{4\pi s(1-s)g(s)}$.
2. **Channel II ($q_2 \leftrightarrow q_1$, $\gamma_2\parallel p$, $\gamma_1$ backward):** $C_{\rm II}(s) = \frac{1+s^2}{4\pi s(1-s)g(s)}$.
3. **Channel III ($1 \ll u \ll v \ll L$, $\gamma_{\rm laser}\to e^-e^{*+}$ followed by $e^-e^{*+}\to\gamma_1\gamma_2$):** $C_{\rm III}(s) = \frac{s^2+(1-s)^2}{4\pi s(1-s)g(s)}$.

Summing $\frac{1}{2}[C_{\rm I}+C_{\rm II}+C_{\rm III}]L^2$ yields the exact double-logarithmic coefficient:
$$c_{\rm DL}(s) = \frac{[1+(1-s)^2] + [1+s^2] + [s^2+(1-s)^2]}{8\pi s(1-s)g(s)} = \frac{1 - s + s^2}{\pi s (2 - 2s + s^2)},$$
and multiplying by $g(s) = \frac{2-2s+s^2}{2(1-s)}$ integrates to the elementary formula in `## Result`.

#### 2.3 $\mathcal{O}(\alpha^3)$ Power-Law Overtaking via Coherent Radiative Trident: Exact QED Impact Factors and Closed-Form Cross Section

At $\mathcal{O}(\alpha^3)$, the process $e^-(p_1) + \gamma_{\rm laser}(p_2) \to [e^-(p_1') + \gamma(q)] + [e^+(q_+) + e^-(q_-)]$ with fixed $s = p_2\cdot q/(p_2\cdot p_1) \in [s_1, s_2] \subset (0, 1)$ proceeds via $t$-channel single-photon exchange of momentum $l^\mu = \alpha_l p_2^\mu + \beta_l \tilde p_1^\mu + l_\perp^\mu$ ($S \equiv 2 p_1\cdot p_2 = 2\nu\eta m^2$, $\tilde p_1 = p_1 - \frac{m^2}{S}p_2$). All other topologies (such as photon emission from the lower pair jet, which has $s = \mathcal{O}(1/\eta) \notin \mathcal{I}$, or $s$-channel electron exchange) are suppressed by $\mathcal{O}(1/\eta)$.

**1. Exact Sudakov kinematics and normalization.** With upper-jet invariant mass $M_1^2 = (p_1 - l)^2 \ge m^2 + \frac{s^2}{1-s}m^2$ and lower-jet invariant mass $M_2^2 = (p_2 + l)^2 \ge 4 m^2$, the Sudakov parameters satisfy $-S\alpha_l = M_1^2 - m^2 + \bm{l}_\perp^2$ and $S\beta_l = M_2^2 + \bm{l}_\perp^2$. Because **both** jets are inelastic ($M_1^2 > m^2$ and $M_2^2 \ge 4 m^2$), the exchanged virtuality is
$$-l^2 = \bm{l}_\perp^2 - S\alpha_l\beta_l \simeq \bm{l}_\perp^2 + l_{\min}^2, \qquad l_{\min}^2 = \frac{(M_1^2 - m^2) M_2^2}{S} \ge \frac{2 s^2 m^2}{\nu\eta(1-s)} \propto \eta^{-1}.$$
Applying Gribov's identity $g_{\mu\nu} \simeq \frac{2}{S} p_{2\mu}\tilde p_{1\nu}$ and the factorized phase space $d\Phi = \frac{d^2\bm{l}_\perp\,dM_1^2\,dM_2^2}{2S(2\pi)^4} d\Phi_1 d\Phi_2$ gives the canonical Cheng–Wu / Lipatov–Frolov / Kuraev–Lipatov–Shishkina [`hep-ph/0009137`, Sec. 1] impact-factor cross section:
$$\frac{d\sigma_{\rm RT}}{ds}(\nu\eta) = \frac{1}{4\pi^2}\int\frac{d^2\bm{l}_\perp}{(\bm{l}_\perp^2 + l_{\min}^2)^2}\,\frac{d\Phi_{e\to e\gamma}}{ds}(\bm{l}_\perp^2, s)\,\Phi_{\gamma\to e^+e^-}(\bm{l}_\perp^2),$$
where the spin/polarization-averaged impact factors are defined with the exact canonical normalization
$$\Phi_A(\bm{l}_\perp^2) \equiv \frac{1}{2\pi S^2}\int dM_1^2 \int d\Phi_1\,\overline{|p_2\cdot\mathcal{M}_1|^2}, \qquad \Phi_B(\bm{l}_\perp^2) \equiv \frac{1}{2\pi S^2}\int dM_2^2 \int d\Phi_2\,\overline{|\tilde p_1\cdot\mathcal{M}_2|^2}.$$
In this convention, the elastic electron impact factor is $\Phi_{e\to e}(\bm{l}_\perp^2) = 4\pi\alpha$ and the Weizsäcker–Williams Ward-identity limit is $\Phi_B(\bm{l}_\perp^2) \xrightarrow{\bm{l}_\perp\to 0} \frac{\bm{l}_\perp^2}{\pi}\int_{\rm th}^\infty \frac{ds'}{s'}\sigma_{\gamma B}(s')$ [`hep-ph/0009137`, Eq. (4)].

**2. First-principles derivation of both exact massive-QED impact factors.**
- *Photon-to-pair impact factor $\Phi_{\gamma\to e^+e^-}(\bm{l}_\perp^2)$:* Evaluating the two $t$- and $u$-channel tree diagrams for $\gamma(p_2) + \gamma^*(l) \to e^-(u, \bm{q}_\perp) + e^+(1-u, \bm{l}_\perp - \bm{q}_\perp)$ in lightfront QED (keeping exact electron mass $m$) gives the gauge-invariant lightfront dipole difference:
  $$\Phi_{\gamma\to e^+e^-}(\bm{l}_\perp^2) = 2\alpha^2 \int_0^1 du \int\frac{d^2\bm{q}_\perp}{\pi}\left\{[u^2 + (1-u)^2]\left|\frac{\bm{q}_\perp}{\bm{q}_\perp^2 + m^2} - \frac{\bm{q}_\perp - \bm{l}_\perp}{(\bm{q}_\perp - \bm{l}_\perp)^2 + m^2}\right|^2 + m^2\left(\frac{1}{\bm{q}_\perp^2 + m^2} - \frac{1}{(\bm{q}_\perp - \bm{l}_\perp)^2 + m^2}\right)^2\right\}.$$
  Using $2\bm{q}_\perp\cdot(\bm{q}_\perp-\bm{l}_\perp) = D_1 + D_2 - (\bm{l}_\perp^2 + 2m^2)$ ($D_1 = \bm{q}_\perp^2+m^2$, $D_2 = (\bm{q}_\perp-\bm{l}_\perp)^2+m^2$) cancels the UV terms identically and yields two exact elementary dipole integrals in terms of $\tau \equiv \bm{l}_\perp^2 / (4 m^2)$:
  $$I_V(\tau) \equiv \int\frac{d^2\bm{q}_\perp}{\pi}\left|\frac{\bm{q}_\perp}{D_1} - \frac{\bm{q}_\perp - \bm{l}_\perp}{D_2}\right|^2 = 2\left[\frac{1 + 2\tau}{\sqrt{\tau(1+\tau)}}\operatorname{arsinh}\sqrt{\tau} - 1\right] = 4\tau\int_0^1 dy\,\frac{1 - 2y(1-y)}{1 + 4\tau y(1-y)},$$
  $$I_S(\tau) \equiv m^2\int\frac{d^2\bm{q}_\perp}{\pi}\left(\frac{1}{D_1} - \frac{1}{D_2}\right)^2 = 2\left[1 - \frac{\operatorname{arsinh}\sqrt{\tau}}{\sqrt{\tau(1+\tau)}}\right] = 4\tau\int_0^1 dy\,\frac{2y(1-y)}{1 + 4\tau y(1-y)}.$$
  Performing $\int_0^1 [u^2+(1-u)^2]\,du = \frac{2}{3}$ gives the exact closed-form unpolarized photon-to-pair impact factor:
  $$\Phi_{\gamma\to e^+e^-}(\bm{l}_\perp^2) = 2\alpha^2\left[\frac{2}{3}I_V(\tau) + I_S(\tau)\right] = \frac{4\alpha^2}{3}\left[1 + \frac{4\tau - 1}{\sqrt{\tau(1+\tau)}}\operatorname{arsinh}\sqrt{\tau}\right],$$
  which agrees identically with Kuraev–Lipatov–Shishkina [`hep-ph/0009137`, Eq. (3) at $r=0$] (and Cheng & Wu 1969 / Lipatov & Frolov 1971). Its exact asymptotics are:
  $$\Phi_{\gamma\to e^+e^-}(\bm{l}_\perp^2) = \begin{cases} \dfrac{14}{9}\dfrac{\alpha^2\bm{l}_\perp^2}{m^2} + \mathcal{O}(\bm{l}_\perp^4), & \bm{l}_\perp^2 \ll m^2 \quad \text{(pol.-summed: }\frac{28}{9}\frac{\alpha^2\bm{l}_\perp^2}{m^2}\text{, Bethe–Heitler)}, \\[8pt] \dfrac{8\alpha^2}{3}\left[\ln\!\left(\dfrac{\bm{l}_\perp^2}{m^2}\right) + \dfrac{1}{2}\right] + \mathcal{O}\!\left(\dfrac{m^2}{\bm{l}_\perp^2}\ln\dfrac{\bm{l}_\perp^2}{m^2}\right), & \bm{l}_\perp^2 \gg m^2 \quad \text{(logarithmic growth!)}. \end{cases}$$
- *Electron-to-electron+photon impact factor $\frac{d\Phi_{e\to e\gamma}}{ds}(\bm{l}_\perp^2, s)$:* Evaluating the two tree diagrams for $e^-(p_1) + \gamma^*(l) \to e^-(1-s, -\bm{l}_\perp-\bm{q}_\perp) + \gamma(s, \bm{q}_\perp)$ gives denominators $D_1 = \bm{q}_\perp^2 + s^2 m^2$ and $D_2 = (\bm{q}_\perp - s\bm{l}_\perp)^2 + s^2 m^2$. Rescaling $\bm{q}_\perp = s\tilde{\bm{q}}_\perp$ cancels $s^2$ from the dipole argument $\tau = \bm{l}_\perp^2/(4m^2)$ and yields both the helicity-conserving ($\frac{1+(1-s)^2}{s}I_V$) and spin-flip mass ($s\,I_S$) terms:
  $$\frac{d\Phi_{e\to e\gamma}}{ds}(\bm{l}_\perp^2, s) = 2\alpha^2\left[\frac{1 + (1-s)^2}{s}\,I_V(\tau) + s\,I_S(\tau)\right],$$
  with exact asymptotics:
  $$\frac{d\Phi_{e\to e\gamma}}{ds}(\bm{l}_\perp^2, s) = \begin{cases} \dfrac{2\alpha^2\bm{l}_\perp^2}{m^2 s}\left[1 + (1-s)^2 - \dfrac{2}{3}(1-s)\right] + \mathcal{O}(\bm{l}_\perp^4), & \bm{l}_\perp^2 \ll m^2 \quad \text{(exact Bethe–Heitler bremsstrahlung)}, \\[8pt] 4\alpha^2\left[\dfrac{1+(1-s)^2}{s}\left(\ln\!\dfrac{\bm{l}_\perp^2}{m^2} - 1\right) + s\right] + \mathcal{O}\!\left(\dfrac{m^2}{\bm{l}_\perp^2}\ln\dfrac{\bm{l}_\perp^2}{m^2}\right), & \bm{l}_\perp^2 \gg m^2. \end{cases}$$

**3. Exact closed-form evaluation of the transverse-momentum integral.** Because both impact factors vanish as $\mathcal{O}(\bm{l}_\perp^2)$ as $\bm{l}_\perp^2 \to 0$ and grow only logarithmically as $\ln(\bm{l}_\perp^2/m^2)$ as $\bm{l}_\perp^2 \to \infty$, the integrand $\propto \frac{d\tau}{\tau^2}\frac{d\Phi_{e\to e\gamma}}{ds}\Phi_{\gamma\to e^+e^-}$ converges at both $\tau \to 0$ (IR finite even at $l_{\min}^2 = 0$) and $\tau \to \infty$ (as $\frac{\ln^2\tau}{\tau^2}\,d\tau$). Using the Feynman-parameter representations of $I_V(\tau), I_S(\tau)$ with $u = 2y - 1 \in [0, 1]$, $v = 2z - 1 \in [0, 1]$, and $\int_0^\infty \frac{d\tau}{(1 + a\tau)(1 + b\tau)} = \frac{\ln(a/b)}{a-b} = \int_0^1 \frac{dt}{[1-t(1-a)][1-t(1-b)]}$ factorizes the $(u,v)$ integrals into $f_0(t) = \int_0^1 \frac{du}{1-tu^2} = \frac{\operatorname{artanh}\sqrt{t}}{\sqrt{t}}$ and $f_1(t) = \int_0^1 \frac{u^2 du}{1-tu^2} = \frac{f_0(t)-1}{t}$:
- $J_{00} \equiv 4\int_0^1 dt\,f_0(t)^2 = 4\sum_{k=0}^\infty \int_0^1 w^{2k}\ln^2 w\,dw = 8\sum_{k=0}^\infty (2k+1)^{-3} = 7\,\zeta(3)$;
- $J_{10} \equiv 4\int_0^1 dt\,f_0(t)f_1(t) = 4\big[-(1-t)f_0(t)^2\big]_0^1 = 4$;
- $J_{11} \equiv 4\int_0^1 dt\,f_1(t)^2 = \frac{1}{2}J_{10} = 2$ (from $\frac{d}{dt}\big[\frac{1-t}{t}(f_0-1)^2\big] = -2 f_1^2 + f_0 f_1$).

Consequently, the three fundamental dipole integrals are exact:
$$I_{VV} = \int_0^\infty \frac{d\tau}{\tau^2} I_V^2 = J_{00} + 2J_{10} + J_{11} = 7\zeta(3) + 10, \qquad I_{VS} = J_{00} - J_{11} = 7\zeta(3) - 2, \qquad I_{SS} = J_{00} - 2J_{10} + J_{11} = 7\zeta(3) - 6.$$
As a gold-standard normalization check, inserting $\Phi_{\gamma\to e^+e^-}^2$ reproduces the classic Cheng–Wu (1969) / Lipatov–Frolov (1971) two-pair production cross section identically:
$$\sigma(\gamma\gamma \to e^+e^- e^+e^-) = \frac{\alpha^4}{4\pi m^2}\left(\frac{4}{9}I_{VV} + \frac{4}{3}I_{VS} + I_{SS}\right) = \frac{\alpha^4}{36\pi m^2}\left(175\,\zeta(3) - 38\right) \approx 1.52399663\,\frac{\alpha^4}{m^2} \approx 6.444\,\mu\text{b}.$$
Inserting $\frac{d\Phi_{e\to e\gamma}}{ds}\cdot\Phi_{\gamma\to e^+e^-}$ gives $J_V = \frac{2}{3}I_{VV} + I_{VS} = \frac{35\zeta(3)+14}{3}$ and $J_S = \frac{2}{3}I_{VS} + I_{SS} = \frac{35\zeta(3)-22}{3}$, proving the exact closed-form high-energy radiative trident cross section:
$$\frac{d\sigma_{\rm RT}}{ds}(\eta\to\infty) = \frac{\alpha^4}{4\pi m^2}\left[\frac{1+(1-s)^2}{s}J_V + s\,J_S\right] = \frac{\alpha^4}{6\pi m^2 s}\left[(1-s)\big(35\,\zeta(3)+14\big) + s^2\big(35\,\zeta(3)-4\big)\right] \equiv \frac{\alpha^4}{m^2}\,C_{\rm RT}(s),$$
with finite-$\eta$ corrections of order $\mathcal{O}(\ln^2\eta / \eta)$ from the upper cutoff $\bm{l}_{\perp,\max}^2 \sim 2\nu\eta m^2$ and $\mathcal{O}(1/\eta)$ from $l_{\min}^2 \propto \eta^{-1}$. Integrating over $\mathcal{I} = [s_1, s_2]$ and applying the single-laser-photon flux formula yields:
$$P_{\rm RT}^{(3)}(\mathcal{I}) = \frac{\alpha^3 \xi^2}{2\pi^2}\left[\int_0^\infty d\nu\,\nu\,|\tilde\psi(\nu)|^2\right] C_{\rm RT}(\mathcal{I})\,\eta^0 \qquad (\xi \ll 1),$$
and $P_{\rm RT}^{(3)}(\mathcal{I}) = \alpha^3 f_{\rm RT}(\xi,\mathcal{I})\,\eta^0$ for general fixed $\xi$ (since the lower pair-production block sees $\eta_{\rm pair} = \mathcal{O}(1)$ and retains full nonlinear $\xi$-dependence, as in Torgrimsson `2007.08492`, scaling as $\propto \xi\Phi$ when $\xi\gg 1$). Relative to $P^{(1)}(\mathcal{I}) \propto \alpha\xi^2/\eta$, $P_{\rm RT}^{(3)}(\mathcal{I})/P^{(1)}(\mathcal{I})$ grows **linearly in $\eta$** ($\sim \alpha^2\eta$ for $\xi\lesssim 1$).

---

### 3. Regime III ($\lambda = \mathcal{O}(1)$) and Hybrid Regime II ($\xi^{1/2} \ll \eta \ll \xi^2$): Multi-Order Scaling and Exact Finite-Pulse $r$-Bubble Chain

#### 3.1 Coherent Pre-/Post-Pulse Dressing at $\mathcal{O}(\alpha^2)$ and $\mathcal{O}(\alpha^n)$

In the collinear logarithm region ($\Phi \ll \Delta\varphi_{\rm form} \ll \eta/u$), the photon emitted *after* the pulse corresponds to $e^-(p)$ crossing the pulse first (acquiring $S_e(1) = \exp[i\delta\Phi_e(1) - \frac{1}{2}P_{\rm NLC}(1)]$) and then radiating in vacuum, while emission *before* the pulse gives $S_e(1-s)S_\gamma(s)$:
$$\mathcal{M}_{\rm col}^{\rm dressed} \propto \frac{1}{\tilde\rho}\left[e^{i\Delta\Phi_0(s)} S_e(1) - S_e(1-s)S_\gamma(s)\right], \qquad \Delta\Phi_0(s) = \frac{u W_\psi}{2\lambda}.$$
From Sec. 1.2, at $\lambda = \mathcal{O}(1)$ all six 1-loop forward quantities scale as $\alpha\ln(\xi^2)$. Expanding $|\mathcal{M}_{\rm col}^{\rm dressed}|^2$ to $\mathcal{O}(\alpha^2)$ and adding post-emission real double Compton (which cancels $P_{\rm NLC}^{(1)}(1-s)$ in $N_{\rm inc}$):
- Incoming-electron damping ($-P_{\rm NLC}^{(1)}(1)$), outgoing-photon `radpol` attenuation ($-P_{\rm NBW}^{(1)}(s)$), and the uncompensated 1-loop dispersive shift $\delta\Phi^{(1)}(s) = \delta\Phi_e^{(1)}(1) - \delta\Phi_e^{(1)}(1-s) - \delta\Phi_\gamma^{(1)}(s)$ all produce $\mathcal{O}(\alpha\ln(\xi^2))$ relative corrections to $P^{(1)}(\mathcal{I})$.
- At an exact destructive-interference zero $\Delta\Phi_0(s) = 2\pi k$, the $\mathcal{O}(\alpha)$ and $\mathcal{O}(\alpha^2)$ collinear-log terms vanish and the leading lifting is $\mathcal{O}(\alpha^3\ln^3(\xi^2))$.
- Across $n$ orders in $\alpha$, hard-photon ($s = \mathcal{O}(1)$) cascades and external-leg dressings expand in $g_{\rm col}(\xi) = \alpha\ln(\xi^2)$.

#### 3.2 First-Principles Derivation of the Finite-Pulse $r$-Bubble Chain ($r \ge 1$) and Exact Saturation ($\alpha\chi^{2/3} \to \alpha\xi\Phi$)

We now derive the $(r+1)$-loop $r$-bubble electron forward scattering amplitude $T_{\rm bub}^{(r+1)}(p)$ directly in a linearly polarized smooth finite plane wave $e A^\mu(\varphi) = m\xi\psi(\varphi)\varepsilon_1^\mu$ (normalized so $2\operatorname{Im} T(p) = \mathbb{P}_{\rm tot}(p)$, and $T_{\rm CCF} = -\frac{\Phi}{2m^2\eta}\mathcal{M}_{\rm CCF}$ in a constant field).

**1. Exact lightfront Dyson equation for the $r$-bubble photon propagator in a finite plane wave.**
Because $A^\mu(\varphi)$ depends only on $\varphi = k\cdot x$, the three photon momentum components $(l_- = k\cdot l, \bm{l}_\perp)$ are strictly conserved across every polarization bubble. The two transverse eigenmode vectors $\Lambda_j^\mu(l) = \varepsilon_j^\mu - \frac{\varepsilon_j\cdot l}{l_-} k^\mu$ ($j = 1, 2$) satisfy $\Lambda_j\cdot l = \Lambda_j\cdot k = 0$, $\Lambda_i\cdot\Lambda_j = -\delta_{ij}$, and are **independent of $l_+$ and $\varphi$**, so they remain constant along the entire $r$-bubble chain.

For soft virtual photons $s_l \equiv l_-/p_- \sim 1/\chi$ ($\chi_l = s_l\chi = \mathcal{O}(1)$) at $\xi \gg 1$ and $\xi\Phi \gg 1$, each individual polarization bubble has $\eta_l = s_l\eta = \chi_l/\xi \ll 1$, so its formation phase $\Delta\varphi_{\rm bub} \sim 1/\xi \ll \Phi$ is strictly local inside the pulse (verified directly on Podszus & Di Piazza's non-LCFA expression in Suite 6a to $4\times 10^{-6}$). Furthermore, inter-bubble separations $\Delta\varphi \sim \Phi$ correspond to virtualities $|l^2| \sim 2m^2\eta s_l/\Phi = 2m^2\chi_l/(\xi\Phi) \ll m^2$, where the polarization eigenvalues reduce to their local on-shell CCF values $\tilde\Pi_j(\varphi', \varphi; l_-, \bm{l}_\perp) \simeq \delta(\varphi'-\varphi)\Pi_j^{\rm CCF}(0, \chi_l|\psi'(\varphi)|)$ (given explicitly in Mironov, Meuren & Fedotov `2003.06909` App. A, with $\operatorname{Im}\Pi_j < 0$; the off-shell longitudinal mode $l^2\widehat\Pi$ is suppressed by $|l^2|/m^2 \lesssim (\xi\Phi)^{-1} \ll 1$, and bubble overlap is suppressed by $r/(\xi\Phi)$). In mixed $(\varphi; l_-, \bm{l}_\perp)$ space ($l_- > 0$), the transverse photon propagator $D_j^{\rm resum}(\varphi_2, \varphi_1)$ solves the exact first-order lightfront Dyson ODE
$$\left(2i l_-\frac{\partial}{\partial\varphi_2} - \bm{l}_\perp^2 - \Pi_j\big(0, \chi_l|\psi'(\varphi_2)|\big)\right) D_j^{\rm resum}(\varphi_2, \varphi_1) = i\,\delta(\varphi_2 - \varphi_1),$$
whose exact retarded solution is (generalizing Mironov & Fedotov `2109.00634`, Sec. II.C, to arbitrary $\varphi$-dependent pulses):
$$D_j^{\rm resum}(\varphi_2, \varphi_1; l_-, \bm{l}_\perp) = \frac{\theta(\varphi_2 - \varphi_1)}{2 l_-}\exp\!\left(-i\frac{\bm{l}_\perp^2}{2 l_-}(\varphi_2 - \varphi_1) - i\Psi_j(\varphi_2, \varphi_1; s_l)\right),$$
where the dimensionless phase-ordered bubble integral is
$$\Psi_j(\varphi_2, \varphi_1; s_l) \equiv \frac{1}{2 m^2 \eta s_l}\int_{\varphi_1}^{\varphi_2} d\varphi\,\Pi_j^{\rm CCF}\big(0, \chi_l|\psi'(\varphi)|\big) = \frac{\xi}{2 m^2 \chi_l}\int_{\varphi_1}^{\varphi_2} d\varphi\,\Pi_j^{\rm CCF}\big(0, \chi_l|\psi'(\varphi)|\big).$$
Expanding $e^{-i\Psi_j} - 1 = \sum_{r=1}^\infty \frac{(-i\Psi_j)^r}{r!}$ yields the exact $r$-bubble propagator $D_j^{(r)}(\varphi_2, \varphi_1; l_-, \bm{l}_\perp)$ for every $r \ge 1$.

**2. Exact outer Volkov electron loop and exact Gaussian $\bm{l}_\perp$-integration.**
Inserting $D_j^{(r)}$ together with the exact Volkov wavefunction $\psi_p(x)$ and retarded Volkov electron propagator $S_V(x_2, x_1)$ (whose lightfront causality restricts $0 < s_l < 1$ and $\varphi_2 > \varphi_1$, while its contact term $\propto \delta(\varphi_2-\varphi_1)$ gives zero for all $r \ge 1$ since $\Psi_j(\varphi, \varphi) = 0$) gives the exact spin-averaged vertex traces $\mathcal{N}_1 = \frac{m^2}{1-s_l}[(2-s_l)^2 w_{1x}w_{2x} + s_l^2 w_{1y}w_{2y} + s_l^2]$ and $\mathcal{N}_2 = \frac{m^2}{1-s_l}[(2-s_l)^2 w_{1y}w_{2y} + s_l^2 w_{1x}w_{2x} + s_l^2]$, where $\bm{w}_i = \frac{\bm{l}_\perp}{m s_l} + \xi\bm{\psi}_\perp(\varphi_i)$ (verified directly against exact 4×4 Dirac traces to $10^{-10}$). Because $\Psi_j(\varphi_2, \varphi_1; s_l)$ is independent of $\bm{l}_\perp$, the $d^2\bm{l}_\perp$ integral is an exact Gaussian, producing the finite-pulse $r$-bubble integral representation valid for every $r \ge 1$:
$$T_{\rm bub}^{(r+1)}(p) = \frac{\alpha}{8\pi\eta}\int_0^1 \frac{ds_l}{1-s_l}\int_{-\infty}^\infty d\varphi_2\int_{-\infty}^{\varphi_2}\frac{d\varphi_1}{\tau}\,e^{-i\mu\tau(1 + \xi^2 Q^2)}\sum_{j=1}^2 \mathcal{K}_j(\varphi_2, \varphi_1; s_l)\,\frac{\big(-i\Psi_j(\varphi_2, \varphi_1; s_l)\big)^r}{r!},$$
where $\tau = \varphi_2 - \varphi_1$, $\mu = \frac{s_l}{2\eta(1-s_l)}$, $\delta_i = \xi[\psi(\varphi_i) - \frac{1}{\tau}\int_{\varphi_1}^{\varphi_2}\psi]$, $\xi^2 Q^2 = \frac{\xi^2}{\tau}\int_{\varphi_1}^{\varphi_2}\psi^2 - (\frac{\xi}{\tau}\int_{\varphi_1}^{\varphi_2}\psi)^2$, and
$$\mathcal{K}_1 = s_l^2 + (2-s_l)^2\delta_1\delta_2 - i\frac{1+(1-s_l)^2}{\mu\tau}, \qquad \mathcal{K}_2 = s_l^2 + s_l^2\delta_1\delta_2 - i\frac{1+(1-s_l)^2}{\mu\tau}.$$

**3. Exact CCF limit ($\eta \ll \Phi^{3/2}\xi^{1/2}$) vs. exact finite-pulse saturation ($\eta \gg \Phi^{3/2}\xi^{1/2}$).**
- *Deep CCF limit ($\psi'(\varphi) = 1$, $\eta \ll \Phi^{3/2}\xi^{1/2}$):* Here $\delta_1\delta_2 = -\frac{1}{4}\xi^2\tau^2$, $\xi^2 Q^2 = \frac{1}{12}\xi^2\tau^2$, and $\Psi_j = \frac{\xi\tau}{2m^2\chi_l}\Pi_j(0,\chi_l)$. Setting $\sigma = (u_l/(8\chi))^{1/3}\xi\tau$ and integrating the $1/\tau^2$ term by parts reproduces Mironov & Fedotov [`2109.00634`, Sec. III.A] term by term, with formation phase $\Delta\varphi_{\rm ext}^{\rm CCF} = \tau_{\rm CCF} \sim 2\chi^{2/3}/\xi = 2\eta^{2/3}/\xi^{1/3} \ll \Phi$ and $T_{\rm CCF}^{(r+1)} \propto \alpha(\xi\Phi/\chi^{2/3})(\alpha\chi^{2/3})^r$ ($r \ge 2$).
- *Finite-pulse saturated limit ($\eta \gg \Phi^{3/2}\xi^{1/2}$, including Hybrid II and LCFA boundary III):* Now $\Delta\varphi_{\rm ext}^{\rm CCF} \gg \Phi$, so the Volkov quiver terms satisfy $\mu\xi^2 W_\psi = \frac{\chi_l\xi W_\psi}{2\eta^2} \ll 1$ and $\delta_1\delta_2 / (\mu\tau)^{-1} \sim \frac{\chi_l\xi\Phi}{2\eta^2} \ll 1$. The $-i\frac{1+(1-s_l)^2}{\mu\tau}$ Coulomb term dominates, and in the outer-outer region ($\varphi_1 < -\Phi/2$, $\varphi_2 > +\Phi/2$), $\Psi_j(\varphi_2, \varphi_1; s_l) \equiv \bar\Psi_j(\chi_l) = \alpha\xi\,\mathcal{B}_j(\chi_l;[\psi])$ is constant across the pulse, where
  $$\mathcal{B}_j(\chi_l;[\psi]) \equiv \frac{1}{2\chi_l}\int_{-\infty}^\infty d\varphi\,\frac{\Pi_j^{\rm CCF}\big(0, \chi_l|\psi'(\varphi)|\big)}{\alpha m^2} \propto \Phi.$$
  Evaluating $\int_{\Phi/2}^\infty dx_2 \int_{\Phi/2}^\infty dx_1 \frac{e^{-i\mu(x_1+x_2)}}{(x_1+x_2)^2} = E_1(i\mu\Phi) - 1 + \mathcal{O}(\mu\Phi\ln\mu\Phi) = \ln\!\left(\frac{1}{\mu\Phi}\right) - \gamma_E - 1 - i\frac{\pi}{2}$ and noting that $\frac{1}{8\pi\eta(1-s_l)}\cdot\frac{-i[1+(1-s_l)^2]}{\mu} = -\frac{i[1+(1-s_l)^2]}{4\pi s_l} \simeq -\frac{i}{2\pi s_l}$ cancels $\eta$ identically gives:
  - *For $r = 1$ (2-loop trident):* The inner-inner integral $\int_{\tau_{\min}}^\Phi \frac{d\tau}{\tau} = \ln\frac{\xi\Phi}{2\chi_l}$ adds to $\ln\frac{2\xi\eta^2}{\chi_l\Phi}$ to give $\ln(\chi^2/\chi_l^2) = 2\ln(\chi/\chi_l)$, cancelling $\Phi$ inside the logarithm and matching Torgrimsson [`2007.08492`, Sec. III.A] exactly ($2\operatorname{Im} T_{\rm bub}^{(2)} = \frac{13\alpha^2\xi}{6\sqrt{3}\pi}\big[\int|\psi'|d\varphi\big]\ln\chi$, i.e. $-\mathcal{I}_1[\psi_1] = \frac{13}{6\sqrt{3}} = 1.25092558$).
  - *For every $r \ge 2$:* The inner-inner integral $\int_0^\Phi \tau^{r-2}d\tau = \frac{\Phi^{r-1}}{r-1}$ is UV-finite and non-logarithmic, so the leading logarithmic term comes purely from the outer-outer region, yielding the **exact finite-pulse $r$-bubble theorem**:
    $$T_{\rm bub}^{(r+1)}(\xi, \eta; [\psi]) = -\frac{i\alpha}{2\pi r!}\,(\alpha\xi)^r\left[\mathcal{I}_r[\psi]\,\ln\!\left(\frac{2\xi\eta^2}{\Phi}\right) + \mathcal{J}_r[\psi]\right]\big(1 + o(1)\big), \qquad \mathcal{I}_r[\psi] \equiv \int_0^\infty \frac{d\chi_l}{\chi_l}\sum_{j=1}^2 \big(-i\mathcal{B}_j(\chi_l;[\psi])\big)^r.$$
    Because $\mathcal{B}_j \propto \chi_l$ as $\chi_l \to 0$ (Euler–Heisenberg) and $\mathcal{B}_j \propto \chi_l^{-1/3}$ as $\chi_l \to \infty$, $\mathcal{I}_r[\psi]$ converges rapidly for every $r \ge 1$ and scales strictly as $\Phi^r$ for multi-cycle pulses of fixed peak field and duration $\Phi$, matching $T_{\rm CCF}^{(r+1)}$ continuously at $\eta \sim \Phi^{3/2}\xi^{1/2}$!

**4. Exact Kramers–Kronig causality theorem ($\operatorname{Im}\mathcal{I}_r[\psi] \equiv 0$) and consequences for $P_{\rm inc}(\mathcal{I})$.**
For each $j \in \{1,2\}$, the function $g_j(\chi_l) \equiv -i\mathcal{B}_j(\chi_l;[\psi])$ is analytic in the upper half complex $\chi_l$-plane (causality of $\Pi_j^{\rm CCF}$), vanishes linearly at $\chi_l = 0$, decays as $|\chi_l|^{-1/3}$ as $|\chi_l|\to\infty$, and satisfies crossing symmetry $g_j(-\chi_l) = g_j(\chi_l)^*$ on the real axis. Closing the contour $\int_{-\infty}^\infty \frac{d\chi_l}{\chi_l}[g_j(\chi_l)]^r = 0$ in the upper half-plane yields identically for every $r \ge 1$ and every pulse shape $\psi(\varphi)$:
$$0 = \int_0^\infty \frac{d\chi_l}{\chi_l}\left([g_j(\chi_l)]^r - [g_j(\chi_l)^*]^r\right) = 2i\operatorname{Im}\int_0^\infty \frac{d\chi_l}{\chi_l}[g_j(\chi_l)]^r \implies \operatorname{Im}\mathcal{I}_r[\psi] \equiv 0.$$
Consequently:
- $\operatorname{Im} T_{\rm bub}^{(r+1)}(\xi, \eta) = -\frac{\alpha}{2\pi r!}(\alpha\xi)^r\mathcal{I}_r[\psi]\ln\!\left(\frac{2\xi\eta^2}{\Phi}\right) + \mathcal{O}(\frac{\alpha}{r!}(\alpha\xi\Phi)^r)$ carries the full $\ln(2\xi\eta^2/\Phi)$ enhancement with alternating sign $(-1)^{r+1}$, resumming unitarily over $r \ge 1$ into $\sum_{r=1}^\infty \frac{(-i\bar\Psi_j)^r}{r!} = e^{-i\bar\Psi_j} - 1$ (bounded even at $\alpha\xi\Phi \gtrsim 1$ since $\operatorname{Im}\bar\Psi_j < 0$).
- $\operatorname{Re} T_{\rm bub}^{(r+1)}(\xi, \eta) = \mathcal{O}(\frac{\alpha}{r!}(\alpha\xi\Phi)^r)$ has **no $\ln\eta$ enhancement**, so the dispersive phase difference $\operatorname{Re}[T_{\rm bub}^{(r+1)}(\eta) - T_{\rm bub}^{(r+1)}((1-s)\eta)]$ vanishes at leading order (in contrast to an unverified naive estimate).
- In the benchmark observable $P_{\rm inc}(\mathcal{I})$ at $\lambda = \mathcal{O}(1)$: (i) the total absorptive soft-trident probability cancels between virtual damping and real soft pair emission to $\mathcal{O}(1/\chi)$; (ii) the energy-dependent absorptive difference $\operatorname{Im}[T_{\rm bub}^{(r+1)}(\eta) - T_{\rm bub}^{(r+1)}((1-s)\eta)] = -\frac{\alpha}{\pi r!}(\alpha\xi)^r\mathcal{I}_r[\psi]\ln[1/(1-s)] \sim \frac{\alpha}{r!}(\alpha\xi\Phi)^r$ and **coherent radiative trident** ($e^- \to [e^-+\gamma(s\in\mathcal{I})]+e^+e^-$ with soft pair $\chi_{\rm pair}\sim 1$ plus $r-1$ bubbles, scaling as $P_{\rm RT}^{(3)}(\mathcal{I}) \sim \alpha^3\xi\Phi$, relative size $\sim \alpha^2\xi\Phi/\ln(\xi^2)$) advance by $g_{\rm bub} \sim \alpha\xi\Phi$ per additional bubble.
- **Scope and conditionality:** The saturation $g_{\rm bub}: \alpha\chi^{2/3} \to \alpha\xi\Phi$ is rigorously proved and numerically verified for the **all-orders bubble-chain sector** (which remains perturbative up to $\alpha\xi\Phi \sim 1$). Because non-bubble 1PI multi-loop graphs (crossed-photon, rainbow, and vertex-ladder topologies) remain open, the conclusion that **full Furry perturbation theory** survives past $\alpha\chi^{2/3} \sim 1$ up to $\alpha\xi\Phi \sim 1$ is explicitly **conditional** on non-bubble 1PI diagrams not parametrically exceeding $g_{\rm bub} \sim \alpha\xi\Phi$.

## Verification

All analytical claims were independently verified by direct high-precision numerical quadrature of the exact finite-plane-wave Volkov integrals, Podszus–Di Piazza's exact 1-loop polarization operator (`1812.08673` Sec. II), exact 6-diagram QED Double Compton spinor traces, exact 4×4 Dirac spinor traces and closed-form QED impact factors (reproducing Kuraev–Lipatov–Shishkina `hep-ph/0009137` Eq. (3) and Cheng–Wu $\sigma(\gamma\gamma\to 2e^+2e^-)$), and a **direct full 2D $(\varphi_1, \varphi_2)$ numerical calculation of the finite-pulse $r$-bubble chain** ($r = 1, 2, 3, 4$) in [`verify.py`](verify.py) (Python 3 + `numpy` + `scipy` only, no network access, exit code 0, total runtime `21.1 s`, zero warnings).

Verbatim output of `python3 verify.py`:

```text
==============================================================================
SUITE 1: Leading O(alpha) LCFA-Boundary Theorem (NLC & NBW, Pulses 1 & 2)
==============================================================================
  NLC p1 lam=1.00, s=0.50: A_th=0.0438019, A_num=0.0438019, rel_err=1.58e-06
  NLC p1 lam=0.30, s=0.50: A_th=0.4427165, A_num=0.4427132, rel_err=7.42e-06
  NLC p1 lam=3.00, s=0.50: A_th=0.0049071, A_num=0.0049072, rel_err=2.69e-06
  NLC p1 ZERO lam_z=0.053052: val(1e3)=4.108982, val(5e3)=4.109045, |slope|=1.98e-05
  NBW p1 lam_g=1.00, v=0.50: A_th=0.1217157, A_num=0.1217155, rel_err=2.14e-06
  NBW p1 lam_g=3.00, v=0.50: A_th=0.0154620, A_num=0.0154619, rel_err=3.45e-06
  NBW p1 ZERO lam_gz=0.212207: val(1e3)=0.821816, val(5e3)=0.821810, |slope|=2.01e-06
  NLC p2 lam=1.00, s=0.50: A_th=0.1139892, A_num=0.1139892, rel_err=3.96e-08
  NLC p2 lam=0.30, s=0.50: A_th=0.9813474, A_num=0.9813362, rel_err=1.14e-05
  NLC p2 lam=3.00, s=0.50: A_th=0.0129447, A_num=0.0129447, rel_err=1.28e-06
  NLC p2 ZERO lam_z=0.086238: val(1e3)=4.490708, val(5e3)=4.490741, |slope|=1.01e-05
  NBW p2 lam_g=1.00, v=0.50: A_th=0.2485730, A_num=0.2485740, rel_err=3.75e-06
  NBW p2 lam_g=3.00, v=0.50: A_th=0.0397603, A_num=0.0397603, rel_err=1.10e-06
  NBW p2 ZERO lam_gz=0.344951: val(1e3)=0.898153, val(5e3)=0.898149, |slope|=1.41e-06
SUITE 1 PASSED.

==============================================================================
SUITE 2: Exact 1-Loop Polarization Operator (Re & Im, 1812.08673 Sec. II)
==============================================================================
  Re[-dP_b/(a*m^2*eta_g*dv)] ln(xi^2) coeff: th=+0.15468872, num=+0.15468867, rel=3.64e-07
  Im[-dP_b/(a*m^2*eta_g*dv)] ln(xi^2) coeff: th=-0.12171572, num=-0.12171553, rel=1.55e-06
SUITE 2 PASSED.

==============================================================================
SUITE 3: Lambda-Crossover (LCFA <-> KN) & Universal A_NLC(w), A_NBW(w_g)
==============================================================================
  (a) Convergence to massless LCFA along exact destructive zeros lam_k = u*W1/(4*pi*k) (A_log = 0):
    k= 1, lam_k=0.053052: exact=  4.10903, LCFA=  5.45080, ratio=0.75384
    k= 2, lam_k=0.026526: exact=  5.60752, LCFA=  6.86757, ratio=0.81652
    k= 4, lam_k=0.013263: exact=  7.56118, LCFA=  8.65260, ratio=0.87386
    k= 8, lam_k=0.006631: exact=  9.91819, LCFA= 10.90159, ratio=0.90979
    Monotonic approach to 1.0; Richardson extrapolation in lam^(2/3) -> 0.97096
  (b) Convergence to high-energy Klein-Nishina at large lambda (s = 0.5):
    lam=  1.0: C_NLC=0.347064, KN=0.416667, C/KN=0.83295
    lam=  3.0: C_NLC=0.137037, KN=0.138889, C/KN=0.98667
    lam= 10.0: C_NLC=0.042050, KN=0.041667, C/KN=1.00920
    lam= 30.0: C_NLC=0.013986, KN=0.013889, C/KN=1.00699
  (c) Universal integrated coefficients A_NLC(w) and A_NBW(w_g) matching 1812.08673 & 1909.02484:
    A_NLC(w=0.01)/w = 0.491981 (1812.08673 small-w limit = 0.500000)
    A_NLC(w=100)    = 2.821967 (large-w asymp = 2.821744)
    A_NBW(w=0.01)/w = 0.993599 (1812.08673 small-w limit = 1.000000)
    A_NBW(w=50)     = 0.202615 (leading 2/(3pi) = 0.212207, with O(w^-1/2) stat-phase = 0.202612)
SUITE 3 PASSED.

==============================================================================
SUITE 4: Regime IV (Fixed xi, eta -> inf) Tree, radpol & 6-Diagram Double Compton
==============================================================================
  (a) Fixed xi=1.0 tree benchmark dP^(1)/(alpha ds) vs (xi^2 * W1 / (2*eta)) * g(s) (no ln eta):
    eta=  10.0: exact=3.820238e-02, analytic=4.166667e-02, ratio=0.91686
    eta=  50.0: exact=8.205523e-03, analytic=8.333333e-03, ratio=0.98466
    eta= 200.0: exact=2.076662e-03, analytic=2.083333e-03, ratio=0.99680
  (b) Phase-ordering identity (Pulse 1   ): int psi^2(phi) int_phi^inf psi^2 / W^2 = 0.5000000000 (exact = 0.5)
  (b) Phase-ordering identity (Pulse 2   ): int psi^2(phi) int_phi^inf psi^2 / W^2 = 0.5000000000 (exact = 0.5)
  (b) Phase-ordering identity (Asymmetric): int psi^2(phi) int_phi^inf psi^2 / W^2 = 0.5000000000 (exact = 0.5)
  (c) Exact 6-diagram QED soft-photon check (s2=1e-4): M2_DC/(M2_C*eik) = 1.000069
  (d) Direct 2D double-log plateau verification of Channels I, II, III at eta = 1e10:
    s=0.3: CI=0.53034(0.53052), CII=0.38735(0.38810), CIII=0.20625(0.20651) => c_DL=0.56197 (th=0.56256, rel=1.05e-03)
    s=0.5: CI=0.31800(0.31831), CII=0.31804(0.31831), CIII=0.12720(0.12732) => c_DL=0.38161 (th=0.38197, rel=9.35e-04)
    s=0.7: CI=0.22698(0.22736), CII=0.31084(0.31080), CIII=0.12084(0.12098) => c_DL=0.32933 (th=0.32957, rel=7.41e-04)
SUITE 4 PASSED.

==============================================================================
SUITE 5: Exact QED Impact Factors & O(alpha^3) Radiative Trident (Request 1)
==============================================================================
  (a) Phi_{gamma->e+e-}(l_perp^2)/alpha^2 vs KLS (hep-ph/0009137 Eq. 3) & asymptotics:
    l2=  0.0001: exact=0.00015555, KLS=0.00015555, rel=3.64e-12 | small-l2 BH (14/9)*l2=1.55555556e-04 (rel=1.71e-05)
    l2=       1: exact=1.33333333, KLS=1.33333333, rel=0.00e+00
    l2=     100: exact=13.30590415, KLS=13.30590415, rel=4.01e-16
    l2=   1e+04: exact=25.88740778, KLS=25.88740778, rel=1.92e-15 | large-l2 log (8/3)*(ln l2 + 1/2)=25.89424099 (rel=2.64e-04)
  (b) Direct 4x4 Dirac spinor-trace verification of BOTH impact factors:
    Phi_(gamma->ee)(l2= 0.1): exact=0.15294172, Dirac_4x4=0.15294172, rel=1.32e-10
    Phi_(gamma->ee)(l2= 1.0): exact=1.33333333, Dirac_4x4=1.33333333, rel=1.54e-10
    Phi_(gamma->ee)(l2= 4.0): exact=3.82623429, Dirac_4x4=3.82623886, rel=1.19e-06
    dPhi_(e->eg)/ds(l2=1.0, s=0.3): exact=5.95272476, Dirac_4x4=5.95272475, rel=9.44e-10
    dPhi_(e->eg)/ds(l2=1.0, s=0.5): exact=3.19063247, Dirac_4x4=3.19063246, rel=4.49e-10
    dPhi_(e->eg)/ds(l2=1.0, s=0.7): exact=2.20363700, Dirac_4x4=2.20363701, rel=4.48e-09
  (c) Cheng-Wu / Lipatov-Frolov check sigma(gg->2e+2e-)/(alpha^4/m^2): num=1.523996628622, exact=1.523996628624, rel=1.54e-12
      Exact dipole integrals: I_VV=18.4143983221 (7*z3+10), I_VS=6.4143983221 (7*z3-2), I_SS=2.4143983221 (7*z3-6)
  (d) Exact high-energy radiative trident d sigma_RT/ds = (alpha^4/m^2)*C_RT(s) & finite-eta convergence:
    s=0.3: C_RT_exact=7.5469281699, num=7.5469281699, rel=1.09e-12
    s=0.5: C_RT_exact=3.9846024876, num=3.9846024876, rel=1.15e-12
    s=0.7: C_RT_exact=2.6887236965, num=2.6887236965, rel=1.24e-12
    Benchmark interval [0.5, 0.8]: C_RT(I) = 0.8995692263 (num=0.8995692263)
    eta=   1e+02 (s=0.5): C_RT(eta) = 3.53358562 (ratio to inf = 0.8868101)
    eta=   1e+03 (s=0.5): C_RT(eta) = 3.90159906 (ratio to inf = 0.9791690)
    eta=   1e+04 (s=0.5): C_RT(eta) = 3.97139775 (ratio to inf = 0.9966861)
    eta=   1e+06 (s=0.5): C_RT(eta) = 3.98433866 (ratio to inf = 0.9999338)
    eta=   1e+08 (s=0.5): C_RT(eta) = 3.98459808 (ratio to inf = 0.9999989)
SUITE 5 PASSED.

==============================================================================
SUITE 6: Finite-Pulse r-Bubble Chain Calculation (r=1..4) & Saturation (Request 2)
==============================================================================
  (a) Local-bubble input check: exact non-LCFA 1812.08673 Sec. II vs CCF Pi_2(0, chi_l) at lam=1:
    CCF local reference (chi_l=5.0): int dphi Pi_2/(alpha m^2 chi_l) = -0.103629-0.118098j
    xi=   50 (chi= 1.2e+05, s=4.00e-05): non-LCFA/xi = -0.103602-0.118147j (rel Re=2.63e-04, Im=4.13e-04)
    xi=  100 (chi= 1.0e+06, s=5.00e-06): non-LCFA/xi = -0.103624-0.118112j (rel Re=5.49e-05, Im=1.11e-04)
    xi=  200 (chi= 8.0e+06, s=6.25e-07): non-LCFA/xi = -0.103629-0.118102j (rel Re=7.40e-06, Im=2.63e-05)
    xi=  400 (chi= 6.4e+07, s=7.81e-08): non-LCFA/xi = -0.103630-0.118099j (rel Re=4.00e-06, Im=5.71e-06)
  (b) Exact CCF r-bubble chain (r=2,3,4): Mironov-Fedotov alpha*chi^(2/3) scaling:
    chi=1.0e+03: T2/(a^3*Phi*xi*chi^(2/3))=-0.000576-0.000290j, 3|T3/T2|/chi^(2/3)=0.01644, 4|T4/T3|/chi^(2/3)=0.04926
    chi=1.0e+04: T2/(a^3*Phi*xi*chi^(2/3))=-0.000572-0.000324j, 3|T3/T2|/chi^(2/3)=0.01613, 4|T4/T3|/chi^(2/3)=0.04920
    chi=1.0e+05: T2/(a^3*Phi*xi*chi^(2/3))=-0.000571-0.000329j, 3|T3/T2|/chi^(2/3)=0.01609, 4|T4/T3|/chi^(2/3)=0.04920
    chi=1.0e+06: T2/(a^3*Phi*xi*chi^(2/3))=-0.000571-0.000330j, 3|T3/T2|/chi^(2/3)=0.01609, 4|T4/T3|/chi^(2/3)=0.04920
  (c) Exact finite-pulse coefficients I_r[psi1] (Kramers-Kronig Im(I_r)=0 & Torgrimsson r=1):
    r=1: -I_1 = 1.25092163 (Torgrimsson exact 13/(6*sqrt(3)) = 1.25092558, rel=3.16e-06)
    r=1: Re(I_r) = -1.2509216265e+00, Im(I_r) = -1.632e-05 (|Im/Re|=1.30e-05)
    r=2: Re(I_r) = +7.0744401152e-02, Im(I_r) = -4.515e-08 (|Im/Re|=6.38e-07)
    r=3: Re(I_r) = -5.0319839764e-03, Im(I_r) = +7.198e-11 (|Im/Re|=1.43e-08)
    r=4: Re(I_r) = +3.9764250792e-04, Im(I_r) = +8.048e-13 (|Im/Re|=2.02e-09)
  (d) Direct full 2D (phi1, phi2) finite-pulse r-bubble chain T_bub^{(r+1)} (Pulse 1):
    Slope r=2 (xi=200): num=+1.098e+00-2.2458e+02j, th=-2.2519e+02j (Im_rel=2.71e-03, |Re/Im|=4.89e-03)
    Slope r=3 (xi=200): num=-1.185e+00+1.0624e+03j, th=+1.0678e+03j (Im_rel=5.09e-03, |Re/Im|=1.12e-03)
    Slope r=4 (xi=200): num=+1.758e+00-4.1926e+03j, th=-4.2191e+03j (Im_rel=6.29e-03, |Re/Im|=4.19e-04)
    Diff T(eta)-T(0.5*eta) r=2: num=+2.397e+00-3.1150e+02j, th=-3.1217e+02j (Im_rel=2.18e-03, |Re/Im|=7.70e-03)
    Diff T(eta)-T(0.5*eta) r=3: num=-2.558e+00+1.4726e+03j, th=+1.4803e+03j (Im_rel=5.23e-03, |Re/Im|=1.74e-03)
    Diff T(eta)-T(0.5*eta) r=4: num=+3.822e+00-5.8117e+03j, th=-5.8489e+03j (Im_rel=6.37e-03, |Re/Im|=6.58e-04)
    Saturation along lam=1 (exact asymp: 3|T3/T2|/xi -> 0.07113, 4|T4/T3|/xi -> 0.07902):
      xi=   50 (chi= 1.2e+05, chi^(2/3)=   2500): 3|T3/T2|/xi=0.06945 (rel=2.35e-02), 4|T4/T3|/xi=0.07811 (rel=1.16e-02)
      xi=  100 (chi= 1.0e+06, chi^(2/3)=  10000): 3|T3/T2|/xi=0.06957 (rel=2.19e-02), 4|T4/T3|/xi=0.07823 (rel=1.00e-02)
      xi=  200 (chi= 8.0e+06, chi^(2/3)=  40000): 3|T3/T2|/xi=0.06976 (rel=1.92e-02), 4|T4/T3|/xi=0.07834 (rel=8.65e-03)
      xi=  400 (chi= 6.4e+07, chi^(2/3)= 160000): 3|T3/T2|/xi=0.06993 (rel=1.69e-02), 4|T4/T3|/xi=0.07842 (rel=7.63e-03)
  (e) Multi-cycle pulse-duration scaling I_r[psi_Phi] ~ Phi^r (g_bub ~ alpha*xi*Phi):
    Phi= 2.0: I_1/Phi^1=-1.11143e+00, I_2/Phi^2=+5.73621e-02, I_3/Phi^3=-3.73433e-03, I_4/Phi^4=+2.70266e-04 | |I3/I2|/Phi=0.06510
    Phi= 4.0: I_1/Phi^1=-1.02825e+00, I_2/Phi^2=+4.90709e-02, I_3/Phi^3=-2.95427e-03, I_4/Phi^4=+1.97752e-04 | |I3/I2|/Phi=0.06020
    Phi= 8.0: I_1/Phi^1=-1.00601e+00, I_2/Phi^2=+4.69349e-02, I_3/Phi^3=-2.76204e-03, I_4/Phi^4=+1.80713e-04 | |I3/I2|/Phi=0.05885
SUITE 6 PASSED.

==============================================================================
ALL 6 VERIFICATION SUITES PASSED in 21.1s!
==============================================================================
```

## Sources

- **Problem specification:** Physics Commons `PC-7478` / `PC-007478`, *High-$\chi$ radiative corrections in finite laser pulses outside the locally constant regime*, <https://openrsi.foundation/openrsi-physics/#commons/p/PC-7478> (revised from GitHub Issue `#15126`).
- **Listed sources:**
  1. G. Sarri, B. King, T. G. Blackburn, A. Ilderton et al., *Input to the European Strategy for Particle Physics: Strong-Field Quantum Electrodynamics*, Eur. Phys. J. Plus **140**, 1151 (2025), [`arXiv:2504.02608`](https://arxiv.org/abs/2504.02608).
  2. T. Podszus and A. Di Piazza, *High-energy behavior of strong-field QED in an intense plane wave*, Phys. Rev. D **99**, 076004 (2019), [`arXiv:1812.08673`](https://arxiv.org/abs/1812.08673).
  3. A. Ilderton, *Note on the conjectured breakdown of QED perturbation theory in strong fields*, Phys. Rev. D **99**, 085002 (2019), [`arXiv:1901.00317`](https://arxiv.org/abs/1901.00317).
  4. J. P. Edwards and A. Ilderton, *Resummation of background-collinear corrections in strong field QED*, Phys. Rev. D **103**, 016004 (2021), [`arXiv:2010.02085`](https://arxiv.org/abs/2010.02085); and T. Podszus and A. Di Piazza, *First-order strong-field QED processes including the damping of particle states*, Phys. Rev. D **103**, 056009 (2021), [`arXiv:2103.14637`](https://arxiv.org/abs/2103.14637).
  5. M. Selivanov, A. A. Mironov, M. Alexeenko, and A. M. Fedotov, *Cutting rules in strong field QED with application to trident pair production*, [`arXiv:2605.12479`](https://arxiv.org/abs/2605.12479) (2026).
- **Supporting SFQED & QED impact-factor literature:**
  6. E. A. Kuraev, L. N. Lipatov, and T. V. Shishkina, *QED radiative corrections to impact factors*, [`arXiv:hep-ph/0009137`](https://arxiv.org/abs/hep-ph/0009137) (2000) (presenting the Cheng–Wu / Lipatov–Frolov QED impact factors and $\sigma(\gamma\gamma\to 2e^+2e^-)$).
  7. S. Bakmaev, E. Bartoš, M. V. Galynskii, and E. A. Kuraev, *QED processes in peripheral kinematics at polarized photon-photon and photon-electron colliders*, [`arXiv:hep-ph/0403111`](https://arxiv.org/abs/hep-ph/0403111) (2004); C. Carimalo, A. Schiller, and V. G. Serbo, Eur. Phys. J. C **31**, 69 (2003), [`arXiv:hep-ph/0303257`](https://arxiv.org/abs/hep-ph/0303257).
  8. V. Dinu and G. Torgrimsson, *Single and double nonlinear Compton scattering*, Phys. Rev. D **99**, 096018 (2019), [`arXiv:1811.00451`](https://arxiv.org/abs/1811.00451).
  9. A. Ilderton, *Exact results for scattering on ultra-short plane wave backgrounds*, Phys. Rev. D **100**, 125018 (2019), [`arXiv:1909.02484`](https://arxiv.org/abs/1909.02484).
  10. A. A. Mironov, S. Meuren, and A. M. Fedotov, *Resummation of QED radiative corrections in a strong constant crossed field*, Phys. Rev. D **102**, 053005 (2020), [`arXiv:2003.06909`](https://arxiv.org/abs/2003.06909).
  11. A. Di Piazza and M. A. Lopez-Lopez, *One-loop vertex correction in a plane wave*, Phys. Rev. D **102**, 076018 (2020), [`arXiv:2006.15370`](https://arxiv.org/abs/2006.15370).
  12. G. Torgrimsson, *Nonlinear trident in the high-energy limit: Nonlocality, Coulomb field and resummations*, Phys. Rev. D **102**, 096008 (2020), [`arXiv:2007.08492`](https://arxiv.org/abs/2007.08492).
  13. A. A. Mironov and A. M. Fedotov, *Structure of radiative corrections in a strong constant crossed field in the bubble-chain approximation*, Phys. Rev. D **105**, 053006 (2022), [`arXiv:2109.00634`](https://arxiv.org/abs/2109.00634).
  14. T. Podszus, V. Dinu, and A. Di Piazza, *Nonlinear Compton scattering and nonlinear Breit-Wheeler pair production including the damping of particle states*, Phys. Rev. D **106**, 056014 (2022), [`arXiv:2206.10345`](https://arxiv.org/abs/2206.10345).
  15. A. Fedotov, A. Ilderton, F. Karbstein, B. King, D. Seipt, H. Taya, and G. Torgrimsson, *Advances in QED with intense background fields*, Phys. Rept. **1010**, 1 (2023), [`arXiv:2203.00019`](https://arxiv.org/abs/2203.00019).
  16. U. Hernandez Acosta and B. Kämpfer, *Nonlinear Compton scattering along paths in the $(a_0,\eta)$ plane*, Phys. Rev. D **110**, 016024 (2024), [`arXiv:2403.19034`](https://arxiv.org/abs/2403.19034).

## Comparison with known results

- **Prior Physics Commons submissions:** This revises Issue `#15126` (the sole prior submission for `PC-7478`) in full response to both reviewer requests (see [`CHANGES.md`](CHANGES.md)).
- **Podszus & Di Piazza (`1812.08673`) and Ilderton (`1901.00317`):** Established the non-commutativity of the CCF ($\xi\to\infty$ at fixed $\eta$) and high-energy ($\eta\to\infty$ at fixed $\xi$) limits for 1-loop 2-point functions and total probabilities. Our results extend this in three directions: (i) we solve the **LCFA-boundary scaling limit** $\lambda = \eta/\xi^2 = \mathcal{O}(1)$ ($\xi,\eta\to\infty$), establishing the universal finite-pulse collinear transition-radiation logarithm $\propto [1-\cos(\Delta\Phi)]\alpha\ln(\xi^2)$ (and $\sin(\Delta\Phi)\alpha\ln(\xi^2)$ in the real parts), destructive-interference zeros, and exact cancellation of $\ln^2(\xi^2)$ via $\tilde{\mathscr{I}}_{Z,R,S}(\xi)$; (ii) for the fixed-$s$ inclusive benchmark $P_{\rm inc}(\mathcal{I})$ at fixed $\xi, \eta\to\infty$, we show that higher-order radiative corrections do **not** fall with $\eta$: $\delta P_{\rm inc}^{(2)}/P^{(1)}$ grows as $\alpha c_{\rm DL}(\mathcal{I})\ln^2(2\eta)$ via 1-step double Compton, and $P_{\rm RT}^{(3)}/P^{(1)}$ grows linearly as $\alpha^2\eta$ via $t$-channel radiative trident with exact closed-form cross section $C_{\rm RT}(s)$; (iii) we tighten the fixed-$s$ LCFA validity condition from $\eta \ll \xi^2$ to $\eta \ll \xi^2/\ln^3(\xi^2)$ away from destructive zeros.
- **Cheng & Wu (1969/1970), Lipatov & Frolov (1971), and Kuraev–Lipatov–Shishkina (`hep-ph/0009137`):** Derived the canonical high-energy QED impact-factor formalism and photon-to-pair impact factor $\Phi_{\gamma\to e^+e^-}(\bm{l}_\perp^2)$, yielding $\sigma(\gamma\gamma\to 2e^+2e^-) = \frac{\alpha^4}{36\pi m^2}(175\zeta(3)-38)$. Pairing $\Phi_{\gamma\to e^+e^-}$ with the exact massive $e\to e\gamma(s)$ impact factor in the same canonical normalization yields the exact closed-form $\eta$-independent radiative trident differential cross section $C_{\rm RT}(s) = \frac{1}{6\pi s}[(1-s)(35\zeta(3)+14)+s^2(35\zeta(3)-4)]$ controlling $\mathcal{O}(\alpha^3)$ overtaking in Regime IV.
- **Ilderton (`1909.02484`):** Obtained $\frac{4\alpha}{3\pi}\ln\xi$ for NBW in singular $\delta$-function pulses at fixed $\eta$, $\xi\to\infty$. We show that in **smooth finite pulses**, logarithmic scaling nonetheless emerges along $\lambda = \eta/\xi^2 = \mathcal{O}(1)$ via smooth ponderomotive phase kicks, and $\mathcal{A}_{\rm NBW}(w_\gamma)\alpha\ln(\xi^2)$ recovers Ilderton's exact $\frac{4\alpha}{3\pi}\ln\xi$ for $w_\gamma \gg 1$.
- **Edwards & Ilderton (`2010.02085`):** Resummed laser-collinear emissions/loops for $s \ll 1$ into $\exp(-\text{const}\cdot\alpha\xi^2/\eta^2)$, which vanishes as $\alpha/(\lambda\eta) \to 0$ at fixed nonzero $s = \mathcal{O}(1)$.
- **Torgrimsson (`2007.08492`), Mironov–Meuren–Fedotov (`2003.06909`), and Mironov–Fedotov (`2109.00634`):** Torgrimsson identified the $\chi^{2/3}/\xi \sim 1$ ($\eta \sim \xi^{1/2}$) breakdown of LCFA for 2-loop trident and established its high-energy Coulomb+plane-wave form ($\frac{13\alpha^2\xi}{6\sqrt{3}\pi}[\int|\psi'|d\varphi]\ln\chi$ at $\xi\gg 1$). Mironov et al. derived the CCF all-orders $r$-bubble mass operator scaling with $g_{\rm RN} = \alpha\chi^{2/3}$ while noting that non-bubble 1PI topologies remain open. Generalizing the bubble-chain photon propagator to an arbitrary finite plane wave via its exact lightfront Dyson equation, we derive and numerically compute the full 2D $(\varphi_1,\varphi_2)$ finite-pulse $r$-bubble chain ($r=1,2,3,4$), recovering Torgrimsson at $r=1$ to $3.2\times 10^{-6}$, proving exact saturation of $g_{\rm bub}: \alpha\chi^{2/3} \to \alpha\xi\Phi$ across $\eta \sim \Phi^{3/2}\xi^{1/2}$, discovering an exact Kramers–Kronig vanishing of the leading real $\ln\eta$ term ($\operatorname{Im}\mathcal{I}_r[\psi]\equiv 0$), and keeping the survival of full Furry perturbation theory up to $\alpha\xi\Phi\sim 1$ explicitly conditional on non-bubble 1PI diagrams.
- **Podszus–Di Piazza (`2103.14637`), Podszus–Dinu–Di Piazza (`2206.10345`), and Selivanov et al. (`2605.12479`):** Established external-leg damping and general plane-wave cutting rules (`scatterpol` and `radpol`). We apply their unitarity structure outside LCFA to prove outgoing-$e^-$ damping cancels in $N_{\rm inc}$ while `radpol` and incoming-$e^-$ damping survive with exact phase-ordering factor $1/2$ in Regime IV and enter coherently with 1-loop dispersion in Regime III.
- **Hernandez Acosta & Kämpfer (`2403.19034`):** Mapped tree-level NLC across $(a_0,\eta)$ in an infinite monochromatic wave ($W_\psi = \infty$), where finite-pulse collinear transition-radiation logarithms and destructive zeros do not occur.
