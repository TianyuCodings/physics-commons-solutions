# PC-881: Deterministic photon–photon gates mediated by single emitters

# PC-000881: Fundamental Bounds, Refutations, and Detuned-Cavity Polariton Enhancement for Passive Single-Emitter Photonic CZ Gates

## Result

We establish four tightly connected theoretical and numerical results governing **passive, single-pass, two-photon controlled-Z (CZ) gates** mediated by a **single two-level quantum emitter** in a dual-rail KLM-type interferometer (the passive scattering regime cited in PC-000881), evaluated under the full two-qubit Haar measure on $\mathbb{C}^4$:

1. **Rigorous Sobolev / Gagliardo–Nirenberg No-Go Theorems for a Bare Chiral Two-Level Emitter**:
   - Under arbitrary **exact single-photon dispersion compensation** ($h = e^{i\phi_0} S_1 f$, so $|a| = 1$) and arbitrary complex input wavepackets $f \in L^2(\mathbb{R})$, we prove algebraically (Theorem 1) that the two-photon overlap satisfies $\operatorname{Re}(b_{\mathrm{disp}}[f]) \ge -\tfrac{1}{2}$ and the full two-qubit Haar average gate fidelity obeys
     $$\max_{\phi_0 \in \mathbb{R}}\, \bar{F}_{\mathrm{CZ}}\!\big(e^{-i\phi_0}, e^{-2i\phi_0} b_{\mathrm{disp}}[f]\big) \le \frac{31}{40} = 77.50\%,$$
     uniquely attained (up to global phase and time shift) by the hyperbolic-secant soliton $c(t) = \tfrac{\sqrt{3}}{2}\operatorname{sech}(\gamma t / 2)$.
   - Allowing **arbitrary complex input and output reference wavepackets** $(f, h) \in L^2(\mathbb{R}) \times L^2(\mathbb{R})$ (covering arbitrary lossless passive linear optical dispersion filters on every rail), we prove via an $H^1(\mathbb{R})$ orthogonal decomposition, $H^{-1}(\mathbb{R})$ partial-fraction identity, Hilbert-space Pythagoras, and certified 5D interval branch-and-bound (Theorem 2) that
     $$\bar{F}_{\mathrm{CZ}}(f, h) \le 92.9\% \quad (\text{all real } f, h), \qquad \bar{F}_{\mathrm{CZ}}(f, h) \le 98.0\% < 99\% \quad (\text{all complex } f, h),$$
     with the continuous upper-bound functional peaking at $92.81\%$ (real) and $96.54\%$ (complex). This rigorously proves that no bare chiral two-level emitter in a passive single-pass interferometer can reach the $99\%$ PC-000881 benchmark regardless of pulse shaping or lossless linear filtering.
   - Numerically, analytic-gradient optimization over $L^2(\mathbb{R})\times L^2(\mathbb{R})$ locates the bare-emitter optimum at $\bar{F}_{\mathrm{CZ}} = 83.11\%$ ($a = 0.9430$, $b = -0.7568$), attained by a real time-reversal-symmetric pair $h(t) = -f(t_0 - t)$ satisfying $|\tilde{h}(\omega)| = |\tilde{f}(\omega)|$ identically (hence realizable with a $100\%$ lossless passive all-pass dispersion filter on the $|0\rangle_L$ rail), compared to $80.55\%$ for arbitrary pulses with a simple passive delay and $80.17\%$ for Gaussian pulses with a simple passive delay. For finite waveguide coupling efficiency $\beta < 1$, we obtain the exact non-Hermitian survival probabilities $(\eta_1, \eta_2)$ and uncover the saturation-induced anomaly $\eta_2 > \eta_1$ (at $\beta = 0.98$: $\eta_1 = 94.42\%$, $\eta_2 = 96.16\%$, Haar-averaged efficiency $\bar{\eta} = 96.25\%$, unpostselected $\bar{F}_{\mathrm{CZ}} = 79.95\%$).

2. **Refutation of the "60% Gaussian Ceiling" of Duda & Kok (`arXiv:2609.26429`)**:
   - We prove algebraically that Duda & Kok's Eq. (13) is identical to the full two-qubit Haar average $\bar{F}_{\mathrm{CZ}}(I_1, J_2)$ and that for any completely **linear, non-interacting** phase shifter ($t(\omega) = e^{i\phi}$, $I_2 = 0$, zero entanglement) it evaluates to
     $$\bar{F}_{\mathrm{CZ}}^{\mathrm{lin}}(\phi) = \frac{1}{2} - \frac{1}{10}\cos(2\phi) \le \frac{3}{5} = 60.0\%,$$
     maximized at the separable product unitary $S \otimes S = \operatorname{diag}(1, i, i, -1)$.
   - Stage-by-stage scattering verification at all four optimal crosses of their Fig. 6 ($N = 1, 2, 5, 8$; $g/\Gamma = 0.81, 1.71, 4.44, 7.14$; FWHM $\sigma/\Gamma = 0.05$; $\Delta_0 = g/\sqrt{2}$) proves their optimizer locked onto the linear condition $N \arg t(g/\sqrt{2}) = \pi/2$, predicting $g^*(N)/\Gamma = [\sqrt{2}\tan(\pi/(4N))]^{-1} \approx 0.9003 N$. At all four points, the true conditional nonlinear phase vanishes ($\Delta\phi_{\mathrm{NL}} = +0.0353\pi, +0.0252\pi, +0.0102\pi, +0.0063\pi$) and turning the emitter nonlinearity **off** strictly *increases* their fidelity ($\bar{F}_{\mathrm{DK}} = 57.48\%, 58.66\%, 59.50\%, 59.70\% < \bar{F}_{\mathrm{lin}} = 58.97\%, 59.67\%, 59.94\%, 59.98\%$).
   - Restoring passive single-qubit delay and phase compensation on the exact same $N = 1$ resonant emitter–cavity system raises **Gaussian**-pulse fidelity to **$\bar{F}_{\mathrm{CZ}} = 82.49\%$** ($\kappa/g = 3.0$, a $+25.0$ percentage-point increase over their $N = 1$ result and $+22.5$ percentage points above their stated $60\%$ ceiling).

3. **Refutation of the Claimed 99.1% Passive Single-Emitter Gate of Tian & Chen (`arXiv:2312.10719`)**:
   - Using exact photon-conservation Wigner-delay identities ($\tau_n = \langle t \rangle_{\mathrm{out}}^{(n)} - \langle t \rangle_{\mathrm{in}}^{(n)} = \tfrac{1}{n}\int_{-\infty}^\infty \langle \hat{N}_{\mathrm{tot}}(t)\rangle_n\,dt$), the exact continuous Lyapunov equation for $\tau_1$, and independent 4th-order Runge–Kutta (RK4) time-domain scattering, we show that Tian & Chen's Table I fidelities ($F_{\mathrm{CZ}} = 0.895, 0.970, 0.988, 0.991$ for $N = 1, 2, 3, 4$ resonant cavities coupled to one two-level emitter) arise from evaluating their Eqs. (11) and (12) at **incompatible time displacements** $T_1 \ne T_2$ ($T_1 - T_2 = 1.15/g, 1.00/g, 1.00/g, 0.95/g$).
   - Two-level emitter saturation forces the two-photon wavepacket to exit strictly earlier than the single-photon wavepacket by a nearly $N$-invariant Wigner delay gap $\tau_1 - \tau_2 = 1.085/g, 0.982/g, 0.983/g, 0.993/g$. Under any physical **common** reference delay $T$ (allowing optimal single-qubit phase $\phi_0$), their Table I gates collapse to **$\bar{F}_{\mathrm{CZ}} = 73.58\%, 77.95\%, 78.75\%, 78.72\%$** (with cross-evaluated overlaps $|O_2(T_1)| \approx 0.33\text{--}0.35$ and $|O_1(T_2)| \approx 0.58\text{--}0.61$).

4. **Detuned Strong-Coupling Polariton & Leaky Band-Edge Single-Emitter Passive Gates Reaching 92.87%**:
   - Using an exact rank-1 two-boson bubble representation for arbitrary lossless 1-port passive $N$-cavity networks coupled to one two-level emitter (verified independently to $< 10^{-5}$ by 4th-order RK4 time-domain scattering of the full two-excitation Schrödinger equation), we prove exact reciprocity $t(\omega)s_e^*(\omega) = s_e(\omega)$, implying that reciprocity-symmetric optimal $(f, h)$ pairs automatically obey $|\tilde{h}(\omega)| = |\tilde{f}(\omega)|$ and are realizable with $100\%$ lossless passive all-pass dispersion filters.
   - Exploiting emitter–cavity detuning and two-photon polariton / leaky band-edge quasi-bound interference breaks the bare-emitter ceiling ($83.11\%$) and resonant-chain performance, achieving (in the lossless limit, $100\%$ efficiency): **$86.37\%$** ($N=1$ resonant, $\kappa/g = 0.40$), **$86.90\%$** ($N=1$ detuned, $\Delta_{ec} = 0.72g, \kappa/g = 1.25$), **$90.22\%$** ($N=2$ detuned chain), **$91.41\%$** ($N=2$ general Fano coupling), **$92.03\%$** ($N=3$ detuned chain), **$92.77\%$** ($N=4$ detuned chain; even exact dispersion matching $a=1$ reaches $90.60\%$), and **$92.87\%$** ($N=5$ detuned chain).
   - Comparing against a semi-infinite ($N = \infty$) coupled-resonator optical waveguide (CROW) shows why finite-$Q$ leaky band-edge resonances outperform an infinite photonic bandgap: true discrete atom–photon bound states outside the band trap two-photon amplitude (reducing propagating survival to $94.01\%$), whereas finite $N$-cavity chains return $100\%$ of both photons while saturating rapidly near $\approx 93\%$ by $N = 5$ — still $\sim 6$ percentage points below the $99\%$ benchmark.

## Claim

partial result

## Which open part

PC-000881 asks either for an experiment realizing a single-emitter-mediated optical two-photon entangling gate reaching $\bar{F}_{\mathrm{CZ}} \ge 99\%$ and end-to-end two-photon efficiency $\eta \ge 90\%$ without postselection, or for a proof that an unavoidable physical mechanism keeps single-emitter gates below that benchmark. The problem statement specifically highlights the open theoretical status of **passive** single-emitter scattering schemes, quoting Duda & Kok's `arXiv:2609.26429` ceiling near $60\%$ for Gaussian wave packets.

This contribution resolves the theoretical landscape for **passive single-pass KLM-type scattering gates mediated by a single two-level emitter**:
- It provides a **rigorous no-go proof** ($\bar{F}_{\mathrm{CZ}} \le 98.0\% < 99\%$ over all complex $(f, h) \in L^2(\mathbb{R})\times L^2(\mathbb{R})$, and $\le 77.50\%$ under exact single-photon dispersion matching) for a bare chiral two-level emitter.
- It **refutes** both extremes in the recent literature: Duda & Kok's claimed $60\%$ Gaussian ceiling (which is a non-entangling linear-phase artifact) and Tian & Chen's claimed $99.1\%$ single-emitter $N=4$ cavity-chain gate (which relies on incompatible one- and two-photon time shifts and collapses to $78.72\%$ under a common delay).
- It **constructs and verifies** detuned strong-coupling and leaky band-edge passive single-emitter cavity architectures reaching $\bar{F}_{\mathrm{CZ}} = 86.90\%$ ($N=1$) and $92.87\%$ ($N=5$) at $100\%$ lossless efficiency.

**Scope boundaries (what remains open)**: Our analytical no-go bounds govern *passive single-pass scattering* off a single two-level emitter in a Markovian chiral waveguide (and our numerical evidence covers passive $N$-cavity linear networks up to $N=5$ and $N=\infty$ CROWs). They do **not** rule out active sequential protocols (Duan & Kimble 2004; Hacker et al. 2016), active time-modulated / multi-pass trapping schemes (Pettersson et al. `arXiv:2603.10805`), multi-emitter chiral arrays (Schrinski et al. `arXiv:2112.11328`; Levy-Yeyati et al. `arXiv:2407.06283`), or an experimental realization achieving the $(99\%, 90\%)$ benchmark.

## Derivation

### 1. Full Two-Qubit Haar Gate Fidelity Metric

Following the upheld Physics Commons Issue `#4751` clarification, we evaluate average gate fidelity under the full two-qubit Haar measure on $\mathbb{C}^4$. Consider a dual-rail KLM-type passive CZ interferometer composed of two balanced 50:50 beam splitters and two identical nonlinear sign (NS) units on the $|1\rangle_L$ rails (with optional lossless passive linear optical dispersion/delay/phase elements mapping the input wavepacket $f$ to a common target output reference mode $h$ on the $|0\rangle_L$ rails). Projected onto the single-mode reference wavepacket $h$ per output rail, the logical operator is diagonal:
$$M = \operatorname{diag}(1, a, a, b), \qquad a = \langle h | S_1 | f \rangle, \qquad b = \langle h \otimes h | S_2 | f \otimes f \rangle,$$
where $S_1$ and $S_2$ are the exact one- and two-photon scattering operators of one NS unit (on $|11\rangle_L$, Hong–Ou–Mandel bunching at the first 50:50 beam splitter sends both photons into one NS unit as $\tfrac{1}{\sqrt{2}}(|2,0\rangle - |0,2\rangle)$, and the second beam splitter recombines them into $|11\rangle_L$ with amplitude $b$).

Using the exact second-moment Haar identity on $\mathbb{C}^d$ ($d = 4$),
$$\int d\mu(\psi)\, |\langle \psi | A | \psi \rangle|^2 = \frac{|\operatorname{Tr} A|^2 + \operatorname{Tr}(A^\dagger A)}{d(d+1)},$$
with $A = U_{\mathrm{CZ}}^\dagger M = \operatorname{diag}(1, a, a, -b)$ and $d(d+1) = 20$, we obtain the exact full two-qubit Haar average gate fidelity:
$$\bar{F}_{\mathrm{CZ}}(a, b) = \frac{|1 + 2a - b|^2 + 1 + 2|a|^2 + |b|^2}{20}. \tag{1}$$
For a general non-unitary (lossy) NS unit with survival probabilities $\eta_1 = \|S_1 f\|^2$ and $\eta_2 = \|S_2 (f\otimes f)\|^2$, the end-to-end two-photon efficiency averaged over all two-qubit Haar inputs is $\bar{\eta} = \tfrac{1}{4}\operatorname{Tr}(\operatorname{diag}(1, \eta_1, \eta_1, \eta_2)) = \tfrac{1}{4}(1 + 2\eta_1 + \eta_2)$.

---

### 2. Exact $H^1(\mathbb{R})$ Formulation and Sobolev No-Go Theorems for a Bare Chiral Two-Level Emitter

For a bare two-level emitter chirally coupled to a lossless 1D waveguide with decay rate $\gamma > 0$, rescale time $t \to \gamma t$ and frequency $\omega \to \omega/\gamma$ (setting $\gamma = 1$ without loss of generality). In the rotating frame at emitter resonance, the input–output relations are $\dot{\hat{\sigma}}_- = -\tfrac{1}{2}\hat{\sigma}_- + \hat{\sigma}_z \hat{a}_{\mathrm{in}}(t)$ and $\hat{a}_{\mathrm{out}}(t) = \hat{a}_{\mathrm{in}}(t) + \hat{\sigma}_-(t)$. For a normalized single-photon input $f \in L^2(\mathbb{R})$, the emitter amplitude $c(t) = \langle 0 | \hat{\sigma}_-(t) | 1_f \rangle$ obeys
$$c'(t) + \frac{1}{2} c(t) = -f(t), \qquad f_1(t) \equiv (S_1 f)(t) = f(t) + c(t) = \frac{1}{2} c(t) - c'(t), \tag{2}$$
corresponding in frequency space ($\tilde{f}(\omega) = (2\pi)^{-1/2}\int f(t) e^{i\omega t} dt$) to $t(\omega) = (\omega - i/2)/(\omega + i/2)$.

For two identical incoming photons $\tfrac{1}{\sqrt{2}}\iint f(t_1) f(t_2) \hat{a}_{\mathrm{in}}^\dagger(t_1)\hat{a}_{\mathrm{in}}^\dagger(t_2)|0\rangle$, causality and two-level saturation ($\hat{\sigma}_+^2 = 0$) determine the exact post-first-emission emitter amplitude $e_{\mathrm{out}}(t_2; t_1)$ for $t_2 > t_1$: before $t_1$, the singly excited emitter amplitude with one photon still incoming at $t_2$ factors as $c(t) f(t_2)$. When the first photon exits at $t_1$, the emitter remains excited only if the incoming photon at $t_1$ passes straight through an already-excited emitter, giving initial condition $e_{\mathrm{out}}(t_1^+; t_1) = c(t_1) f(t_1)$, whereas the non-interacting trajectory $f_1(t_1) c(t)$ has value $(f(t_1) + c(t_1)) c(t_1)$ at $t_1$. Subtracting the two yields a homogeneous decay $\Delta e(t_2; t_1) = -c(t_1)^2 e^{-\frac{1}{2}(t_2 - t_1)}$, and hence the exact two-photon output wavefunction for all $t_1, t_2 \in \mathbb{R}$:
$$\psi_{\mathrm{out}}(t_1, t_2) = f_1(t_1) f_1(t_2) - c(t_<)^2 e^{-\frac{1}{2}(t_> - t_<)}, \qquad t_< = \min(t_1, t_2),\; t_> = \max(t_1, t_2). \tag{3}$$

For any normalized target mode $h \in L^2(\mathbb{R})$, define the backward-filtered amplitude $q(t) \equiv \int_t^\infty h^*(s) e^{-\frac{1}{2}(s-t)} ds$, which obeys
$$q'(t) - \frac{1}{2} q(t) = -h^*(t) \iff h^*(t) = \frac{1}{2} q(t) - q'(t). \tag{4}$$
Equipping $H^1(\mathbb{R})$ with the inner product $\langle u, v \rangle_{H^1} \equiv \int_{-\infty}^\infty (u'^* v' + \tfrac{1}{4} u^* v)\,dt$, integration by parts immediately yields three exact identities:
$$\|c\|_{H^1} = \|f\|_{L^2} = 1, \qquad \|q\|_{H^1} = \|h\|_{L^2} = 1, \qquad a = \int_{-\infty}^\infty h^* f_1\, dt = \langle q^*, c \rangle_{H^1}, \tag{5}$$
$$b - a^2 = -2\int_{-\infty}^\infty h^*(t) c(t)^2 q(t)\, dt = \int_{-\infty}^\infty \big(2 c^2 q q' - c^2 q^2\big) dt = +2\int_{-\infty}^\infty c(t) q(t)^2 f(t)\, dt. \tag{6}$$

#### Sharp 1D Sobolev / Gagliardo–Nirenberg Constants
For every $r \in H^1(\mathbb{R})$ with $A \equiv \|r\|_{H^1}^2 = \int ((r')^2 + \tfrac{1}{4}r^2)\,dt$, the sharp 1D Sobolev and Gagliardo–Nirenberg inequalities (attained by $e^{-|t|/2}$, $\operatorname{sech}(t/2)$, and $\operatorname{sech}^{1/2}(t)$ respectively) are:
$$\|r\|_\infty^2 \le A, \qquad \int_{-\infty}^\infty |r(t)|^4\, dt \le K_4 A^2 \;\; \left(K_4 = \frac{3}{2}\right), \qquad \int_{-\infty}^\infty |r(t)|^6\, dt \le K_6 A^3 \;\; \left(K_6 = \frac{256}{27\pi^2}\right). \tag{7}$$

#### Theorem 1 (Exact Dispersion-Matched Ceiling Over All Complex $f \in L^2(\mathbb{R})$)
Set $h = e^{i\phi_0} S_1 f$, so $a = e^{-i\phi_0}$ and $b = e^{-2i\phi_0} b_{\mathrm{disp}}[f]$, where $b_{\mathrm{disp}}[f]$ corresponds to $q = c^*$. Writing $c(t) = r(t) e^{i\theta(t)}$ with $r = |c| \ge 0$ and $\theta \in \mathbb{R}$, we have
$$1 = \|c\|_{H^1}^2 = \underbrace{\int_{-\infty}^\infty \big((r')^2 + \tfrac{1}{4}r^2\big) dt}_{A \in (0, 1]} + \underbrace{\int_{-\infty}^\infty r^2 (\theta')^2\, dt}_{1 - A \ge 0}, \tag{8}$$
and substituting $q = c^*$ into Eq. (6) gives the exact real and imaginary parts:
$$b_{\mathrm{disp}}[f] = (1 - \delta_r) + i y, \qquad \delta_r \equiv \int_{-\infty}^\infty r^4\, dt, \qquad y \equiv -2\int_{-\infty}^\infty r^4 \theta'\, dt. \tag{9}$$
By Eq. (7) and Cauchy–Schwarz on $y = -2\int (r^3)(r\theta')\,dt$:
$$0 \le \delta_r \le \frac{3}{2} A^2 \le \frac{3}{2} \implies \operatorname{Re}\big(b_{\mathrm{disp}}[f]\big) \ge -\frac{1}{2}, \tag{10}$$
$$y^2 \le 4(1 - A)\int_{-\infty}^\infty r^6\, dt \le 4(1 - A)\min\!\big(K_6 A^3,\; A \delta_r\big). \tag{11}$$
Note the exact cancellation $\max_{A\in[0,1]} K_6 A^3(1-A) = \tfrac{256}{27\pi^2}\cdot\tfrac{27}{256} = \pi^{-2}$, giving $|y| \le 2/\pi$.

Expanding $20\,\bar{F}_{\mathrm{CZ}}(e^{-i\phi_0}, e^{-2i\phi_0}(1 - \delta_r + i y))$ gives
$$20\,\bar{F}_{\mathrm{CZ}} \le P(\phi_0; A, \delta_r, |y|) \equiv 8 + 2(\delta_r^2 + y^2) + 4\sin^2\phi_0\,(1 - \delta_r) + 2(2\cos\phi_0 - 1)\delta_r + 4|\sin\phi_0|(1 + \cos\phi_0)|y|. \tag{12}$$
We prove $P \le 15.5$ ($\bar{F}_{\mathrm{CZ}} \le \tfrac{31}{40} = 77.50\%$) purely algebraically across all five exhaustive cases:
- **Case 1 ($\cos\phi_0 \le 0$)**: $P \le 12 - 6\delta_r + 2\delta_r^2 + 2y^2 + 4|y| \le 12 + \tfrac{8}{\pi^2} + \tfrac{8}{\pi} = 15.357 < 15.5$.
- **Case 2 ($\cos\phi_0 > 0$, $\delta_r \in [0, 2/3]$)**: Maximizing $4(1-c^2)(1-\delta_r) + 2(2c-1)\delta_r$ over $c \in [0,1]$ yields $4 - 6\delta_r + \delta_r^2/(1-\delta_r)$, while $|\sin\phi_0|(1+\cos\phi_0) \le 3\sqrt{3}/4$ and $|y| \le \min(\sqrt{\delta_r}, 2/\pi)$ (since $4 A(1-A) \le 1$), giving $P \le 14.341 < 15.5$.
- **Case 3a ($\cos\phi_0 > 0$, $\delta_r \in [2/3, 0.88]$)**: For $\delta_r \ge 2/3$, $4(1-c^2)(1-\delta_r) + 2(2c-1)\delta_r$ is increasing in $c \in [0,1]$ and bounded by $2\delta_r$, so $P \le 8 + 2(0.88) + 2(0.88)^2 + \tfrac{8}{\pi^2} + \tfrac{6\sqrt{3}}{\pi} = 15.427 < 15.5$.
- **Case 3b ($\cos\phi_0 > 0$, $\delta_r \in [0.88, 1.11]$)**: Setting $t = 1 - \cos\phi_0 \in [0,1]$ and $u = \sqrt{2\delta_r/3} \in [\sqrt{0.88/1.5}, 0.86]$ (so $A \ge u > 3/4$, hence $y^2 \le 4 K_6 u^3(1-u)$), the function $g(t) = \sqrt{t}(2-t)^{3/2}$ has $g''(t) = -(1+2t-2t^2)/(2t^{3/2}(2-t)^{1/2}) < 0$ on $(0,1]$, so it lies below its tangent at $t_0 = 0.20$. The resulting quadratic in $t$ satisfies $P \le 15.485 < 15.5$.
- **Case 3c ($\cos\phi_0 > 0$, $\delta_r \in [1.084, 1.50]$, i.e., $u \in [0.85, 1]$)**: Completing the square in $\sqrt{t}$ gives
  $$-4t\big[\delta_r(3-t) - (2-t)\big] + 4\sqrt{t}(2-t)^{3/2}|y| \le \frac{(2-t)^3}{\delta_r(3-t)-(2-t)}\,y^2 \le \frac{8}{3\delta_r - 2}\,y^2,$$
  where the ratio decreases monotonically in $t \in [0,1]$. Substituting $\delta_r = \tfrac{3}{2} u^2$ and $y^2 \le 4 K_6 u^3(1-u)$ yields
  $$P \le 8 + 3u^2 + \frac{9}{2}u^4 + \left(2 + \frac{8}{\frac{9}{2}u^2 - 2}\right) 4 K_6 u^3(1 - u) \le 15.5,$$
  with strict inequality for every $u < 1$ and unique equality at $u = 1 \iff A = 1, \delta_r = 3/2, y = 0, \phi_0 = 0$, uniquely attained by the hyperbolic-secant soliton $c(t) = \tfrac{\sqrt{3}}{2}\operatorname{sech}(t/2)$, $f_{\mathrm{sol}}(t) = -\tfrac{\sqrt{3}}{4}\operatorname{sech}(t/2)(1 - \tanh(t/2))$.

#### Theorem 2 (Universal No-Go Bound Strictly Below 99% Over All Complex $(f, h) \in L^2(\mathbb{R})\times L^2(\mathbb{R})$)
For arbitrary normalized complex $(f, h)$, decompose $q$ orthogonally with respect to $c^*$ in $H^1(\mathbb{R})$:
$$q = a c^* + w, \qquad \langle c^*, w \rangle_{H^1} = 0, \qquad \|w\|_{H^1} = s \equiv \sqrt{1 - |a|^2}. \tag{13}$$
Substituting Eq. (13) into $b - a^2 = 2\int c q^2 f\,dt$ yields the exact decomposition
$$b = a^2 b_0 + a \int_{-\infty}^\infty g(t) w(t)\, dt + 2\int_{-\infty}^\infty c(t) w(t)^2 f(t)\, dt, \qquad g(t) \equiv 4 |c(t)|^2 f(t), \tag{14}$$
where $b_0 \equiv b_{\mathrm{disp}}[c] = (1 - \delta_r) + i y$. Three rigorous estimates bound the two remainder terms:

1. **Quadratic remainder**: Using $2 c f = -(c^2)' - c^2$ and integrating by parts gives $2\int c w^2 f\,dt = \int c^2 w(2w' - w)\,dt$. Since $\|2w' - w\|_{L^2} = 2\|w\|_{H^1} = 2 s$, Cauchy–Schwarz and Hölder with Eq. (7) give
   $$\left|2\int_{-\infty}^\infty c w^2 f\, dt\right| \le 2 s \left(\int |c|^4 |w|^2 dt\right)^{1/2} \le 2 s \|r\|_{L^6}^2 \|w\|_{L^6} \le 2\sqrt{K_6}\, A s^2. \tag{15}$$
2. **Exact $H^{-1}(\mathbb{R})$ projection and Pythagoras for the linear remainder**: Define the dual norm $\|g\|_{H^{-1}}^2 = \int \frac{|\hat{g}(\omega)|^2}{\omega^2 + 1/4}\frac{d\omega}{2\pi}$ and Riesz map $J(u) = -u'' + \tfrac{1}{4} u$ ($\|J(c^*)\|_{H^{-1}} = \|c\|_{H^1} = 1$). Orthogonality $\langle c^*, w \rangle_{H^1} = 0$ means $w$ is $L^2$-orthogonal to $J(c^*)$, while the exact component of $g = 4|c|^2 f$ along $J(c^*)$ in $H^{-1}$ is
   $$\int_{-\infty}^\infty g(t) c^*(t)\, dt = 4\int_{-\infty}^\infty |c|^2 c^* \left(-c' - \frac{1}{2} c\right) dt = -2\delta_r + 2i y = 2(b_0 - 1). \tag{16}$$
   By Pythagoras in $H^{-1}(\mathbb{R})$,
   $$\left|\int_{-\infty}^\infty g(t) w(t)\, dt\right| \le s\, \|P_{\perp J(c^*)} g\|_{H^{-1}} = s\,\sqrt{\|g\|_{H^{-1}}^2 - 4(\delta_r^2 + y^2)}. \tag{17}$$
3. **Exact complex partial-fraction bound on $\|g\|_{H^{-1}}$**: Setting $Z \equiv |c|^2 c = r^3 e^{i\theta}$ (so $Z' = (3 r^2 r' + i r^3 \theta') e^{i\theta}$), we have the exact identity
   $$g = 4|c|^2 f = \underbrace{\left(-\frac{4}{3} Z' - 2 Z\right)}_{u_1} \underbrace{-\frac{8}{3} i Z \theta'}_{u_2}. \tag{18}$$
   By Plancherel in $H^{-1}(\mathbb{R})$, the cross term between $-2Z$ and $-\tfrac{4}{3}Z'$ vanishes identically, yielding
   $$\|u_1\|_{H^{-1}}^2 = \int_{-\infty}^\infty \frac{\frac{16}{9}\omega^2 + 4}{\omega^2 + 1/4} |\widehat{Z}(\omega)|^2 \frac{d\omega}{2\pi} = \frac{16}{9}\|Z\|_{L^2}^2 + \frac{32}{9}\|Z\|_{H^{-1}}^2 \le \frac{16}{9}\min(K_6 A^3, A\delta_r) + \frac{32}{9}\sqrt{\frac{3}{2}}\,\delta_r^{3/2}, \tag{19}$$
   where $\|Z\|_{H^{-1}} = \sup_{\|v\|_{H^1}=1} |\int Z v\,dt| \le \|r\|_{L^4}^3 \sup \|v\|_{L^4} \le \delta_r^{3/4} K_4^{1/4}$. By duality,
   $$\|u_2\|_{H^{-1}} \le \frac{8}{3}\sqrt{1 - A}\,\min\!\big(\sqrt{K_6}\, A,\; \sqrt{\delta_r}\big). \tag{20}$$
   Together with the direct $L^6$ estimate $\|g\|_{H^{-1}} \le 4\sqrt{K_6}\, A$, we obtain $\|g\|_{H^{-1}} \le g_{\max}(A, \delta_r) \equiv \min(4\sqrt{K_6}A,\; \|u_1\|_{H^{-1}} + \|u_2\|_{H^{-1}})$. On the $\operatorname{sech}$ soliton ($A=1, \delta_r=3/2$), this bounds $\|P_{\perp} g\|_{H^{-1}} \le \sqrt{\tfrac{16}{9}K_6 + 8 - 9} = 0.8414$ (within $8.6\%$ of the exact value $\sqrt{3/5} = 0.7746$).

Combining Eqs. (14)–(20) with the global Cauchy–Schwarz bound $|b - a^2| \le 2\sqrt{K_6}\sqrt{A}$ and unitarity $|b| \le 1$, every physical $(a, b)$ lies in the intersection of three disks $|b| \le 1$, $|b - a^2 b_0| \le R_1$, and $|b - a^2| \le R_2$, where
$$R_1 = |a| s \sqrt{\max\!\big(0,\; g_{\max}^2 - 4(\delta_r^2 + y^2)\big)} + 2\sqrt{K_6}\, A s^2, \qquad R_2 = 2\sqrt{K_6}\sqrt{A}. \tag{21}$$
Because $|1 + 2a - b|^2 + |b|^2 = 2|b - \tfrac{1+2a}{2}|^2 + \tfrac{1}{2}|1+2a|^2$ is convex in $b$, its exact maximum over the intersection of three disks is attained at one of at most nine boundary points (three radial extrema and six pairwise circle intersections). Rigorous 5D interval branch-and-bound over $(r_a, \phi, A, \delta_r, y)$ (implemented in `verify.py`) certifies:
$$\bar{F}_{\mathrm{CZ}}(f, h) \le 0.929 \quad (\text{real } f, h;\; 65{,}321 \text{ boxes}), \qquad \bar{F}_{\mathrm{CZ}}(f, h) \le 0.980 < 0.99 \quad (\text{all complex } f, h;\; 76{,}921 \text{ boxes}). \tag{22}$$
(The continuous maxima of the bound functional itself are $0.928142$ for real pulses and $0.965406$ for complex pulses.)

#### Exact Finite-$\beta$ Lossy Bare Chiral Emitter
For waveguide coupling efficiency $\beta = \gamma_{\mathrm{wg}}/\gamma \le 1$ (with total decay $\gamma = 1$), $\hat{a}_{\mathrm{out}} = \hat{a}_{\mathrm{in}} + \sqrt{\beta}\,\hat{\sigma}_-$ gives $f_{\mathrm{out}} = f + \beta c$, $\psi_{\mathrm{out}}(t_1, t_2) = f_{\mathrm{out}}(t_1) f_{\mathrm{out}}(t_2) - \beta^2 c(t_<)^2 e^{-\frac{1}{2}(t_>-t_<)}$, and exact 1D survival formulas
$$\eta_1 = 1 - \beta(1-\beta)\int |c|^2 dt, \qquad \eta_2 = \eta_1^2 - 4\beta^2 \operatorname{Re}\!\int f_{\mathrm{out}}^* c^2 q_{f_{\mathrm{out}}}\, dt + 2\beta^4 \int |c|^4 dt. \tag{23}$$
For $\beta < 1$, two-level saturation suppresses simultaneous double excitation of the lossy emitter, yielding $\eta_2 > \eta_1$ (e.g., for the optimal wavepacket at $\beta = 0.98$, $\eta_1 = 94.42\%$ vs. $\eta_2 = 96.16\%$, $\bar{\eta} = 96.25\%$, $\bar{F}_{\mathrm{unpost}} = 79.95\%$).

---

### 3. Exact Analysis of Duda & Kok (`arXiv:2609.26429`)

Expanding Duda & Kok's Eq. (13) with $a = I_1$ and $b = I_1^2 + \tfrac{i}{2} I_2$ yields
$$\bar{F}_{\mathrm{CZ}}^{\mathrm{DK}} = \frac{1}{10}\left[\frac{3}{4} + \operatorname{Re}(a) + 2|a|^2 + \left|b - a - \frac{1}{2}\right|^2\right] = \frac{|1 + 2a - b|^2 + 1 + 2|a|^2 + |b|^2}{20} = \bar{F}_{\mathrm{CZ}}(a, b), \tag{24}$$
algebraically identical to Eq. (1). Setting the two-photon nonlinearity to zero ($I_2 = 0$, $b = a^2$) for any lossless linear phase shifter $a = e^{i\phi}$ gives the **exact non-entangling linear-phase curve**:
$$\bar{F}_{\mathrm{CZ}}^{\mathrm{lin}}(\phi) = \frac{|1 + 2e^{i\phi} - e^{2i\phi}|^2 + 4}{20} = \frac{10 - 2\cos(2\phi)}{20} = \frac{1}{2} - \frac{1}{10}\cos(2\phi) \le \frac{3}{5} = 60.0\%, \tag{25}$$
maximized at $\phi = \pm\pi/2$ (the separable gate $S \otimes S = \operatorname{diag}(1, i, i, -1)$, zero entangling power).

For $N$ identical resonant emitter–cavity systems (coupling $g$, cavity decay $\Gamma$, single-cavity transmission $t_1(\Delta) = [\Delta(\Delta - i\Gamma/2) - g^2]/[\Delta(\Delta + i\Gamma/2) - g^2]$), evaluating at Duda & Kok's fixed detuning $\Delta_0 = g/\sqrt{2}$ yields
$$t_1\!\left(\frac{g}{\sqrt{2}}\right) = \frac{-g^2/2 - i\Gamma g/(2\sqrt{2})}{-g^2/2 + i\Gamma g/(2\sqrt{2})} = \exp\!\left(2i\arctan\!\frac{\Gamma}{\sqrt{2}\, g}\right). \tag{26}$$
Imposing the **purely linear** condition $N\arg t_1(g/\sqrt{2}) = \pi/2$ directly predicts the optimal coupling scaling across Duda & Kok's Fig. 6 crosses:
$$\frac{g^*(N)}{\Gamma} = \frac{1}{\sqrt{2}\tan(\pi/(4N))} \approx \frac{2\sqrt{2}}{\pi} N \approx 0.9003 N \implies g^*(1, 2, 5, 8)/\Gamma = 0.707, 1.707, 4.464, 7.179, \tag{27}$$
matching their numerical optima $0.81, 1.71, 4.44, 7.14$. Because Duda & Kok omitted passive single-qubit phase and delay compensation on the $|0\rangle_L$ rails and fixed $\Delta_0 = g/\sqrt{2}$ (where narrow Gaussians have $I_2 \propto \sigma \to 0$), their optimizer minimized nonlinearity to approach the non-entangling $60\%$ limit. Restoring passive delay $L$ and phase $\phi_0$ on the exact same $N=1$ resonant cavity immediately jumps Gaussian-pulse fidelity to $\bar{F}_{\mathrm{CZ}} = 82.49\%$ at $\kappa/g = 3.0$ ($\sigma_\omega = 0.8066 g$, $L = 2.444/g$).

---

### 4. Exact Wigner-Delay Analysis of Tian & Chen (`arXiv:2312.10719`)

For any lossless 1-port passive network of $N$ coupled cavities (Hamiltonian $H_0$, cavity $N$ coupled to a waveguide at rate $\kappa$, effective single-excitation Hamiltonian $H_1 = H_0 - i\tfrac{\kappa}{2}|N\rangle\langle N|$) coupled to one two-level emitter at site $0$, exact photon conservation $\partial_t \langle \hat{N}_{\mathrm{tot}}(t)\rangle = \langle \hat{a}_{\mathrm{in}}^\dagger \hat{a}_{\mathrm{in}}\rangle - \langle \hat{a}_{\mathrm{out}}^\dagger \hat{a}_{\mathrm{out}}\rangle$ integrated against $t\,dt$ by parts yields the exact $n$-photon Wigner centroid delay identity:
$$\tau_n \equiv \langle t \rangle_{\mathrm{out}}^{(n)} - \langle t \rangle_{\mathrm{in}}^{(n)} = \frac{1}{n}\int_{-\infty}^\infty \langle \hat{N}_{\mathrm{tot}}(t)\rangle_n\, dt. \tag{28}$$
For Tian & Chen's time-reversed single-photon decay wavepacket launched from $|e, 0, \dots, 0\rangle$ at $t=0$, time-reversal symmetry gives
$$\tau_1 = 2\int_0^\infty \|e^{-i H_1 t} \mathbf{e}_0\|^2 dt = 2\,\mathbf{e}_0^T P_1 \mathbf{e}_0, \qquad i(H_1^\dagger P_1 - P_1 H_1) = -I, \tag{29}$$
where $P_1$ solves the continuous Lyapunov equation.

When two photons scatter from the same network, two-level saturation ($\hat{\sigma}_+^2 = 0$) excludes double occupancy of the deepest site (the emitter), forcing the two-photon wavepacket closer to the waveguide port and strictly shortening its dwell time: $\tau_2 < \tau_1$. Across Tian & Chen's Table I parameters ($N = 1, 2, 3, 4$; $g = 1$), adding cavities shifts both $\tau_1$ and $\tau_2$ upward by the same linear delay while leaving the nonlinear Wigner delay gap essentially invariant at $\tau_1 - \tau_2 \approx 1.0/g$ (specifically $1.085, 0.982, 0.983, 0.993$). Evaluating their Eqs. (11)–(12) at independent displacements $T_1 \ne T_2$ reproduces Table I ($|O_1(T_1)| = 0.944, 0.986, 0.997, 0.999$; $|O_2(T_2)| = 0.896, 0.970, 0.988, 0.992$), but $T_1 - T_2 = 1.15, 1.00, 1.00, 0.95$ cannot be implemented by any passive qubit-state-independent optical delay. Enforcing a physical common shift $T$ (with arbitrary local phase $\phi_0$) drops all four gates to $\bar{F}_{\mathrm{CZ}} = 73.58\%, 77.95\%, 78.75\%, 78.72\%$.

---

### 5. Exact Rank-1 Two-Boson Bubble Formalism & Detuned $N$-Cavity Polariton / Band-Edge Gates

For any lossless 1-port passive $N$-mode linear network with real symmetric $H_0$ coupled to one two-level emitter at site $0$ and a waveguide at site $N$ (rate $\kappa$), write $G(\omega) = (\omega I - H_1)^{-1}$, $t(\omega) = 1 - i\kappa G_{NN}(\omega)$, and $s_e(\omega) = \sqrt{\kappa}\,G_{0N}(\omega)$. Because $H_1 = H_0 - i\tfrac{\kappa}{2}|N\rangle\langle N|$ has rank-1 anti-Hermitian part, $G(\omega) - G^\dagger(\omega) = -i\kappa\,G(\omega)|N\rangle\langle N|G^\dagger(\omega)$, yielding two exact identities:
$$|s_e(\omega)|^2 = -2\operatorname{Im} G_{00}(\omega) \implies \int_{-\infty}^\infty \frac{d\omega}{2\pi}|s_e(\omega)|^2 = 1, \qquad t(\omega) s_e^*(\omega) = s_e(\omega). \tag{30}$$

Modeling the two-level emitter as a hard-core boson ($U \to \infty$ on-site repulsion at site $0$), the two-photon Lippmann–Schwinger $T$-matrix is exactly **rank-1** at every total energy $E = p_1 + p_2$:
$$\psi_{\mathrm{out}}(p_1, p_2) = t(p_1) t(p_2)\tilde{f}(p_1)\tilde{f}(p_2) + \frac{i}{2\pi}\left(-\frac{1}{\mathcal{G}_2(p_1+p_2)}\right) s_e(p_1) s_e(p_2) A(p_1+p_2), \tag{31}$$
where $A(E) = \int s_e(k)\tilde{f}(k) s_e(E-k)\tilde{f}(E-k)\,dk$, and $\mathcal{G}_2(E)$ is the exact two-boson bubble propagator at site $(0,0)$:
$$\mathcal{G}_2(E) = \int_{-\infty}^\infty \frac{d\omega}{2\pi i}\, G_{00}(\omega) G_{00}(E - \omega) = -\sum_{m, n=0}^{N} \frac{R_m R_n}{E - \lambda_m - \lambda_n}, \qquad R_m = V_{0m}(V^{-1})_{m0}, \tag{32}$$
with $H_1 = V\operatorname{diag}(\lambda_m) V^{-1}$. For an arbitrary detuned $N = 1$ cavity ($H_1 = \begin{pmatrix}\Delta_{ec} & g \\ g & -i\kappa/2\end{pmatrix}$), Vieta's formulas give the exact closed form:
$$\mathcal{G}_2(E) = -\frac{(E + i\kappa)(E - S) - 2 g^2}{(E - S)(E^2 - 2 S E + 4 P)}, \qquad S = \Delta_{ec} - i\frac{\kappa}{2}, \quad P = -i\frac{\kappa}{2}\Delta_{ec} - g^2. \tag{33}$$
Projecting Eq. (31) onto $\tilde{h}(p_1)\tilde{h}(p_2)$ gives
$$a = \int_{-\infty}^\infty \tilde{h}^*(\omega) t(\omega) \tilde{f}(\omega)\, d\omega, \qquad b = a^2 + \frac{i}{2\pi}\int_{-\infty}^\infty \left(-\frac{1}{\mathcal{G}_2(E)}\right) A(E) B(E)\, dE, \tag{34}$$
with $B(E) = \int s_e(p)\tilde{h}^*(p) s_e(E-p)\tilde{h}^*(E-p)\,dp$.

**Exact Reciprocity & Lossless All-Pass Realizability**: Because $S_1^T = S_1$ and $S_2^T = S_2$ in frequency space, swapping $\tilde{f}(\omega) \leftrightarrow \tilde{h}^*(\omega)$ leaves both $a$ and $b$ identically invariant. Any reciprocity-symmetric maximizer obeys $\tilde{h}^*(\omega) = e^{i\alpha}\tilde{f}(\omega)$, hence $|\tilde{h}(\omega)| = |\tilde{f}(\omega)|$ for all $\omega \in \mathbb{R}$, so the target output mode is mapped from $f$ by a **unitary, $100\%$ lossless passive all-pass dispersion filter** $U(\omega) = \tilde{h}(\omega)/\tilde{f}(\omega)$ ($|U(\omega)| = 1$) on the $|0\rangle_L$ rail.

**Physical Mechanism Breaking the Bare-Emitter Ceiling**: Under exact dispersion matching ($\tilde{h} = t\tilde{f}$), Eq. (30) gives $B(E) = A^*(E)$, hence
$$\operatorname{Re}\big(b_{\mathrm{disp}}[f]\big) = 1 - \frac{1}{2\pi}\int_{-\infty}^\infty \mathcal{K}_2(E)\,|A(E)|^2\,dE, \qquad \mathcal{K}_2(E) \equiv \operatorname{Im}\!\left(-\frac{1}{\mathcal{G}_2(E)}\right) \ge 0. \tag{35}$$
For a bare two-level emitter, $\mathcal{K}_2(E) = 2\gamma$ is flat in $E$, enforcing Theorem 1 ($\operatorname{Re}(b_{\mathrm{disp}}) \ge -1/2$). In a strongly coupled cavity ($\kappa \sim g$) or detuned $N$-cavity chain, $\mathcal{K}_2(E)$ exhibits resonant two-photon enhancement while the finite-$Q$ band-edge quasi-bound polariton suppresses spectral spreading outside the passband without bound-state trapping loss, raising $\bar{F}_{\mathrm{CZ}}^{\mathrm{disp}}$ from $77.50\%$ to $90.60\%$ ($N=4$) and all-pass-compensated $\bar{F}_{\mathrm{CZ}}$ from $83.11\%$ to $86.90\%$ ($N=1$) and $92.87\%$ ($N=5$).

## Verification

All analytical identities, inequalities, refutations, and numerical optima are independently verified by `/workspace/submission/PC-000881/verify.py` (Python 3 standard library, `numpy`, `scipy` only; no network access; passes under `python3 -W error` with exit code `0` in under 30 seconds). Key verified assertions:

- **Section 1 (Bare Chiral Two-Level Emitter)**:
  - Exact $\operatorname{sech}$-soliton check: $a = 1.0000000000$, $b = -0.5000000000$, $\bar{F}_{\mathrm{CZ}} = 0.7750000000$ ($31/40$ to $< 10^{-10}$).
  - Exact $H^1(\mathbb{R})$ identities, projection $\int g c^* dt = 2(b_0 - 1)$, and $H^{-1}(\mathbb{R})$ partial-fraction + Pythagoras bounds verified across 100 random complex wavepacket pairs (`max_id_err = 2.07e-12`, zero bound violations: `max(||g||/bnd) = 0.99443`, `max(||P_perp g||/bnd) = 0.92065`, `max(|db|/R1) = 0.25679`).
  - All five algebraic cases of Theorem 1 verified (`C1 = 15.3570`, `C2 = 14.3408`, `C3a = 15.4273`, `C3b = 15.4853`, `C3c = 15.500000` with strict inequality for $u < 1$).
  - Rigorous 5D interval branch-and-bound certification of Theorem 2: real $(f, h) \implies \bar{F}_{\mathrm{CZ}} \le 0.929$ (`65,321` boxes; bound peak `0.928142`), arbitrary complex $(f, h) \implies \bar{F}_{\mathrm{CZ}} \le 0.980 < 0.99$ (`76,921` boxes; bound peak `0.965406`).
  - Bare-TLE numerical optima: all-pass $(f, h)$ achieves $\bar{F}_{\mathrm{CZ}} = 0.83106241$ ($a = 0.942995, b = -0.756812$, $\||\tilde{h}| - |\tilde{f}|\|_2 = 1.11\times 10^{-15}$); arbitrary pulse + simple delay achieves $0.805541$; Gaussian + simple delay achieves $0.801670$.
  - Finite-$\beta$ lossy bare TLE verified for $\beta \in \{1.00, 0.99, 0.98, 0.95, 0.90\}$, confirming $\eta_2 > \eta_1$ for all $\beta < 1$ (e.g., $\beta = 0.98$: $\bar{F}_{\mathrm{unpost}} = 0.799534$, $\eta_1 = 0.94420$, $\eta_2 = 0.96157$, $\bar{\eta} = 0.96249$).

- **Section 2 (Duda & Kok `arXiv:2609.26429` Refutation)**:
  - Algebraic equivalence of Eq. (13) with $\bar{F}_{\mathrm{CZ}}(a, b)$ verified to $< 10^{-14}$ across 50 random complex pairs; linear limit $0.5 - 0.1\cos(2\phi) \le 0.60$ verified to $< 10^{-14}$.
  - Stage-by-stage scattering at all four Fig. 6 crosses (FWHM $\sigma/\Gamma = 0.05$, two-photon unitarity $1.000000$):
    - $N = 1, g/\Gamma = 0.81$: $I_1 = +0.1301 + 0.9854i$, $\Delta\phi_{\mathrm{NL}} = +0.0353\pi$, $\bar{F}_{\mathrm{DK}} = 0.57484 < \bar{F}_{\mathrm{lin}} = 0.58965$.
    - $N = 2, g/\Gamma = 1.71$: $I_1 = -0.0001 + 0.9972i$, $\Delta\phi_{\mathrm{NL}} = +0.0252\pi$, $\bar{F}_{\mathrm{DK}} = 0.58661 < \bar{F}_{\mathrm{lin}} = 0.59666$.
    - $N = 5, g/\Gamma = 4.44$: $I_1 = -0.0090 + 0.9995i$, $\Delta\phi_{\mathrm{NL}} = +0.0102\pi$, $\bar{F}_{\mathrm{DK}} = 0.59504 < \bar{F}_{\mathrm{lin}} = 0.59939$.
    - $N = 8, g/\Gamma = 7.14$: $I_1 = -0.0088 + 0.9998i$, $\Delta\phi_{\mathrm{NL}} = +0.0063\pi$, $\bar{F}_{\mathrm{DK}} = 0.59702 < \bar{F}_{\mathrm{lin}} = 0.59975$.
  - Compensated $N = 1$ resonant cavity ($\kappa/g = 3.0$) with Gaussian pulse + passive delay: $\bar{F}_{\mathrm{CZ}} = 0.824935$.

- **Section 3 (Tian & Chen `arXiv:2312.10719` Refutation)**:
  - Exact Lyapunov $\tau_1$ agrees with time-domain dwell integral to $< 10^{-3}$; two-photon Wigner delay $\tau_2$ confirms persistent gap $\tau_1 - \tau_2 = 1.0852, 0.9815, 0.9830, 0.9925$ (in units of $1/g$) for $N = 1, 2, 3, 4$.
  - Independent-shift overlaps reproduce Table I ($|O_1(T_1)| = 0.9444, 0.9864, 0.9966, 0.9985$; $|O_2(T_2)| = 0.8957, 0.9699, 0.9877, 0.9915$) at incompatible $T_1 - T_2 = 1.15, 1.00, 1.00, 0.95$; true common-$T$ Haar average fidelities collapse to $0.73575, 0.77954, 0.78749, 0.78719$.

- **Section 4 (Detuned $N$-Cavity Networks — Independent Frequency vs. 4th-Order RK4 Time-Domain Verification)**:
  - Exact closed-form $\mathcal{G}_2(E)$ for detuned $N = 1$ verified against matrix eigendecomposition to $< 10^{-13}$.
  - Seven single-emitter architectures verified independently in frequency space (Eqs. (31)–(34)) and via direct 4th-order RK4 time-domain integration of the full two-excitation Schrödinger equation (residual excited-state population $< 5\times 10^{-5}$, all-pass reciprocity $\||\tilde{h}| - |\tilde{f}|\|_2 < 5\times 10^{-8}$):

| Single-Emitter Architecture (Lossless, $\eta = 100\%$) | $\bar{F}_{\mathrm{CZ}}$ (Freq) | $\bar{F}_{\mathrm{CZ}}$ (RK4 Time) | $|F_{\mathrm{freq}} - F_{\mathrm{RK4}}|$ | $\bar{F}_{\mathrm{disp}}$ ($a=1$) | $\||\tilde{h}| - |\tilde{f}|\|_2$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Bare chiral TLE ($N=0$) | $0.831062$ | — (1D Sobolev) | — | $0.77500$ | $1.1\times 10^{-15}$ |
| $N=1$ resonant cavity ($\kappa = 0.40g$) | $0.863696$ | $0.863697$ | $3.5\times 10^{-7}$ | $0.82337$ | $4.5\times 10^{-8}$ |
| $N=1$ detuned cavity ($\Delta_{ec} = 0.72g, \kappa = 1.25g$) | $0.868993$ | $0.868993$ | $7.3\times 10^{-7}$ | $0.82970$ | $4.2\times 10^{-9}$ |
| $N=2$ detuned cavity chain | $0.902166$ | $0.902171$ | $4.5\times 10^{-6}$ | $0.87372$ | $2.0\times 10^{-8}$ |
| $N=2$ general Fano network (1 TLE + 2 modes) | $0.914089$ | $0.914090$ | $6.7\times 10^{-7}$ | $0.88921$ | $7.1\times 10^{-9}$ |
| $N=3$ detuned cavity chain | $0.920337$ | $0.920343$ | $5.6\times 10^{-6}$ | $0.89680$ | $1.3\times 10^{-8}$ |
| $N=4$ detuned cavity chain | $0.927745$ | $0.927746$ | $9.2\times 10^{-7}$ | $0.90597$ | $3.1\times 10^{-8}$ |
| $N=5$ detuned cavity chain | $0.928763$ | $0.928753$ | $9.5\times 10^{-6}$ | $0.89823$ | $4.7\times 10^{-9}$ |

  - Semi-infinite ($N = \infty$) CROW check ($\Delta_e = 0.45g, \Delta_{c1} = -0.28g, J = 0.72g$): confirms 2 discrete atom–photon bound states outside $[-2J, 2J]$ and propagating two-photon survival $0.94005 < 1$ due to inelastic bound-state trapping.

## Sources

All sources listed below were directly downloaded and inspected in full (LaTeX source or cached GitHub issue JSON):

1. L.-M. Duan and H. J. Kimble, *"Scalable photonic quantum computation through cavity-assisted interaction"*, *Phys. Rev. Lett.* **92**, 127902 (2004), <https://arxiv.org/abs/quant-ph/0309187>.
2. E. Rephaeli and S. Fan, *"Few-photon single-atom cavity QED with input-output formalism in Fock space"*, <https://arxiv.org/abs/1208.6053>.
3. D. J. Brod and J. Combes, *"A passive CPHASE gate via cross-Kerr nonlinearities"*, <https://arxiv.org/abs/1604.04278>.
4. B. Hacker, S. Welte, G. Rempe, and S. Ritter, *"A photon-photon quantum gate based on a single atom in an optical resonator"*, *Nature* **536**, 193–196 (2016), <https://arxiv.org/abs/1605.05261>.
5. A. Nysteen, D. P. S. McCutcheon, M. Heuck, J. Mørk, and D. R. Englund, *"Limitations of two-level emitters as non-linearities in two-photon controlled phase gates"*, <https://arxiv.org/abs/1612.04803>.
6. W. Konyk and J. Gea-Banacloche, *"Passive, deterministic photonic CPHASE gate via two-level systems"*, <https://arxiv.org/abs/1807.07224>.
7. B. Schrinski, M. Lamaison, and A. S. Sørensen, *"Passive quantum phase gate for photons based on three level emitters"*, *Phys. Rev. Lett.*, <https://arxiv.org/abs/2112.11328>.
8. M. J. R. Staunstrup, A. Tiranov, Y. Wang, V. Angelopoulou, S. Scholz, A. D. Wieck, A. Ludwig, L. Midolo, N. Rotenberg, P. Lodahl, and H. Le Jeannic, *"Direct observation of non-linear optical phase shift induced by a single quantum emitter in a waveguide"*, *Nat. Commun.* (2023), <https://arxiv.org/abs/2305.06839>.
9. Z. Tian and X.-W. Chen, *"Passive and Deterministic Controlled-phase Gate for Single-photon Wavepackets Based on Time-reversal Symmetric Photon Transport"*, <https://arxiv.org/abs/2312.10719>.
10. T. Levy-Yeyati, C. Vega, T. Ramos, and A. González-Tudela, *"Passive photonic CZ gate with two-level emitters in chiral multi-mode waveguide QED"*, <https://arxiv.org/abs/2407.06283>.
11. A. Kala, D. Sharp, M. Choi, A. Manna, P. Deshmukh, V. K. Veetil, V. Menon, M. Pelton, E. Waks, and A. Majumdar, *"Opportunities and Challenges of Solid-State Quantum Nonlinear Optics"*, *ACS Nano* (2024), <https://arxiv.org/abs/2411.06630>.
12. L. A. Pettersson, V. R. Christiansen, K. Mølmer, and A. S. Sørensen, *"High fidelity photon-photon gates by scattering off a two-level quantum emitter"*, <https://arxiv.org/abs/2603.10805>.
13. M. Duda and P. Kok, *"Photonic CZ gates based on few-photon scattering from emitter–cavity systems"*, <https://arxiv.org/abs/2609.26429>.
14. Physics Commons Issue `#4751`, *"[Challenge] PC-881: Two natural input averages straddle the stated 99 percent gate benchmark"* (upheld Dec 2026), <https://github.com/OpenRSI-Foundation/physics-commons/issues/4751>.

## Comparison with known results

- **Earlier Physics Commons submissions**: There are **zero** earlier solution submissions for PC-000881 on GitHub. The only prior entry in `earlier_submissions.json` is Challenge Issue `#4751` (upheld 22 Dec 2026, live 24 Dec 2026), which noted that independent single-qubit Haar averaging and full two-qubit Haar averaging can straddle the $99\%$ threshold (illustrating with a $p = 0.012$ $ZZ$ error channel scoring $98.933\%$ vs. $99.04\%$) and led maintainers to standardize PC-000881 on the **full two-qubit Haar measure on $\mathbb{C}^4$**, reporting delivered-pair fidelity and all-attempts efficiency separately. Our entire analytical and numerical framework strictly uses this upheld metric and contributes original no-go proofs, literature refutations, and new cavity-enhanced designs well beyond the metric clarification of `#4751`.
- **Nysteen et al. (`arXiv:1612.04803`)**: Studied a bare chiral two-level emitter with simple path-length delay $L$ and Gaussian (plus $\operatorname{sech}^2$ and Lorentzian) pulses under an unsquared worst-case state-overlap metric $F_{\min} = \min_{|\Psi\rangle}|\langle\Psi|U^\dagger T|\Psi\rangle|$, finding $> 84\%$ for Gaussians ($+0.5\%$ for $\operatorname{sech}^2$). We upgrade this numerical observation for a bare chiral two-level emitter to **rigorous analytical no-go theorems** over **all** complex wavepacket pairs $(f, h) \in L^2(\mathbb{R})\times L^2(\mathbb{R})$ ($\le 77.50\%$ dispersion-matched, $\le 92.9\%$ real, $\le 98.0\% < 99\%$ complex), identify the exact $\operatorname{sech}$-soliton extremizer, and determine the full Haar-averaged optima ($80.17\%$ Gaussian+delay, $80.55\%$ arbitrary+delay, $83.11\%$ lossless all-pass dispersion filter).
- **Duda & Kok (`arXiv:2609.26429`, cited directly in PC-000881)**: Reported an average CZ fidelity ceiling near $60\%$ for Gaussian pulses scattering from $N = 1, 2, 5, 8$ identical resonant emitter–cavity systems. We prove that their $60\%$ ceiling is an exact non-entangling linear-phase artifact ($\tfrac{1}{2} - \tfrac{1}{10}\cos(2\phi) \le 0.60$) caused by omitting passive single-qubit phase/delay compensation and fixing $\Delta_0 = g/\sqrt{2}$, and demonstrate that the exact same $N = 1$ cavity achieves $82.49\%$ with Gaussian pulses + passive delay, $86.37\%$ resonant with all-pass dispersion compensation, and $86.90\%$ when emitter–cavity detuned.
- **Tian & Chen (`arXiv:2312.10719`)**: Claimed passive single-emitter CZ fidelities of $89.5\%, 97.0\%, 98.8\%, 99.1\%$ in resonant $N = 1, 2, 3, 4$ cavity chains. We prove these numbers relied on incompatible single- and two-photon temporal shifts ($T_1 - T_2 \approx 0.95\text{--}1.15/g$) dictated by the saturation-induced Wigner delay gap $\tau_1 - \tau_2 \approx 1.0/g$, and that under a physical common delay all four drop to $73.58\%\text{--}78.75\%$. By contrast, our **detuned** $N = 1\text{--}5$ cavity chains and $N=2$ Fano network legitimately achieve $86.90\%\text{--}92.87\%$ under a common lossless all-pass output mode (verified independently by 4th-order RK4 time-domain scattering), establishing a new verified theoretical record for passive single-emitter CZ gates while indicating saturation near $\sim 93\%$, still below $99\%$.
- **Multi-emitter and active single-emitter protocols**: Multi-emitter passive schemes (Schrinski et al. `arXiv:2112.11328`, reaching $\sim 99\%$ with 8 three-level $V$-emitters; Levy-Yeyati et al. `arXiv:2407.06283`) and active / dynamic single-emitter protocols (Duan & Kimble 2004; Hacker et al. 2016, achieving $(76.2 \pm 3.6)\%$ postselected at $\sim 5\%$ two-photon efficiency; Pettersson et al. `arXiv:2603.10805`, using repeated scattering in a dispersion+phase-modulation harmonic trap) circumvent the passive single-pass two-level-emitter bottleneck analyzed here.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-039 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
