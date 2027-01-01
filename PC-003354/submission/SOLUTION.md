## Result

We present three linked results—together with explicit scheme-uncertainty brackets, a controlled four-level strong-coupling diagnostic decomposition, and documented limitations—for a single mobile impurity (mass $m_I$, boson–impurity scattering length $a$, mass ratio $\gamma \equiv m_B / m_I$, vacuum coupling $\mathcal{T}_v = 2\pi\hbar^2 a(1+\gamma)/m_B$) immersed in a homogeneous, dilute, weakly repulsive three-dimensional Bose gas (density $n$, boson–boson scattering length $a_B > 0$, gas parameter $\epsilon_B = n^{1/3} a_B \ll 1$, coupling $g_B = 4\pi\hbar^2 a_B / m_B$) across the Ginzburg critical window $t \equiv (T - T_c)/(T_c\,\epsilon_B) \in [-5, +5]$:

1. **Conditional leading-order scaling estimate at $T = T_c$, $\mathbf{p} = \mathbf{0}$ for physical $N = 1$ (3D $O(2)$ + assumed Model F) versus leading-order $1/N$ (`arXiv:1711.00712`), and finite-momentum Doppler cutoff:**
   - Assuming that the infrared ($k \ll k_c$, $\omega \ll \omega_G$) density fluctuations of the physical $N = 1$ Bose gas at $T_c$ obey 3D $O(2)$ static criticality ($\eta = 0.038176(44)$, $\nu = 0.67175(10)$, $\alpha = 2 - 3\nu = -0.01526(30) < 0$; `arXiv:1912.03324`) coupled to Hohenberg–Halperin **Model F** dynamics ($z = d/2 = 3/2$), worldline RG power counting indicates that the non-conserved energy operator $s \sim |\psi|^2$ has temporal dimension $\Delta_s / z = 1 - \alpha/(3\nu) = 1.00757(15) > 1$ (IR-irrelevant), whereas the conserved density/entropy mode $m$ (which carries nearly $100\%$ of the finite isothermal compressibility $\chi_T(T_c) = \lambda'(0)/g_B$, $\lambda'(0) = 1.8(1)$ from `cond-mat/0401002`, up to $O(\epsilon_B)$ corrections) has $\Delta_m / z = 1$ (marginal). At **zero impurity momentum ($\mathbf{p} = \mathbf{0}$)**, quadratic recoil scales as $\varepsilon_I(k)/\omega_c(k) \propto k^{2-z} = k^{1/2} \to 0$ (IR-irrelevant at leading order).
   - Under the further **conditional assumptions** that (i) the critical density correlator follows the causal Ferrell–Bhattacharjee Model F scaling form $\hat\Lambda(u) = (1 - i c_L u)^{-1/3}$ down to $k \to 0$, (ii) the mobile-impurity self-energy can be evaluated at bare-vertex one-loop order with a momentum-independent damping shift $-i\Gamma_I(T_c)$ cancelling along $\nu = E_p - i\Gamma_I + \delta\nu$, and (iii) uncomputed crossed-diagram vertex corrections and connected non-Gaussian four-point cumulants $\langle m^4 \rangle_c$ do not destroy the logarithmic divergence or restore a simple pole at higher order, the leading-order $O((a/a_B)^2)$ scaling estimate at **$\mathbf{p} = \mathbf{0}$** (or for a static impurity $\gamma = 0$) yields an **off-real-axis power-law branch point** at $\nu_{\rm bp}(\mathbf{0}) = E_p - i\Gamma_I$:
     $$G_I^R(\mathbf{0}, \nu) \sim \frac{Z_{\rm eff}}{\left[\nu - E_p + i\Gamma_I\right]^{1 + \eta_{\rm crit}}},$$
     with an IR-convergent one-loop effective mass ($\eta_\varepsilon = 0$, $m_I^* < \infty$; both $\mathrm{Re}$ and $\mathrm{Im}$ of the Galilean-shifted derivative $\partial_{p^2}\tilde\Sigma\big|_{p=0}$ converge in the IR, confirming $\Gamma_I(\mathbf{p}) = \Gamma_I(\mathbf{0}) + O(p^2)$) and a density- and $T_c$-independent leading-order exponent estimate
     $$\eta_{\rm crit} = \frac{[\lambda'(0)]^2 \, b_{\rm F}}{12\pi^2 A_m^2}(1 + \gamma)^2 \left(\frac{a}{a_B}\right)^2 + O\!\left((a/a_B)^4\right),$$
     where $D_0 = A_m \frac{\hbar k_c^{1/2}}{m_B \sqrt{\lambda'(0)}}$ ($k_c = m_B^2 T_c g_B / \hbar^4$) and $b_{\rm F} \equiv \int_0^\infty y\,\mathcal{G}_{\rm F}(y)\,dy = 1 - c_L/3$ for the assumed Ferrell–Bhattacharjee form.
   - **Finite-momentum Doppler cutoff ($\mathbf{p} \neq \mathbf{0}$, $\gamma > 0$):** Crucially, the branch-point scaling above holds **strictly at $\mathbf{p} = \mathbf{0}$** (or $\gamma = 0$). For any nonzero impurity momentum $\mathbf{p} \neq \mathbf{0}$, the linear Doppler shift $-\mathbf{v}\cdot\mathbf{k} = -\gamma\mathbf{p}\cdot\mathbf{k} \propto pk$ dominates the critical rate $D_0 k^{3/2}$ for $k < (\gamma p / D_0)^2$, cutting off the one-loop logarithmic divergence at $\omega_{\rm Dop}(p) = (\gamma p)^3 / D_0^2 \propto p^3$ and restoring a regular off-real-axis pole at $\delta\nu \ll \omega_{\rm Dop}(p)$ (verified numerically in `verify.py` Section 1: at $\gamma = 1$, the IR logarithmic slope drops from $+0.19261$ at $p = 0$ to $+0.01875$ at $p/k_c = 10^{-3}$ and saturates to $\approx 0$ at $p/k_c = 10^{-2}, 10^{-1}$).
   - **Explicit status and coefficient uncertainty:** This result is a **conditional leading-order scaling estimate at $\mathbf{p} = \mathbf{0}$**, *not* a non-perturbative proof that no quasiparticle pole survives at $N = 1$. Its numerical prefactor depends strongly on two uncontrolled inputs: the 1-loop self-consistent Model E mode-coupling amplitude ($A_m = 0.4352$ at $\eta = 0.038176$ vs $A_m = 0.5260$ at $\eta = 0$, a $46.1\%$ shift in $1/A_m^2$) and the phenomenological parameter $c_L$ matched to finite-volume ($L = 32, 40$) lattice Model E data in `arXiv:2603.21479` Fig. 4 (vector-extracted $G_{\min} = -0.0374, -0.0443$, $t_{\min}/t_{\rm zero} = 1.419, 1.429$, truncated moment $b_{\rm F}[t/L^{1.5}\le 1] = 0.394, 0.239$, compared to Ferrell–Bhattacharjee $c_L = 2.0 \implies G_{\min} = -0.0438, y_{\min}/y_{\rm zero} = 1.418, b_{\rm F} = 1/3$, vs pure diffusion $c_L = 0 \implies b_{\rm F} = 1$ and strong undershoot $c_L = 2.8 \implies b_{\rm F} = 0.0667$, a $15\times$ span). At $a/a_B = 1$, the reference estimate ($c_L = 2.0, A_m = 0.4352, \lambda'(0) = 1.80$) gives $\eta_{\rm crit} = 0.04815\,(\gamma=0)$, $0.11944\,(\gamma=0.575)$, $0.19259\,(\gamma=1)$, and $0.48536\,(\gamma=2.175)$, with a wide parameter uncertainty bracket across $(c_L \in [0, 2.8], A_m \in [0.4352, 0.5260], \lambda'(0) \in [1.7, 1.9])$ of $[0.00588, 0.16094]$ ($\gamma=0$), $[0.01459, 0.39923]$ ($\gamma=0.575$), $[0.02352, 0.64376]$ ($\gamma=1$), and $[0.05928, 1.62237]$ ($\gamma=2.175$). Qualitatively, unlike Pastukhov's $1/N$ RPA (`arXiv:1711.00712`, which predicts $\eta_z < 0$ for $\gamma < 1$, a jump at $\gamma = 1$, and $\eta_\varepsilon \neq 0$), the Model F leading-order estimate at $\mathbf{p} = \mathbf{0}$ is smooth and positive for all $\gamma \ge 0$ (whenever $b_{\rm F} > 0$) and keeps the real-axis spectral function $A(\mathbf{0}, \omega)$ smooth everywhere because $\Gamma_I(T_c) > 0$.

2. **Weak-to-moderate coupling crossover spectra (Track A — Phenomenological IR–UV Matched Critical-Bath Dyson Model):**
   - We construct a causal, sum-rule-audited phenomenological model that blends the 3D $O(2)$ + Model F critical susceptibility (calibrated to the 52 $\theta$-consistent Worm-MC points of `cond-mat/0401002` Table I with their exact published error bars via a smooth, strictly monotone-slope EOS fit giving $\lambda'(0) = 1.8011$ and $\chi^2_{\rm red}(52) = 0.868$) for $k \lesssim k_m$ inside the Ginzburg window with the quantum Bogoliubov/Popov ($t < 0$) and RPA/Hartree–Fock ($t > 0$) susceptibility outside, using a smooth Ginzburg turn-off factor $w_{\rm ginz}(t)$ (verified continuous as $t \to 0^+$ via exact IR change-of-variable quadrature) so the critical mode vanishes smoothly outside $|t| \lesssim 5$.
   - **Asymptotic validation above $T_c$ (directly on the Track A solver):** Turning off the critical diffusive sector outside the Ginzburg window fixes the large-$t$ overestimation of earlier drafts. For $m_I = m_B$ ($\epsilon_B = 0.01, a/a_B = 0.5$), the ratio of our Track A HWHM to Levinsen et al.'s perturbative ideal-gas result (`arXiv:1708.09172v2`, **Eq. (13)** and **Appendix D Eq. (D6)**) rises **monotonically from below without crossing or overshooting**: $0.199$ ($t = 0.1$), $0.351$ ($t = 1$), $0.562$ ($t = 5$), $0.805$ ($t = 15$), $0.943$ ($t = 50$), and $0.973$ ($t = 100$)—reflecting genuine intrabath interaction suppression of Levinsen's diverging $\ln^2(1-z)$ curve inside the critical window followed by clean asymptotic convergence at $t \gg 1$. In the dilute limit at fixed $T/T_c = 1.5$, the actual Track A solver converges directly to Levinsen et al. Eq. (13)/(D6): $\mathrm{HWHM}/\Gamma_{\rm Lev} = 0.9427$ ($\epsilon_B = 0.01$), $0.9993$ ($\epsilon_B = 0.003$), and $1.0040$ ($\epsilon_B = 0.001$).
   - **Full 0th- and 1st-moment sum-rule audit, smooth resolution of $T_c^\pm$ singularities, and explicit scheme uncertainty:** Including physical boson damping $\Gamma_B(k; t)$ removes the unphysical $+(a/a_B) E_{\rm mf}$ jump of Levinsen et al. Eq. (12) at $T_c^-$ (giving a broad equal-mass damping peak $\mathrm{HWHM} = 0.21213\,E_{\rm mf}$ at $t = -5$ relaxing smoothly to $\mathrm{HWHM} = 0.05258\,E_{\rm mf}$, $E_{\rm shift} = -0.04180\,E_{\rm mf}$, $Z_{\rm eff} = 1.0621$ at $t = 0$). Across all reported $(t, \gamma, a/a_B, k_m/k_c)$, the adaptive solver grid captures `m0_grid = 0.9893–0.9996` of the spectral weight; explicitly integrating the outer incoherent high-frequency tails ($|\nu| \in [\text{span}, 2000\,T]$) restores total weight `m0_tot = 0.9976–1.0008` and verifies the exact finite-cutoff first-moment sum rule $\int\frac{d\nu}{2\pi}\nu A(\nu) = \Sigma_\infty(k_{\max}) > 0$ (e.g., $+0.0692$ vs $+0.0681\,E_{\rm mf}$ at equal-mass $t = 0$, $+0.0543$ vs $+0.0490\,E_{\rm mf}$ at heavy $t = -50$). However, **we explicitly do not claim quantitative control inside the critical window $t \in [-5, +5]$**: because $\chi_{\rm crit}^R$ is purely diffusive whereas $\chi_{\rm UV}^R$ has a ballistic particle–hole ridge at $k \sim k_c$, varying the matching scale $k_m/k_c \in [0.5, 2.0]$ at $t = 0$ changes $E_{\rm shift}/E_{\rm mf}$ by a factor of **$2.17\times$** ($-0.02757$ to $-0.05991\,E_{\rm mf}$), while $\mathrm{HWHM}/E_{\rm mf}$ varies by $1.15\times$ ($0.04687$ to $0.05371\,E_{\rm mf}$). Reducing this $O(1)$ crossover uncertainty requires a non-perturbative microscopic dynamic structure factor $S(\omega, k)$ across $k \sim k_c$.

3. **Strong/resonant coupling benchmark (Track B — Full-Spectral Critical-Bath $T$-Matrix, CB-SCTM), explicit disagreement across resonance with Etrych et al. (`arXiv:2508.06493v2`), and four-level diagnostic decomposition:**
   - Upgrading Track B at $T = T_c$ from a coarse-grid pole-shifted truncation to an **exact parameter-free Full-Spectral 1-Boson CB-SCTM** (evaluating the pair bubble by exact FFT convolution against the full impurity spectral function $A_I(\mathbf{0}, \omega')$ on a fine $\Omega$-grid, strictly causal with `m0_grid = 0.9914–0.9941 < 1` everywhere) removes both the non-self-consistent two-branch artifact (`arXiv:1708.08861`) and the erratic peak-hopping instability of pole-shifted self-consistency at $1/(k_n a) = -0.26$. Across temperature scans on the attractive side, fine-grid CB-SCTM reproduces quasiparticle breakdown at $T_c$ for MIT $^{40}$K–$^{23}$Na parameters (`arXiv:1904.02685`, $\mathrm{HWHM}/|E_p| = 3.90$ at $1/(k_n a) = -0.3$) and smooth attractive-shift weakening for Aarhus/Isaule parameters (`arXiv:2402.04197`, $E_{\rm peak}/E_n = -0.454 \to -0.156$, $\mathrm{HWHM}/|E_p| = 0.720 \to 2.937$). At $T/T_c = 4$ and $1/(k_n a) = 0$ (after separating the chemical-potential gap $\frac{1}{2}\xi^{-2}$ into $n_B$ only), both Pole-SCTM ($\mathrm{HWHM}/\sqrt{2} = 0.4554\,E_n$) and Full-Spectral CB-SCTM ($0.4625\,E_n$) agree within $1.5\%$, match `arXiv:2508.06493v2` Fig. 2 ($0.44$–$0.46\,E_n$), and approach the exact high-$T$ two-body limit ($0.5128\,E_n$, `arXiv:2508.06493v2` **Eq. (D6)**).
   - **Major disagreement with Cambridge box $^{39}$K data (`arXiv:2508.06493v2`, Figs. 1–2) across resonance and on the positive side:** Comparing directly against exact vector-extracted coordinates of `arXiv:2508.06493v2` Fig. 2 at $T/T_c \approx 1$ ($\epsilon_B = 0.0024, \gamma = 1$), exact Full-Spectral 1-boson CB-SCTM produces comparable widths on the negative side $1/(k_n a) \in [-1.58, -0.26]$ ($\mathrm{HWHM}/E_n = 0.249 \to 0.511$ vs experimental $0.227 \to 0.549$), **but this does not validate the model across resonance**. In the experiment, the attractive-centered peak persists across unitarity ($E_p/E_n = -0.157$, $\mathrm{HWHM}/E_n = 0.648$ at $0.00$) up to the highest plotted attractive point $1/(k_n a) = +0.16$ ($E_p/E_n = -0.118$, $\mathrm{HWHM}/E_n = 0.816$), followed by an unplotted maximal-broadening gap over $(0.16, 0.68)$ (where the main text reports the width maximum near $1/(k_n a) \approx +0.4$) before a repulsive branch emerges at $+0.68$ ($E_p/E_n = +0.337$, $\mathrm{HWHM}/E_n = 0.597$). By contrast, even exact Full-Spectral 1-boson CB-SCTM peaks on the **negative side** at $1/(k_n a) \approx -0.56$ ($0.511\,E_n$), crosses $E_p = 0$ prematurely near $-0.15$, splits bimodally at $1/(k_n a) = 0.00$ into a repulsive peak ($+0.049\,E_n$) and an isolated lower two-body dimer peak ($-1.30\,E_n$, height $0.39\times$), and drops to $0.370\,E_n$ ($0.00$), $0.311\,E_n$ ($+0.16$, $2.6\times$ narrower than experiment), and $0.237\,E_n$ ($+0.40$).
   - **Controlled four-level diagnostic decomposition (pinpointing which missing ingredient drives the failure):** Testing (1) bare NSCTM, (2) Pole-SCTM, (3) exact Full-Spectral 1-boson CB-SCTM, and (4) an **explicitly uncontrolled diagnostic probe** adding thermal pair/dimer damping $\Gamma_{\rm mol} = 0.30, 0.60\,E_n$ to mimic omitted 2-boson dimer–bath scattering establishes two sharp conclusions: (a) eliminating the pole-shift approximation (`(2) -> (3)`) removes peak hopping and nearly doubles the unitary width ($0.208 \to 0.370\,E_n$) yet leaves the negative-side width peak and bimodal split at $0.00$ intact, proving those failures are **intrinsic to the 1-boson $T$-matrix**; (b) adding thermal pair damping $\Gamma_{\rm mol} = 0.60\,E_n$ (`(4b)`, diagnostic test only—NOT a controlled solution) restores $E_p(0) = -0.12\,E_n < 0$, delays bimodal splitting to $+0.68$ (matching Fig. 2's repulsive onset), and shifts the width peak across zero onto the positive side ($+0.16$, $\mathrm{HWHM} = 0.544\,E_n$), **yet still falls far short of experiment's $0.816\,E_n$ at $+0.16$ and peak near $+0.4$**—pinpointing genuine multi-boson ($N \ge 2$) bound-cluster dressing as the irreducible missing physics.

---

## Claim

partial result

---

## Which open part

This submission makes partial, explicitly bounded progress on the open questions of PC-3354 (`arXiv:1708.09172`, `arXiv:1711.00712`, `arXiv:2402.04197`, `arXiv:2412.08546`, `arXiv:2501.09618`, `arXiv:2508.06493`):

1. **Conditional leading-order $N = 1$ IR scaling estimate at $T = T_c$, $\mathbf{p} = \mathbf{0}$ (plus finite-$p$ Doppler cutoff):** Formulates the leading-order $O((a/a_B)^2)$ 3D $O(2)$ + Model F scaling estimate for a zero-momentum mobile impurity at $T_c$, identifying why the conserved mode $m$ (not $|\psi|^2$) is marginal at $z = 3/2$, why quadratic recoil is IR-irrelevant at $\mathbf{p} = \mathbf{0}$ (giving an IR-finite one-loop effective mass $\eta_\varepsilon = 0$ and $\Gamma_I(\mathbf{p}) = \Gamma_I(\mathbf{0}) + O(p^2)$), why any $\mathbf{p} \neq \mathbf{0}$ cuts off the one-loop log divergence at the Doppler scale $\omega_{\rm Dop}(p) = (\gamma p)^3 / D_0^2$, and why finite damping $\Gamma_I(T_c) > 0$ shifts any leading-order branch point off the real axis—resolving the unphysical artifacts of Pastukhov's $1/N$ RPA extrapolation (`arXiv:1711.00712`) within this leading-order framework.
2. **Phenomenological weak-to-moderate coupling crossover (Track A) with verified dilute-limit asymptotics, full 0th/1st-moment sum-rule audit, and quantified scheme uncertainty:** Provides a causal, smooth critical-region spectral model across $t \in [-50, +100]$ for equal, heavy, and light impurities that eliminates the $T_c^\pm$ singularities of perturbation theory, converges monotonically to Levinsen et al. Eq. (13)/(D6) in the dilute perturbative limit, satisfies both 0th- and finite-cutoff 1st-moment sum rules when outer tails are included, and reports explicit $k_m/k_c$, $c_L$, and $A_m$ sensitivity bands.
3. **Strong-coupling 1-boson critical-bath $T$-matrix benchmark (Track B) with exact Full-Spectral self-consistency and four-level breakdown diagnosis across resonance:** Maps out the $T$-dependence of the attractive-side spectrum across $T_c$ (MIT and Aarhus parameters), verifies the high-$T$ unitary limit against `arXiv:2508.06493v2` Eq. (D6), and uses a four-level diagnostic hierarchy against exact `arXiv:2508.06493v2` Fig. 2 data to separate pole-shift truncation, thermal pair broadening, and irreducible multi-boson ($N \ge 2$) cluster physics on the positive-$a$ side.

**What remains open (and why the claim is `partial result`, not `full solution`):**
- **Rigorous fate of the quasiparticle pole at $T = T_c$, $\mathbf{p} = \mathbf{0}$ for $N = 1$:** Proving whether a pole or branch point survives non-perturbatively requires (i) justifying the applicability of asymptotic Model F scaling (including coupling to momentum density / first sound omitted in Model F; `arXiv:2603.21479` Sec. II.D & V), (ii) evaluating crossed-diagram vertex corrections and higher-order non-Gaussian cumulants $\langle m^4 \rangle_c$ at $O((a/a_B)^4)$ together with momentum-dependent damping $\Gamma_I(\mathbf{k})$ feedback, and (iii) determining the universal Model F amplitude $A_m$ and real-time scaling moment $b_{\rm F}$ non-perturbatively in the thermodynamic limit (currently bracketed across an order-of-magnitude range).
- **Quantitatively controlled weak-coupling spectra inside $t \in [-5, +5]$:** Eliminating the $2.17\times$ matching-scale ($k_m/k_c$) uncertainty in $E_{\rm shift}(T_c)$ requires a microscopic non-perturbative computation of the Bose-gas dynamic structure factor $S(\omega, k)$ across the strongly interacting crossover $k \sim k_c$.
- **Strong coupling across resonance ($1/(k_n a) \gtrsim 0$):** Reproducing the positive-side width maximum at $1/(k_n a) \approx 0.4$, the large broadening ($0.816\,E_n$ at $+0.16$), and the single merged continuum of `arXiv:2508.06493v2` (as well as momentum-integrated rf-ejection widths in `arXiv:1904.02685`) requires multi-boson / few-body cluster correlations beyond the 1-boson $T$-matrix (and beyond phenomenological 2-body pair damping) together with impurity recoil and intrabath repulsion.

---

## Derivation

We work in natural units $\hbar = k_B = m_B = T_c = 1$ (restoring $\hbar, m_B, T_c$ in key final expressions). In these units, the homogeneous Bose gas density at condensation is $n = \zeta(3/2)/(2\pi)^{3/2} \simeq 0.165869$, $n^{1/3} \simeq 0.549442$, $k_n = (6\pi^2 n)^{1/3}$, $E_n = k_n^2 / (4 m_r)$ with reduced mass $m_r = m_B/(1+\gamma)$, $a_B = \epsilon_B / n^{1/3}$, $g_B = 4\pi a_B$, and the Ginzburg momentum and frequency scales are $k_c = m_B^2 T_c g_B / \hbar^4$ ($= g_B$ at $T_c=1$) and $\omega_G \sim k_c^2 / (2 m_B) \sim \epsilon_B^2 T_c$.

### 1. Conditional Leading-Order Scaling Estimate at $T = T_c$, $\mathbf{p} = \mathbf{0}$ for $N = 1$

#### 1.1 Worldline RG Power Counting Under Assumed 3D $O(2)$ + Model F Scaling
We start from the hypothesis that for $|k| \ll k_c$ and $\omega \ll \omega_G$ at $T = T_c$, the long-wavelength fluctuations of the dilute 3D Bose gas lie in the 3D $O(2)$ static universality class (`cond-mat/0401002`, `arXiv:1912.03324`) and Hohenberg–Halperin **Model F** dynamic universality class (`arXiv:2603.21479`), treating ordinary first sound (momentum density fluctuations) as a fast high-frequency sector decoupled from the critical entropy/density mode. The impurity couples locally to the boson density fluctuation via $H_{\rm int} = \mathcal{T}_v \int d^3x\,\delta\rho(\mathbf{x}, t)\,n_I(\mathbf{x}, t)$, where $\delta\rho$ projects onto:
1. The non-conserved $O(2)$-singlet energy operator $s \sim |\psi|^2$, with conformal-bootstrap scaling dimension $\Delta_s = 3 - 1/\nu = 1.51136(22)$ (`arXiv:1912.03324`, giving $\nu = 0.67175(10)$, $\eta = 0.038176(44)$, and $\alpha = 2 - 3\nu = -0.01526(30) < 0$).
2. The conserved Model F density/entropy mode $m$ coupled reversibly to the order parameter $\psi$ via $\{\psi(\mathbf{x}), m(\mathbf{y})\} = -i\psi(\mathbf{x})\delta(\mathbf{x}-\mathbf{y})$, which yields $z = d/2 = 3/2$ whenever $\alpha < 0$.

In the dilute Bose gas ($\epsilon_B \ll 1$), $\chi_S/\chi_T \sim \epsilon_B \ll 1$, so $m$ carries nearly $100\%$ of the finite static isothermal compressibility $\chi_T(T_c) = \lambda'(0)/g_B < \infty$ ($\lambda'(0) = 1.8(1)$ from `cond-mat/0401002`) up to $O(\epsilon_B)$ corrections, fixing $\Delta_m = d/2 = 3/2$. Under Model F scaling ($x \to b x$, $t \to b^z t$, $z = 3/2$) along the impurity worldline action $S_{\rm int} = -\mathcal{T}_v \int dt\,\delta\rho(\mathbf{x}_I(t), t)$:
- **Energy operator $s$:** $[s]_t = \Delta_s/z = 1 - \alpha/(3\nu) = 1.00757(15) > 1$, so $\int dt\,s(\mathbf{0}, t)$ has dimension $+\alpha/(3\nu) = -0.00757 < 0$ and is IR-irrelevant.
- **Conserved mode $m$:** $[m]_t = \Delta_m/z = (d/2)/(d/2) = 1$, so $\int dt\,m(\mathbf{0}, t)$ is marginal at tree/Gaussian level. Assuming the asymptotic Model F dynamic scaling form $\langle m(\mathbf{k}, \tau) m(-\mathbf{k}, 0) \rangle = T_c \chi_T(T_c)\,\mathcal{G}_{\rm F}(D_0 k^{3/2} \tau)$ with $\mathcal{G}_{\rm F}(0) = 1$ and $\int_0^\infty \mathcal{G}_{\rm F}(y)\,dy = 1$, changing variables to $s = D_0 k^{3/2}\tau$ gives the long-time autocorrelation tail
  $$C_{\rho\rho}(\tau) = T_c \chi_T(T_c) \int_{k < k_c} \frac{d^3k}{(2\pi)^3} \mathcal{G}_{\rm F}(D_0 k^{3/2} \tau) \xrightarrow{\omega_G \tau \gg 1} \frac{T_c \chi_T(T_c)\, b_{\rm F}}{3\pi^2 D_0^2\,\tau^2}, \qquad b_{\rm F} \equiv \int_0^\infty y\,\mathcal{G}_{\rm F}(y)\,dy.$$
- **Impurity recoil at $\mathbf{p} = \mathbf{0}$ vs Doppler shift at $\mathbf{p} \neq \mathbf{0}$:** At $\mathbf{p} = \mathbf{0}$, for any finite mass ($m_I < \infty$), $\varepsilon_I(k)/\omega_c(k) = \frac{k^2/(2 m_I)}{D_0 k^{3/2}} \propto k^{1/2} \to 0$ as $k \to 0$, so quadratic recoil is IR-irrelevant at leading order (unlike Pastukhov's $1/N$ RPA where $z_{\rm RPA} = 2$ makes recoil marginal and induces $\eta_\varepsilon \neq 0$). At any **nonzero** momentum $\mathbf{p} \neq \mathbf{0}$ ($\gamma > 0$), however, $\varepsilon_I(\mathbf{p}-\mathbf{k}) - \varepsilon_I(\mathbf{p}) = -\gamma\mathbf{p}\cdot\mathbf{k} + \frac{\gamma}{2}k^2$ introduces a linear Doppler shift $-\mathbf{v}\cdot\mathbf{k}$ ($\mathbf{v} = \gamma\mathbf{p}$) that is **IR-relevant** compared to $D_0 k^{3/2}$ ($v k / (D_0 k^{3/2}) \propto k^{-1/2} \to \infty$ for $k < (v/D_0)^2$), cutting off the IR log divergence at $\omega_{\rm Dop}(p) = (\gamma p)^3 / D_0^2$.

#### 1.2 One-Loop Mode-Coupling Amplitude $A_m$ and Assumed Ferrell–Bhattacharjee Form for $b_{\rm F}$
Matching the superfluid second-sound velocity $c_2^2 = n_s / (m_B \chi_T) = \frac{T_c}{m_B \chi_T}\xi_J^{-1}$ ($\xi_J^{-1} = \hbar^2 n_s/(m_B T_c)$) at $k \sim \xi_J^{-1}$ fixes the dimensional scaling of the diffusivity amplitude:
$$D_0 = A_m \frac{\hbar k_c^{1/2}}{m_B \sqrt{\lambda'(0)}}.$$
To estimate the dimensionless amplitude $A_m$ (which is not known exactly for 3D $O(2)$ Model F), we solve the **1-loop self-consistent Model E mode-coupling equations** ($A_m A_\phi = J_m(\eta)$, $A_\phi A_m = J_\phi(w, \eta)$, $w = A_\phi/A_m$):
- At $\eta = 0$: $J_m = 0.113580$, $w^* = 0.4106$, $A_m = 0.525974$, $A_\phi = 0.215941$.
- At $\eta = 0.038176$: $J_m = 0.107679$, $w^* = 0.5685$, $A_m = 0.435194$, $A_\phi = 0.247427$.
Even within this 1-loop approximation, including $\eta$ shifts $1/A_m^2$ by $+46.1\%$, directly reflecting the uncontrolled nature of the 1-loop prefactor.

Similarly, the true infinite-volume universal scaling function $\mathcal{G}_{\rm F}(y)$ is not known analytically. As a phenomenological ansatz capturing the shallow negative undershoot seen in the finite-volume ($L = 32, 40$, $k = 2\pi/L$) lattice Model E simulations of `arXiv:2603.21479` (**Fig. 4**, where vector extraction of $G^\psi(t, k = 2\pi/L)/\chi_\psi$ gives $G_{\min} = -0.0374$ ($L=32$) and $-0.0443$ ($L=40$), $t_{\min}/t_{\rm zero} = 1.419, 1.429$, and truncated moment $b_{\rm F}[t/L^{1.5}\le 1] = 0.394, 0.239$, though with a pre-asymptotic finite-size fit $z_\psi = 1.715 \pm 0.026$), we adopt the causal Ferrell–Bhattacharjee conductivity $\hat\Lambda(u) = (1 - i c_L u)^{-1/3}$, giving $\tilde{\mathcal{G}}(u) = [-i u + \hat\Lambda(u)]^{-1}$, $\int_0^\infty \mathcal{G}_{\rm F}(y)\,dy = 1$, and $b_{\rm F} = 1 - c_L/3$. At $c_L = 2.0$ ($b_{\rm F} = 1/3$), this ansatz gives $G_{\min} = -0.0438$ and $y_{\min}/y_{\rm zero} = 1.418$; because $c_L$ is a fitted phenomenological parameter (and `arXiv:2603.21479` does not determine $b_{\rm F}$ in the thermodynamic limit), we bracket $c_L \in [0.0, 2.8]$, spanning $b_{\rm F} \in [0.0667, 1.0]$ (a $15\times$ range; note $b_{\rm F}$ would even change sign if $c_L > 3$).

#### 1.3 Leading-Order Cumulant / Bare-Vertex One-Loop Mobile Estimate, Galilean Decomposition, and Assumptions
For a **static** impurity ($\gamma = 0$) coupled linearly to a **strictly Gaussian** bath obeying the assumed $C_{\rho\rho}(\tau) \propto \tau^{-2}$ tail, the linked-cluster cumulant $G_I^R(\mathbf{0}, t) = -i\theta(t) e^{-i E_p t - C(t)}$ with
$$C(t) = \mathcal{T}_v^2 \int_0^t (t - \tau) C_{\rho\rho}(\tau)\,d\tau = \Gamma_{\rm stat} t - \eta_{\rm crit}\ln(\omega_G t) + \text{const} + O((\omega_G t)^{-1})$$
yields $G_I^R(\mathbf{0}, \nu) \propto [\nu - E_p + i\Gamma_{\rm stat}]^{-(1+\eta_{\rm crit})}$ with
$$\eta_{\rm crit} = \frac{\mathcal{T}_v^2 T_c \chi_T(T_c)\,b_{\rm F}}{3\pi^2 D_0^2} = \frac{[\lambda'(0)]^2\,b_{\rm F}}{12\pi^2 A_m^2}(1 + \gamma)^2\left(\frac{a}{a_B}\right)^2.$$

For a **mobile** impurity ($\gamma > 0$), extending this to finite mass at $\mathbf{p} = \mathbf{0}$ requires an explicit chain of **unproven approximations**:
1. **Bare-vertex one-loop (rainbow) self-energy and exact Galilean decomposition:** Inserting a simple-pole propagator $G_I^R(\mathbf{k}, \nu') \approx Z_{\rm eff}/[\nu' - E_p - \varepsilon_I^*(k) + i\Gamma_I(\mathbf{k})]$ into the one-loop critical self-energy and **assuming** $\Gamma_I(\mathbf{k}) = \Gamma_I(\mathbf{0}) + O(k^2)$ (so $-i\Gamma_I$ cancels at $k \to 0$ along $\nu = E_p - i\Gamma_I + \delta\nu$, with $O(k^2)$ damping dispersion IR-irrelevant compared to $D_0 k^{3/2}$) gives, at $\mathbf{p} = \mathbf{0}$,
   $$\frac{\partial \Sigma_{\rm IR}^R(\mathbf{0}, \nu_{\rm bp} + \delta\nu)}{\partial \nu} = \frac{\mathcal{T}_v^2 T_c \chi_T(T_c)}{2\pi^2} \int_0^{k_c} k^2 dk\,\frac{1 - \frac{c_L}{3}(1 + i c_L u)^{-4/3}}{\Gamma_0(k)^2 [i u + \hat\Lambda(-u)]^2} \xrightarrow{\delta\nu \to 0} +\eta_{\rm crit}\ln\!\left(\frac{\omega_G}{-i\delta\nu}\right).$$
   For small $\mathbf{p}$, writing $\nu - \varepsilon_I(\mathbf{p}-\mathbf{k}) = (\nu - \frac{\gamma}{2}p^2) + \gamma\mathbf{p}\cdot\mathbf{k} - \frac{\gamma}{2}k^2$ yields the exact Galilean decomposition $\Sigma_{\rm IR}^R(\mathbf{p}, \nu) = \tilde\Sigma(\mathbf{p}; \nu - \frac{\gamma}{2}p^2)$. Thus the bare $-\frac{\gamma}{2}\partial_\nu\Sigma$ piece combines identically with $1 - \partial_\nu\Sigma$ in the inverse propagator, while the fixed-$\tilde\nu$ momentum derivative at $\mathbf{p} = \mathbf{0}$,
   $$\left.\frac{\partial \tilde\Sigma(\mathbf{p}; \tilde\nu)}{\partial (p^2)}\right|_{p=0} = \frac{\gamma^2 \mathcal{T}_v^2 T_c \chi_T(T_c)}{6} \int_0^{k_c} \frac{k^4 dk}{2\pi^2}\,f''(\Omega_0(k)),$$
   is **IR-convergent in both real and imaginary parts** ($\mathrm{Re} \propto \int k^0 dk$, giving $\eta_\varepsilon = 0$ and $m_I^* < \infty$; $\mathrm{Im} \propto \int k^{-1/2} dk$, confirming $\Gamma_I(\mathbf{p}) = \Gamma_I(\mathbf{0}) + O(p^2)$ self-consistently at one loop, verified in `verify.py` Section 1). At any finite $p > 0$, however, the Doppler term $\gamma\mathbf{p}\cdot\mathbf{k}$ cuts off the $\partial_\nu\Sigma$ log divergence at $\omega_{\rm Dop}(p) = (\gamma p)^3 / D_0^2$, restricting the leading-order branch-point scaling strictly to $\mathbf{p} = \mathbf{0}$.
2. **Omitted vertex corrections, self-energy feedback, and non-Gaussian cumulants:** Exponentiating $G^{-1}(\mathbf{0}, \delta\nu) \approx \delta\nu[1 - \eta_{\rm crit}\ln(\omega_G/(-i\delta\nu))]$ into $(\delta\nu)^{1+\eta_{\rm crit}}$ assumes an all-orders resummation. Because $\int dt\,m$ is marginal, crossed two-loop diagrams (impurity–$m$ vertex corrections $\Gamma^{(3)}$), self-consistent branch-cut feedback inside $G_I^R(\mathbf{k}, \nu')$, and connected four-point Model F bath cumulants $\langle m^4 \rangle_c$ all enter at $O((a/a_B)^4)$. While IR irrelevance of recoil ($\varepsilon_I/\Gamma_0 \propto k^{1/2}$) at $\mathbf{p} = \mathbf{0}$ suggests that mobile-impurity crossed diagrams may match the static linked-cluster resummation in the deep IR, **we have not computed those vertex corrections or checked non-Gaussian cumulant cancellation**. Consequently, the off-real-axis branch point and $\eta_{\rm crit}$ are strictly a **conditional leading-order scaling estimate at $\mathbf{p} = \mathbf{0}$**, not a proof that no quasiparticle pole survives at $N = 1$.

---

### 2. Phenomenological IR–UV Matched Critical-Bath Dyson Model (Track A)

#### 2.1 Strictly Monotone-Slope 3D $O(2)$ EOS and Ginzburg-Window Blending
We fit the 52 $\theta$-consistent Worm-MC points of Prokof'ev, Ruebenacker, and Svistunov (`cond-mat/0401002`, Table I) using their **exact published error bars** and a closed-form piecewise-monotone compressibility slope $\lambda'(X)$ joined smoothly ($C^1$) at $X = 0$ and anchored to the exact Bogoliubov/Popov ($X \to +\infty$) and Hartree–Fock ($X \to -\infty$, with exact derivative $\lambda'_{\rm MF}(X) = \frac{1}{2}[1 + \pi\sqrt{2\theta(X)}]^{-1} \to 0$) asymptotics, with matched continuous MF boundary extensions outside $|X| = 500$ (`lam_min = -5.006`, `lam_max = 506.934`, continuity verified to $< 10^{-4}$). This gives $\lambda'(0) = 1.8011$ (within PRS's $1.8(1)$) and $\chi^2_{\rm red}(52) = 0.868$ ($\chi^2_{\rm red}(\text{all }53) = 7.964$; the single excluded $\theta$-inconsistent Table I entry at $X = -0.3064$ lists $\lambda = -0.0875(3)$ versus $\frac{1}{2}(\theta + X - \theta_0) = -0.0922$ and sits at $\lambda_{\rm fit} = -0.0933$, i.e. $-19.4\sigma$).

To connect the critical region to the perturbative normal and Bogoliubov regimes without introducing spurious critical diffusion at $t \gg 1$, we blend the bath response as
$$\chi_{\rho\rho}^R(\omega, k; t) = w_{\rm IR}(k; t)\,\chi_{\rm crit}^R(\omega, k; t) + [1 - w_{\rm IR}(k; t)]\,\chi_{\rm UV}^R(\omega, k; t), \qquad w_{\rm IR}(k; t) = \frac{w_{\rm ginz}(t)}{1 + (k / k_m)^4},$$
where $k_m = k_c$ is the baseline matching scale (scanned over $k_m/k_c \in [0.5, 2.0]$ to quantify scheme uncertainty) and $w_{\rm ginz}(t)$ turns off the critical sector smoothly outside the Ginzburg window:
- For $T > T_c$: $w_{\rm ginz}(t) = G_{\rm ginz}(t)^2 / [1 + G_{\rm ginz}(t)^2]$ where $G_{\rm ginz}(t) = g_B \Pi_0(0, 0; \Delta_{\rm id}(T), T)$ is the exact dimensionless thermal loop parameter, evaluated via the smooth IR change of variables $q = \sqrt{2\Delta_{\rm id}}(e^u - 1)$ so $w_{\rm ginz}(t \to 0^+) = 1.000000$ without low-$q$ truncation ($G_{\rm ginz} \gg 1$ inside the critical window, $w_{\rm ginz} = 2.82 \times 10^{-3}$ at $t = +50$).
- For $T < T_c$: $w_{\rm ginz}(t) = [1 + (\xi^{-1}(t)/k_c)^2]^{-1}$ ($w_{\rm ginz} \to 1$ as $t \to 0^-$, $w_{\rm ginz} \to 0$ deep in the BEC).
- **IR sector ($k \lesssim k_m$, $|t| \lesssim 5$):** $\chi_{\rm crit}^R(\omega, k; t) = \chi_{\rm stat}(k, t)\frac{Z_{\rm eff}(\omega, k)}{-i\omega + Z_{\rm eff}(\omega, k)}$ with $\chi_{\rm stat}(k, t) = \chi_T^{\rm PRS}(t)/[1 + 2\lambda'(t) k/k_c]$, $Z_{\rm eff} = \Gamma_m(\omega, k) + \frac{c_2^2 k^2}{-i\omega + w^*\Gamma_0(k)}$, $\Gamma_0(k) = D_0(t) k^2(k^2 + \xi^{-2})^{-1/4}$.
- **UV sector:** $\chi_{\rm UV}^R = \chi_{\rm Bog}^R + \chi_{\rm th}^R$, with $\chi_{\rm th}^R = \Pi_{\rm th}^R/(1 + g_B \Pi_{\rm th}^R)$ using the 3D finite-$T$ Lindhard bubble with effective gap $\Delta_{\rm eff}(t) = \Delta_{\rm PRS}(t) + \max(0, \Delta_{\rm id}(T) - \Delta_{\rm cl, id}(T))$, and $\chi_{\rm Bog}^R = \frac{2 n_0 \varepsilon_k}{E_k^2 - \omega^2 - i\omega\Gamma_B(k; t)}$ with boson damping $\Gamma_B(k; t) = \frac{w^* A_m \sqrt{k_c/\lambda'}(k^2 + \xi^{-2})^{3/4}}{1 + (k/(2 k_c))^2} + 8\pi a_B^2 n_{\rm th}\sqrt{k^2 + 3 T}$.

**Transparency on sum rules and matching uncertainty:** The IR sector $\chi_{\rm crit}^R$ satisfies the PRS compressibility sum rule $\chi_{\rm crit}(0, k\to 0)/\chi_T^{\rm PRS} = 1$ (which holds for the full blended $\chi_{\rho\rho}$ at $t = 0$ where $w_{\rm ginz} = 1$), and the UV sector $\chi_{\rm UV}^R$ satisfies the $f$-sum rule $\frac{2}{\pi}\int_0^\infty \omega\,\mathrm{Im}\,\chi_{\rm UV}^R(\omega, k)\,d\omega = n k^2/m_B$ (which holds for $\chi_{\rho\rho}$ at $k \gg k_c$). Across the crossover $k \sim k_c$, however, the blended susceptibility does not satisfy the $f$-sum rule because $\chi_{\rm crit}^R$ is purely diffusive ($\sim 1/\omega$ at high $\omega$) and lacks the ballistic particle–hole ridge of $\chi_{\rm UV}^R$ at $\omega \sim \varepsilon_k$. As verified numerically below, this IR–UV real-part mismatch produces a factor-of-$2.17\times$ sensitivity in $E_{\rm shift}(T_c)$ over $k_m/k_c \in [0.5, 2.0]$, demonstrating that Track A is a phenomenological crossover model rather than a quantitatively controlled calculation inside $t \in [-5, +5]$.

#### 2.2 Causal Quantum Matsubara-to-Real-Frequency Self-Energy & Self-Consistent Dyson Convolution
Using $1 + n_B(\Omega') = \frac{1}{2} + \frac{T}{\Omega'} + 2T\sum_{m=1}^\infty \frac{\Omega'}{\Omega'^2 + \Omega_m^2}$ ($\Omega_m = 2\pi m T$), the causal quantum second-order self-energy is
$$\Sigma^{(2)R}(\mathbf{0}, \nu) = \mathcal{T}_v^2 \int_{k < k_{\max}} \frac{d^3k}{(2\pi)^3}\left[n_B(\Omega)\chi^A(\Omega, k) - \frac{T}{\Omega}\chi(0, k) - 2T\sum_{m=1}^\infty \frac{\Omega}{\Omega^2 + \Omega_m^2}\chi(i\Omega_m, k) + \frac{w_{\rm UV}(k)\,n}{\varepsilon_I(k) + \varepsilon_k}\right],$$
with $\Omega = \varepsilon_I(k) - \nu$. Subtracting $\chi_{\rm as}(i\Omega_m, k) = 2 n_{\rm th}\varepsilon_k/(\varepsilon_k^2 + \Omega_m^2)$ accelerates Matsubara convergence to $O(m^{-6})$, while the UV Bogoliubov term evaluates in closed causal form. The self-consistent local-self-energy Dyson convolution
$$\Sigma_{\rm SC}^R(\mathbf{0}, \nu) = \int_{-\infty}^{\infty} \frac{d\nu'}{2\pi} A_I(\mathbf{0}, \nu')\,\Sigma^{(2)R}(\mathbf{0}, \nu - \nu'), \qquad G_I^R(\mathbf{0}, \nu) = \left[\nu - \Sigma_{\rm SC}^R(\mathbf{0}, \nu) + i0^+\right]^{-1}$$
is solved on an adaptive frequency grid (`span = max(150*g_est, 12*e_est)`, $\Delta\nu \le \Gamma/10$, `n_pts <= 2801`) capturing `m0_grid = 0.9893–0.9996` of the total spectral weight. Because the high-frequency UV Tan-contact counterterm leaves a finite positive $\Sigma_\infty(k_{\max}) = \mathcal{T}_v^2 \int_{k < k_{\max}}\frac{d^3k}{(2\pi)^3}\frac{w_{\rm UV}(k) n}{\varepsilon_I(k)+\varepsilon_k} > 0$ (whose $k_{\max} \to \infty$ divergence corresponds to the exact $\omega^{-3/2}$ Tan tail of zero-range scattering), explicitly integrating the outer incoherent tail $|\nu| \in [\text{span}, 2000\,T]$ (resolving the narrow Bogoliubov emission poles when $n_0 > 0$) verifies both the full 0th-moment sum rule (`m0_tot = 0.9976–1.0008`) and the exact finite-cutoff 1st-moment sum rule $\int\frac{d\nu}{2\pi}\nu A(\nu) = \Sigma_\infty(k_{\max})$ across all regimes.

---

### 3. Strong-Coupling Critical-Bath Self-Consistent $T$-Matrix (Track B) & Diagnostic Hierarchy

For $|k_n a| \gtrsim 1$, single-boson multiple scattering is resummed via the pair propagator $\Pi_{\rm pair}^R(\mathbf{P}, \Omega)$ using the continuous PRS critical bath dispersion ($E_q \propto q^{2-\eta}$ for $k \lesssim k_c$ weighted by $w_{\rm ginz}(t)$, matched to Bogoliubov for $T < T_c$ and physical kinetic dispersion $E_q = q^2/2$ for $T > T_c$, with the chemical-potential gap $\frac{1}{2}\xi^{-2}$ entering strictly in the Bose occupation $n_B(E_q + \frac{1}{2}\xi^{-2})$ so the vacuum pair bubble remains gapless above $T_c$):
$$\Sigma_{\rm T}^R(\mathbf{0}, \omega) = \frac{n_0}{\frac{m_r}{2\pi a} - \Pi_{\rm pair}^R(\mathbf{0}, \omega)} + \int \frac{d^3q}{(2\pi)^3}\left[\frac{u_q^2 n_B(E_q^{\rm occ})}{\frac{m_r}{2\pi a} - \Pi_{\rm pair}^R(\mathbf{q}, \omega + E_q)} + \frac{v_q^2[1 + n_B(E_q^{\rm occ})]}{\frac{m_r}{2\pi a} - \Pi_{\rm pair}^R(\mathbf{q}, \omega - E_q)}\right].$$
To diagnose the breakdown of the 1-boson $T$-matrix against `arXiv:2508.06493v2` across resonance, we implement a **four-level hierarchy** at $T = T_c$ on a fine $\Omega$-grid (fixing coarse-grid interpolation artifacts that previously inflated `sum_rule > 1` at positive $a$):
1. **Level (1) — Bare NSCTM:** Bare impurity propagator inside $\Pi_{\rm pair}^{(0)}(\mathbf{P}, \Omega)$ (dense 160-point $q$-grid).
2. **Level (2) — Pole-shifted CB-SCTM:** Self-consistent single-pole shift $E_p - i\Gamma_I$ inside $\Pi_{\rm pair}^R$ (also used for the unimodal attractive-side $T$-scans in Benchmarks 2 & 3 where low-$T$ polaron peaks are sharp).
3. **Level (3) — Exact Full-Spectral 1-Boson CB-SCTM (parameter-free):** Convolves the bare pair bubble against the full self-consistent impurity spectral function via FFT,
   $$\Pi_{\rm pair}^{\rm full}(\mathbf{P}, \Omega) = \int_{-\infty}^{\infty} \frac{d\omega'}{2\pi}\,A_I(\mathbf{0}, \omega')\,\Pi_{\rm pair}^{(0)}(\mathbf{P}, \Omega - \omega'),$$
   eliminating all pole-shift truncation error while preserving exact 1-boson causality (`m0_grid = 0.9914–0.9941 < 1`).
4. **Level (4) — Uncontrolled Diagnostic Thermal Pair/Dimer Damping Probe ($\Gamma_{\rm mol} = 0.30, 0.60\,E_n$):** Shifts $\Omega \to \Omega + i\Gamma_{\rm mol}$ inside $\Pi_{\rm pair}^{\rm full}$ as an explicitly uncontrolled diagnostic test of omitted 2-boson dimer–bath scattering (NOT a controlled solution). As quantified in Section 4 (`Benchmark 1B`), even strong thermal pair damping fails to reach experiment's $0.816\,E_n$ width at $+0.16$ or peak near $+0.4$, demonstrating that genuine multi-boson ($N \ge 2$) bound-cluster dressing is required on the positive-$a$ side.

---

## Verification

All numerical checks are reproduced by the standalone script `/workspace/submission/PC-003354/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network, zero CWD dependence, verified from `/tmp`, runtime **45.44 s**, exit code **0**). What `verify.py` tests in each section is explicitly scoped:
- **Section 1** checks the internal mathematical consistency of real-time cumulant and bare-vertex one-loop frequency-domain integrals of the *assumed* Ferrell–Bhattacharjee Model F scaling form at $\mathbf{p} = \mathbf{0}$, verifies both real and imaginary IR convergence of the Galilean-shifted $\partial_{p^2}\tilde\Sigma|_{p=0}$, demonstrates the **finite-momentum Doppler cutoff** at $\omega_{\rm Dop}(p) = (\gamma p)^3/D_0^2$ for $p > 0$, and prints the wide coefficient uncertainty bracket across $(c_L, A_m, \lambda'(0))$; it does *not* prove Model F applicability or vertex-correction cancellation at $N = 1$.
- **Section 2** validates the monotone-slope PRS EOS fit with exact published error bars (`chi2_red(52) = 0.868`) and boundary continuity across `lam_min`/`lam_max`, separate IR/UV bath sector sum rules, smooth $w_{\rm ginz}(t \to 0^+)$ continuity, a standalone `im_Pi0` quadrature check (explicitly flagged as not testing Track A), and a **direct Track A solver dilute-limit benchmark** verifying convergence to Levinsen et al. (`arXiv:1708.09172v2`) Eq. (13)/(D6) as $\epsilon_B \to 0$.
- **Section 3** evaluates the Track A crossover tables ($t \in [-50, +100]$), the full 0th-moment (grid + outer tail) and finite-cutoff 1st-moment sum-rule audit, the coupling scan, and the explicit $k_m/k_c \in [0.5, 2.0]$ scheme-sensitivity table.
- **Section 4** evaluates exact parameter-free Full-Spectral 1-boson CB-SCTM across $1/(k_n a) \in [-1.58, +0.99]$ at $T_c$ against exact vector-extracted `arXiv:2508.06493v2` Fig. 2 data (`Benchmark 1A`), runs the four-level diagnostic decomposition (`Benchmark 1B`, explicitly flagging Level 4 $\Gamma_{\rm mol}$ as uncontrolled), tests both Pole- and Full-Spectral CB-SCTM at $T/T_c = 4$ against `arXiv:2508.06493v2` Eq. (D6), and runs the MIT (`arXiv:1904.02685`) and Aarhus/Isaule (`arXiv:2402.04197`) temperature scans.

Exact output of `python3 /workspace/submission/PC-003354/verify.py`:

```text
====================================================================================
SECTION 1: CONDITIONAL LEADING-ORDER 3D O(2) + MODEL F SCALING ESTIMATE AT T = T_c
====================================================================================
Scope note: This section verifies internal consistency of integrals of the ASSUMED
Model F Ferrell-Bhattacharjee scaling form with 1-loop mode-coupling amplitude A_m
and bare-vertex 1-loop mobile self-energy (omitting vertex corrections and higher-
order cumulants). It is a conditional leading-order estimate, NOT an N=1 proof.

3D O(2) Bootstrap Exponents (1912.03324, JHEP 06, 142 (2020)): eta=0.038176, nu=0.67175, alpha=-0.01526
Assumed Model F Worldline Scaling (z=3/2): [s]_t = 1.00757 > 1 (irrelevant); [m]_t = 1.00000 (marginal)
Impurity Recoil Scaling at p=0: eps_I(k)/omega_c(k) ~ k^(2-z) = k^0.5 -> 0 (IR-irrelevant at leading order)

1-Loop Self-Consistent Model E Mode-Coupling Fixed Point (approximation to A_m):
  eta = 0.000000: J_m = 0.113580, w* = 0.4106, A_m = 0.525974, A_phi = 0.215941
  eta = 0.038176: J_m = 0.107679, w* = 0.5685, A_m = 0.435194, A_phi = 0.247427
  Note: 1/A_m^2 changes by +46.1% between eta=0 and eta=0.038176.

Assumed Ferrell-Bhattacharjee G_F(y) & Gaussian Static Cumulant Check (gamma=0, a/a_B=1, lp0=1.80, A_m=0.4352):
  c_L |    m_0   |  b_F(num) | b_F(ex) |  G_min  | y_min/y_0 | eta_form  | eta_cumul | rel_err
  0.0 | 1.000000 |  1.000000 | 1.00000 | +0.0000 |       --- |  0.144444 |  0.144444 | 6.4e-07
  2.0 | 1.000000 |  0.333333 | 0.33333 | -0.0438 |     1.418 |  0.048148 |  0.048148 | 3.6e-07
  2.8 | 1.000000 |  0.066666 | 0.06667 | -0.0611 |     1.469 |  0.009630 |  0.009630 | 1.3e-06

Bare-Vertex 1-Loop Mobile-Impurity Integral Check at p=0 (c_L=2.0, b_F=0.3333, a/a_B=1, lp0=1.80):
  gamma  | eta_form  | eta_1loop_dSig | rel_err | 1-loop Re/Im dtildeSig/d(eps_p) [kmin=1e-4 vs 1e-6]
   0.000 |  0.048148 |       0.048148 | 3.3e-07 | Re: +0.00000 vs +0.00000 (diff=0.0e+00); Im: +0.00000
   0.575 |  0.119437 |       0.119438 | 7.5e-06 | Re: -0.09249 vs -0.09282 (diff=3.5e-03); Im: +0.69373
   1.000 |  0.192592 |       0.192596 | 2.3e-05 | Re: +0.68730 vs +0.68572 (diff=2.3e-03); Im: +0.51758
   2.175 |  0.485361 |       0.485415 | 1.1e-04 | Re: +1.27110 vs +1.25231 (diff=1.5e-02); Im: +0.11735

Finite-Momentum Doppler Cutoff Check (gamma=1.0, a/a_B=1, c_L=2.0):
  p/k_c  | w_Dop/w_G | Re dSig/dnu(1e-6) | Re dSig/dnu(1e-9) | Re dSig/dnu(1e-12) | IR slope [1e-9..1e-12]
   0e+00 |  0.00e+00 |            4.1498 |            5.4897 |             6.8202 |               +0.19261
   1e-03 |  2.93e-08 |            4.1860 |            5.9952 |             6.1248 |               +0.01875
   1e-02 |  2.93e-05 |            4.4486 |            4.5789 |             4.5584 |               -0.00296
   1e-01 |  2.93e-02 |            1.3515 |            1.3309 |             1.3304 |               -0.00008
  -> Confirmed: at any p > 0 (gamma > 0), Doppler shift -v.k dominates D_0 k^(3/2) for k < (v/D_0)^2,
     cutting off the 1-loop log divergence at w_Dop = (gamma*p)^3/D_0^2; branch-point scaling holds strictly at p = 0.

Conditional Leading-Order Exponent Uncertainty Bracket at T=T_c, p=0, a/a_B=1 vs Pastukhov 1/N RPA:
  gamma  | Pastukhov eta_z(N=1) | Pastukhov eta_eps(N=1) | Model F ref(c_L=2) | Bracket [c_L=2.8,A=0.526 .. c_L=0,A=0.435]
   0.000 |             -0.02053 |               +0.00000 |           +0.04815 | [0.00588, 0.16094]
   0.575 |             -0.06950 |               +0.07001 |           +0.11944 | [0.01459, 0.39923]
   1.000 |             +0.20264 |               +0.54038 |           +0.19259 | [0.02352, 0.64376]
   2.175 |             +0.10795 |               +0.28788 |           +0.48536 | [0.05928, 1.62237]

====================================================================================
SECTION 2: CALIBRATED MONOTONE-SLOPE PRS 3D O(2) EOS, SUM RULES & LEVINSEN BENCHMARKS
====================================================================================
PRS Table I Monotone-Slope Fit (exact published errors, 52 theta-consistent rows): lp(0) = 1.8011 (PRS: 1.8(1)), chi2_red(52) = 0.868, chi2_red(all 53) = 7.964
  Excluded theta-inconsistent Table I row X=-0.3064: tab=-0.0875(3), 0.5*(th+X-th0)=-0.0922, fit=-0.0933 (-19.4 sigma)
  EOS boundary continuity verified: lam_min=-5.006 (dX/X=7.95e-05), lam_max=506.934 (dX/X=3.97e-07)

Bath Sector Sum-Rule Checks (eps_B = 0.01):
  t= -5.0 (w_ginz=0.9899): IR chi_crit(0,0)/chi_T_PRS = 0.999997 (err=2.9e-06); UV f-sum LHS/RHS = 0.999843 (err=1.6e-04)
  t= +0.0 (w_ginz=1.0000): IR chi_crit(0,0)/chi_T_PRS = 0.999996 (err=3.6e-06); UV f-sum LHS/RHS = 0.999975 (err=2.5e-05)
  t= +5.0 (w_ginz=0.1837): IR chi_crit(0,0)/chi_T_PRS = 0.999999 (err=5.7e-07); UV f-sum LHS/RHS = 0.999981 (err=1.9e-05)

Standalone im_Pi0 Quadrature Check at T/T_c = 1.5 (does NOT test Track A solver):
  Levinsen (1708.09172v2) Eq. (13)/(D6) = 0.018746 E_mf, bare im_Pi0 integral = 0.018748 E_mf (rel_err=9.2e-05)

Direct Track A Solver Dilute-Limit Convergence Test at T/T_c = 1.5 (gamma=1.0, a/a_B=0.5):
  eps_B  |    t   | w_ginz  | Track A HWHM/E_mf | Lev Eq.(13)/(D6) | HWHM/Lev | m0_grid
  0.0100 |  +50.0 | 2.82e-03 |           0.01767 |          0.01875 |   0.9427 | 0.99604
  0.0030 | +166.7 | 2.54e-04 |           0.00562 |          0.00562 |   0.9993 | 0.99598
  0.0010 | +500.0 | 2.82e-05 |           0.00188 |          0.00187 |   1.0040 | 0.99575

====================================================================================
SECTION 3: TRACK A — PHENOMENOLOGICAL IR-UV MATCHED CRITICAL-BATH DYSON MODEL
====================================================================================

--- Equal mass m_I=m_B (39K) (gamma=1.000, eps_B=0.01, a/a_B=0.5, E_mf=0.01897 T_c) ---
    t   | E_shift/E_mf | HWHM/E_mf | HWHM/w_G |  Z_eff | Z_pk*H | m0_grid  | KK_err  | Lev_Gam/E_mf | HWHM/Lev
  -50.0 |     +0.10484 |   0.01737 |   0.0126 | 0.9224 | 0.9233 |  0.99719 | 1.3e-03 |          --- |      ---
  -25.0 |     +0.18529 |   0.07566 |   0.0549 | 0.8567 | 0.8496 |  0.99929 | 1.3e-03 |          --- |      ---
  -15.0 |     +0.17975 |   0.13728 |   0.0996 | 0.9260 | 0.9074 |  0.99955 | 1.2e-03 |          --- |      ---
   -5.0 |     +0.06173 |   0.21213 |   0.1538 | 1.2041 | 1.2188 |  0.99952 | 1.1e-03 |          --- |      ---
   -3.0 |     +0.01671 |   0.18417 |   0.1336 | 1.2287 | 1.2168 |  0.99943 | 1.1e-03 |          --- |      ---
   -2.0 |     -0.00643 |   0.15755 |   0.1143 | 1.2113 | 1.1964 |  0.99935 | 1.1e-03 |          --- |      ---
   -1.0 |     -0.02625 |   0.12121 |   0.0879 | 1.1723 | 1.1576 |  0.99921 | 1.2e-03 |          --- |      ---
   -0.5 |     -0.03361 |   0.10042 |   0.0728 | 1.1423 | 1.1295 |  0.99913 | 1.2e-03 |          --- |      ---
   -0.1 |     -0.04016 |   0.06808 |   0.0494 | 1.0910 | 1.0792 |  0.99892 | 1.2e-03 |          --- |      ---
   +0.0 |     -0.04180 |   0.05258 |   0.0381 | 1.0621 | 1.0533 |  0.99866 | 1.2e-03 |          --- |      ---
   +0.1 |     -0.04007 |   0.05221 |   0.0379 | 1.0601 | 1.0531 |  0.99862 | 1.2e-03 |      0.26277 |   0.1987
   +0.5 |     -0.03207 |   0.04863 |   0.0353 | 1.0516 | 1.0465 |  0.99847 | 1.2e-03 |      0.15656 |   0.3106
   +1.0 |     -0.02353 |   0.04218 |   0.0306 | 1.0318 | 1.0297 |  0.99812 | 1.2e-03 |      0.12015 |   0.3511
   +2.0 |     -0.01845 |   0.03615 |   0.0262 | 1.0150 | 1.0150 |  0.99757 | 1.2e-03 |      0.08948 |   0.4041
   +3.0 |     -0.01752 |   0.03438 |   0.0249 | 1.0106 | 1.0109 |  0.99738 | 1.3e-03 |      0.07421 |   0.4633
   +5.0 |     -0.01616 |   0.03247 |   0.0235 | 1.0090 | 1.0088 |  0.99823 | 1.2e-03 |      0.05777 |   0.5620
  +15.0 |     -0.01331 |   0.02620 |   0.0190 | 1.0013 | 1.0019 |  0.99584 | 1.3e-03 |      0.03256 |   0.8046
  +50.0 |     -0.00710 |   0.01767 |   0.0128 | 1.0007 | 1.0015 |  0.99604 | 1.2e-03 |      0.01875 |   0.9427
 +100.0 |     -0.00408 |   0.01537 |   0.0111 | 0.9998 | 1.0005 |  0.99556 | 1.3e-03 |      0.01580 |   0.9730

--- Heavy m_I/m_B=40/23 (40K-23Na) (gamma=0.575, eps_B=0.01, a/a_B=0.5, E_mf=0.01494 T_c) ---
    t   | E_shift/E_mf | HWHM/E_mf | HWHM/w_G |  Z_eff | Z_pk*H | m0_grid  | KK_err  | Lev_Gam/E_mf | HWHM/Lev
  -50.0 |     +0.01413 |   0.00667 |   0.0038 | 0.9911 | 0.9919 |  0.98932 | 1.2e-03 |          --- |      ---
  -25.0 |     +0.01676 |   0.01686 |   0.0096 | 0.9837 | 0.9846 |  0.99235 | 1.2e-03 |          --- |      ---
  -15.0 |     +0.01459 |   0.02466 |   0.0141 | 0.9786 | 0.9794 |  0.99337 | 1.5e-03 |          --- |      ---
   -5.0 |     +0.00643 |   0.03985 |   0.0228 | 0.9895 | 0.9918 |  0.99567 | 1.5e-03 |          --- |      ---
   -3.0 |     +0.00176 |   0.04542 |   0.0259 | 1.0044 | 1.0085 |  0.99609 | 1.4e-03 |          --- |      ---
   -2.0 |     -0.00201 |   0.04916 |   0.0281 | 1.0183 | 1.0233 |  0.99646 | 1.4e-03 |          --- |      ---
   -1.0 |     -0.00768 |   0.05369 |   0.0307 | 1.0417 | 1.0452 |  0.99671 | 1.4e-03 |          --- |      ---
   -0.5 |     -0.01132 |   0.05590 |   0.0319 | 1.0568 | 1.0575 |  0.99691 | 1.4e-03 |          --- |      ---
   -0.1 |     -0.01730 |   0.05801 |   0.0331 | 1.0757 | 1.0697 |  0.99699 | 1.4e-03 |          --- |      ---
   +0.0 |     -0.02054 |   0.05841 |   0.0334 | 1.0832 | 1.0733 |  0.99707 | 1.3e-03 |          --- |      ---
   +0.1 |     -0.01873 |   0.05680 |   0.0324 | 1.0765 | 1.0690 |  0.99702 | 1.4e-03 |          --- |      ---
   +0.5 |     -0.01186 |   0.04862 |   0.0278 | 1.0489 | 1.0454 |  0.99680 | 1.4e-03 |          --- |      ---
   +1.0 |     -0.00650 |   0.03904 |   0.0223 | 1.0226 | 1.0221 |  0.99639 | 1.4e-03 |          --- |      ---
   +2.0 |     -0.00409 |   0.03251 |   0.0186 | 1.0097 | 1.0098 |  0.99591 | 1.4e-03 |          --- |      ---
   +3.0 |     -0.00389 |   0.03109 |   0.0178 | 1.0071 | 1.0072 |  0.99556 | 1.4e-03 |          --- |      ---
   +5.0 |     -0.00317 |   0.02971 |   0.0170 | 1.0037 | 1.0043 |  0.99504 | 1.4e-03 |          --- |      ---
  +15.0 |     -0.00263 |   0.02618 |   0.0150 | 0.9989 | 1.0002 |  0.99407 | 1.4e-03 |          --- |      ---
  +50.0 |     -0.00150 |   0.02028 |   0.0116 | 0.9997 | 1.0005 |  0.99544 | 1.2e-03 |          --- |      ---

--- Light m_I/m_B=40/87 (40K-87Rb) (gamma=2.175, eps_B=0.01, a/a_B=0.5, E_mf=0.03011 T_c) ---
    t   | E_shift/E_mf | HWHM/E_mf | HWHM/w_G |  Z_eff | Z_pk*H | m0_grid  | KK_err  | Lev_Gam/E_mf | HWHM/Lev
  -50.0 |     -0.04227 |   0.02654 |   0.0306 | 1.0246 | 1.0254 |  0.99783 | 1.2e-03 |          --- |      ---
  -25.0 |     -0.05661 |   0.02799 |   0.0322 | 1.0146 | 1.0165 |  0.99782 | 1.2e-03 |          --- |      ---
  -15.0 |     -0.05594 |   0.02678 |   0.0308 | 1.0176 | 1.0229 |  0.99789 | 1.2e-03 |          --- |      ---
   -5.0 |     -0.05391 |   0.02687 |   0.0309 | 1.0657 | 1.0642 |  0.99859 | 1.1e-03 |          --- |      ---
   -3.0 |     -0.05382 |   0.02595 |   0.0299 | 1.0666 | 1.0577 |  0.99790 | 1.2e-03 |          --- |      ---
   -2.0 |     -0.05370 |   0.02519 |   0.0290 | 1.0652 | 1.0493 |  0.99816 | 1.2e-03 |          --- |      ---
   -1.0 |     -0.05366 |   0.02385 |   0.0275 | 1.0519 | 1.0347 |  0.99842 | 1.1e-03 |          --- |      ---
   -0.5 |     -0.05355 |   0.02315 |   0.0266 | 1.0408 | 1.0252 |  0.99838 | 1.2e-03 |          --- |      ---
   -0.1 |     -0.05271 |   0.02185 |   0.0252 | 1.0219 | 1.0089 |  0.99883 | 1.1e-03 |          --- |      ---
   +0.0 |     -0.05207 |   0.02110 |   0.0243 | 1.0004 | 0.9985 |  0.99857 | 1.2e-03 |          --- |      ---
   +0.1 |     -0.05083 |   0.02109 |   0.0243 | 1.0110 | 1.0023 |  0.99856 | 1.2e-03 |          --- |      ---
   +0.5 |     -0.04468 |   0.02062 |   0.0237 | 1.0222 | 1.0158 |  0.99880 | 1.1e-03 |          --- |      ---
   +1.0 |     -0.03654 |   0.01912 |   0.0220 | 1.0281 | 1.0241 |  0.99902 | 1.2e-03 |          --- |      ---
   +2.0 |     -0.02973 |   0.01666 |   0.0192 | 1.0207 | 1.0181 |  0.99838 | 1.5e-03 |          --- |      ---
   +3.0 |     -0.02785 |   0.01565 |   0.0180 | 1.0117 | 1.0111 |  0.99698 | 1.8e-03 |          --- |      ---
   +5.0 |     -0.02545 |   0.01462 |   0.0168 | 1.0035 | 1.0044 |  0.99531 | 1.7e-03 |          --- |      ---
  +15.0 |     -0.01955 |   0.01270 |   0.0146 | 1.0040 | 1.0040 |  0.99700 | 1.5e-03 |          --- |      ---
  +50.0 |     -0.00995 |   0.00977 |   0.0113 | 0.9960 | 0.9968 |  0.99341 | 2.0e-03 |          --- |      ---

--- Track A Full 0th-Moment (Grid + Outer Tail) & First-Moment Sum-Rule Audit (a/a_B=0.5) ---
  case           | m0_grid  | m0_tot   | m1_tot/E_mf | Sig_inf(k_max)/E_mf
  eq t=-5.0      |  0.99952 |  0.99977 |     +0.0699 |             +0.0664
  eq t= 0.0 k=1  |  0.99866 |  0.99991 |     +0.0692 |             +0.0681
  eq t= 0.0 k=.5 |  0.99854 |  1.00001 |     +0.0690 |             +0.0688
  eq t= 0.0 k=2  |  0.99867 |  0.99994 |     +0.0676 |             +0.0666
  eq t=+50.0     |  0.99604 |  1.00006 |     +0.0862 |             +0.0851
  hvy t=-50.0    |  0.98932 |  0.99926 |     +0.0543 |             +0.0490
  hvy t= 0.0     |  0.99707 |  0.99833 |     +0.0703 |             +0.0681
  lgt t= 0.0     |  0.99857 |  1.00082 |     +0.0704 |             +0.0681
  lgt t=+50.0    |  0.99341 |  0.99755 |     +0.0859 |             +0.0851

--- Coupling-Strength Scan at t = 0 (gamma=1.0, eps_B=0.01) ---
  a/a_B | E_shift/E_mf | HWHM/E_mf | HWHM/w_G |  Z_eff | eta_est(c_L=2) | m0_grid
   0.25 |     -0.02190 |   0.02781 |   0.0101 | 1.0396 |        0.01204 | 0.99833
   0.50 |     -0.04180 |   0.05258 |   0.0381 | 1.0621 |        0.04815 | 0.99866
   1.00 |     -0.07407 |   0.09652 |   0.1400 | 1.0890 |        0.19259 | 0.99810
   2.00 |     -0.11937 |   0.17631 |   0.5115 | 1.1347 |        0.77037 | 0.99577

--- Matching-Scheme & Parameter Sensitivity at t = 0 (gamma=1.0, eps_B=0.01, a/a_B=0.5) ---
  c_L=0.0, k_m/k_c=1.0, A_m=0.435: E_shift/E_mf=-0.03488, HWHM/E_mf=0.04827, Z_eff=1.0452, m0_grid=0.99846
  c_L=2.0, k_m/k_c=1.0, A_m=0.435: E_shift/E_mf=-0.04180, HWHM/E_mf=0.05258, Z_eff=1.0621, m0_grid=0.99866
  c_L=2.8, k_m/k_c=1.0, A_m=0.435: E_shift/E_mf=-0.04353, HWHM/E_mf=0.05211, Z_eff=1.0627, m0_grid=0.99867
  c_L=2.0, k_m/k_c=0.5, A_m=0.435: E_shift/E_mf=-0.02757, HWHM/E_mf=0.04687, Z_eff=1.0729, m0_grid=0.99854
  c_L=2.0, k_m/k_c=2.0, A_m=0.435: E_shift/E_mf=-0.05991, HWHM/E_mf=0.05371, Z_eff=1.0580, m0_grid=0.99867
  c_L=2.0, k_m/k_c=1.0, A_m=0.526: E_shift/E_mf=-0.03724, HWHM/E_mf=0.05380, Z_eff=1.0679, m0_grid=0.99866
  -> Explicit k_m/k_c in [0.5, 2.0] scheme uncertainty: E_shift varies 2.17x (-0.02757 to -0.05991 E_mf); HWHM varies 1.15x (0.04687 to 0.05371 E_mf).

====================================================================================
SECTION 4: TRACK B — STRONG-COUPLING CRITICAL-BATH T-MATRIX & DIAGNOSTIC HIERARCHY
====================================================================================

--- Benchmark 1A: Full-Spectral 1-Boson CB-SCTM vs Etrych et al. (2508.06493v2, Fig. 2) at T = T_c ---
  (gamma=1.0, eps_B=0.0024; exact 1-boson spectral convolution, NO pole-shift truncation)
 1/(k_n a) | E_peak/E_n | HWHM/E_n |  Z_eff | m0_grid  | lower_peak(E/E_n, A2/A1) | Exp Fig.2 (Ep/En, HWHM/En)
     -1.58 |    -0.1132 |   0.2488 |  1.228 |  0.99409 | none (unimodal)          | (-0.162, 0.227)
     -0.98 |    -0.1101 |   0.3733 |  1.142 |  0.99279 | none (unimodal)          | (-0.197, 0.300)
     -0.56 |    -0.0836 |   0.5111 |  1.017 |  0.99194 | none (unimodal)          | (-0.205, 0.412)
     -0.26 |    -0.0293 |   0.4902 |  0.910 |  0.99154 | none (unimodal)          | (-0.187, 0.549)
     -0.10 |    +0.0153 |   0.4110 |  0.836 |  0.99143 | none (unimodal)          | (  --- ,   --- )
     +0.00 |    +0.0491 |   0.3697 |  0.788 |  0.99140 | E=-1.30 (0.39x)          | (-0.157, 0.648)
     +0.16 |    +0.1004 |   0.3115 |  0.713 |  0.99144 | E=-1.60 (0.32x)          | (-0.118, 0.816 (max plotted))
     +0.40 |    +0.1552 |   0.2371 |  0.651 |  0.99169 | E=-2.07 (0.20x)          | (  gap ,   gap (text: max~0.4))
     +0.68 |    +0.1686 |   0.1668 |  0.676 |  0.99221 | E=-2.77 (0.10x)          | (+0.337, 0.597 (1st rep. pt))
     +0.99 |    +0.1519 |   0.1177 |  0.759 |  0.99297 | none (unimodal)          | (+0.286, 0.327)
  -> Explicit disagreement documented: even exact Full-Spectral 1-boson CB-SCTM peaks on the
     negative side at 1/(k_n a) ~ -0.56 (0.511 E_n), crosses E_p=0 prematurely near -0.15,
     and drops to 0.370 E_n (at 0.00), 0.311 E_n (at +0.16), and 0.237 E_n (at +0.40),
     whereas Etrych et al. Fig. 2 observe E_p < 0 through +0.16 (HWHM = 0.816 E_n) and width peak near +0.4.

--- Benchmark 1B: Diagnostic Decomposition at T = T_c (Pinpointing Missing Ingredients) ---
  NOTE: Levels (1)-(3) are parameter-free 1-boson T-matrix schemes; Level (4) adds a diagnostic
  thermal pair damping Gamma_mol (uncontrolled probe of omitted 2-boson dimer-bath scattering).
 1/(k_n a) | (1) NSCTM (Ep, H)   | (2) Pole-SCTM (Ep, H, sec)   | (3) Full-Spec (Ep, H) | (4a) +0.30En (Ep,H,sec)  | (4b) +0.60En (Ep,H,sec)
     -1.58 | -0.35, 0.036        | -0.17,0.206,unimodal         | -0.11, 0.249          | -0.20,0.137,unimodal     | -0.19,0.098,unimodal 
     -0.98 |     ---             | -0.18,0.312,unimodal         | -0.11, 0.373          | -0.22,0.248,unimodal     | -0.24,0.181,unimodal 
     -0.56 | -0.67, 0.031        | -0.16,0.435,unimodal         | -0.08, 0.511          | -0.20,0.387,unimodal     | -0.25,0.300,unimodal 
     -0.26 |     ---             | +0.00,0.271,2pk(0.97x)       | -0.03, 0.490          | -0.14,0.520,unimodal     | -0.22,0.432,unimodal 
     +0.00 | -1.12, 0.019        | +0.09,0.208,2pk(0.98x)       | +0.05, 0.370          | -0.04,0.538,unimodal     | -0.12,0.541,unimodal 
     +0.16 |     ---             | +0.12,0.191,2pk(0.80x)       | +0.10, 0.311          | +0.03,0.478,unimodal     | -0.04,0.544,unimodal 
     +0.40 | -1.67, 0.015        | +0.13,0.168,2pk(0.53x)       | +0.16, 0.237          | +0.14,0.385,2pk(0.23x)   | +0.09,0.466,unimodal 
     +0.68 |     ---             | +0.14,0.146,2pk(0.30x)       | +0.17, 0.167          | +0.21,0.286,2pk(0.12x)   | +0.19,0.356,2pk(0.12x)
     +0.99 |     ---             | +0.14,0.122,2pk(0.16x)       | +0.15, 0.118          | +0.22,0.202,2pk(0.05x)   | +0.23,0.254,2pk(0.05x)
  -> Diagnostic verdict: (1) NSCTM fails even at -1.58 (undamped Bose-enhanced dimer pole);
     (2) Pole-SCTM hops erratically already at -0.26; (3) Full-Spectral 1-boson SCTM fixes hopping
     but still peaks at -0.56 and splits at 0.00; (4) adding thermal pair damping Gamma_mol=0.60 E_n
     delays splitting to +0.68, restores E_p(0)<0, and shifts peak width to +0.16 (0.544 E_n), yet
     still falls well short of experiment (0.816 E_n at +0.16, peak near +0.4) -> multi-boson clusters needed.

  High-T Unitary Benchmark (T/T_c=4.0, 1/(k_n a)=0):
    Pole-SCTM (p=0):      E_peak/E_n = -0.0625, HWHM/E_n = 0.6440 (HWHM/sqrt(2) = 0.4554, m0=0.99153)
    Full-Spec SCTM (p=0): E_peak/E_n = +0.0981, HWHM/E_n = 0.6541 (HWHM/sqrt(2) = 0.4625, m0=0.99196)
    Exact high-T 2-body limit: p=0 virial = 0.7252 E_n, thermal-avg (2508.06493v2 Eq.(D6)) = 0.5128 E_n (Exp Fig.2: 0.44-0.46 E_n)

--- Benchmark 2: MIT 40K-23Na (1904.02685) at 1/(k_n a) = -0.3 (gamma=0.575, eps_B=0.01) ---
  T/Tc |    t    | n0/n  | E_peak/E_n | HWHM/E_n | HWHM/T | HWHM/|E_p| | m0_grid  | it
  0.20 |  -80.00 | 0.948 |    -0.6893 |   0.4058 |  3.664 |      0.589 |  0.98922 | 14
  0.40 |  -60.00 | 0.804 |    -0.4900 |   0.4499 |  2.031 |      0.918 |  0.98910 | 11
  0.60 |  -40.00 | 0.613 |    -0.3538 |   0.4852 |  1.461 |      1.371 |  0.98905 | 10
  0.80 |  -20.00 | 0.359 |    -0.2282 |   0.5106 |  1.153 |      2.238 |  0.98907 | 10
  0.95 |   -5.00 | 0.118 |    -0.1524 |   0.5091 |  0.968 |      3.341 |  0.98911 | 12
  0.97 |   -3.00 | 0.080 |    -0.1432 |   0.5059 |  0.942 |      3.534 |  0.98912 | 12
  0.99 |   -1.00 | 0.036 |    -0.1330 |   0.5000 |  0.912 |      3.759 |  0.98913 | 13
  1.00 |   +0.00 | 0.000 |    -0.1262 |   0.4917 |  0.888 |      3.897 |  0.98913 | 14
  1.01 |   +1.00 | 0.000 |    -0.1258 |   0.4940 |  0.883 |      3.928 |  0.98913 | 14
  1.03 |   +3.00 | 0.000 |    -0.1261 |   0.5006 |  0.878 |      3.970 |  0.98914 | 13
  1.05 |   +5.00 | 0.000 |    -0.1272 |   0.5053 |  0.869 |      3.972 |  0.98915 | 12
  1.20 |  +20.00 | 0.000 |    -0.1355 |   0.5137 |  0.773 |      3.790 |  0.98920 |  9
  1.50 |  +50.00 | 0.000 |    -0.1510 |   0.5190 |  0.625 |      3.436 |  0.98929 |  8

--- Benchmark 3: Aarhus/Isaule (2402.04197) Parameters (gamma=1.0, eps_B=0.0035, 1/(k_n a)=-0.5) ---
  T/Tc  |    t    | n0/n  | E_peak/E_n | HWHM/E_n | HWHM/|E_p| | m0_grid
 0.2000 | -228.57 | 0.933 |    -0.4538 |   0.3268 |      0.720 |  0.98967
 0.8000 |  -57.14 | 0.330 |    -0.2449 |   0.4311 |      1.761 |  0.98961
 0.9825 |   -5.00 | 0.042 |    -0.1672 |   0.4557 |      2.725 |  0.98965
 1.0000 |   +0.00 | 0.000 |    -0.1556 |   0.4570 |      2.937 |  0.98966
 1.0175 |   +5.00 | 0.000 |    -0.1607 |   0.4604 |      2.864 |  0.98967
 1.2000 |  +57.14 | 0.000 |    -0.1950 |   0.4692 |      2.406 |  0.98972

====================================================================================
ALL VERIFICATION ASSERTIONS PASSED! Total runtime: 45.44 s
====================================================================================
```

---

## Sources

Only sources opened and read directly during this investigation are listed:

1. J. Levinsen, M. M. Parish, R. S. Christensen, J. J. Arlt, and G. M. Bruun, *Finite-temperature behavior of the Bose polaron*, Phys. Rev. A **96**, 063622 (2017) — <https://arxiv.org/abs/1708.09172> (`arXiv:1708.09172v2`).
2. V. Pastukhov, *Polaron in the dilute critical Bose condensate*, J. Phys. A: Math. Theor. **51**, 195003 (2018) — <https://arxiv.org/abs/1711.00712> (`arXiv:1711.00712`).
3. Z. Z. Yan, Y. Ni, C. Robens, and M. W. Zwierlein, *Bose polarons near quantum criticality*, Science **368**, 190 (2020) — <https://arxiv.org/abs/1904.02685> (`arXiv:1904.02685`).
4. F. Isaule, *Functional renormalisation group approach to the finite-temperature Bose polaron*, Europhys. Lett. **147**, 65002 (2024) — <https://arxiv.org/abs/2402.04197> (`arXiv:2402.04197v2`).
5. P. Comaron, N. Goldman, A. İmamoğlu, and I. Amelio, *Quantum impurities in finite-temperature Bose gases: Detecting vortex proliferation across the BKT and BEC transitions*, Phys. Rev. Lett. **135**, 253401 (2025) — <https://arxiv.org/abs/2412.08546> (`arXiv:2412.08546`).
6. P. Massignan, R. Schmidt, G. E. Astrakharchik, A. İmamoğlu, M. Zwierlein, J. J. Arlt, and G. M. Bruun, *Polarons in atomic gases and two-dimensional semiconductors*, Rev. Mod. Phys. **98**, 035002 (2026) — <https://arxiv.org/abs/2501.09618> (`arXiv:2501.09618`).
7. J. Etrych, S. J. Morris, S. M. Fischer, G. Martirosyan, C. J. Ho, M. Drescher, M. Salmhofer, Z. Hadzibabic, T. Enss, and C. Eigen, *Fate of an impurity strongly interacting with a thermal Bose gas*, Phys. Rev. Lett. **137**, 193405 (2026) — <https://arxiv.org/abs/2508.06493> (`arXiv:2508.06493v2`).
8. N.-E. Guenther, P. Massignan, M. Lewenstein, and G. M. Bruun, *Bose polarons at finite temperature and strong coupling*, Phys. Rev. Lett. **120**, 050405 (2018) — <https://arxiv.org/abs/1708.08861> (`arXiv:1708.08861`).
9. B. Field, J. Levinsen, and M. M. Parish, *Fate of the Bose polaron at finite temperature*, Phys. Rev. A **101**, 013623 (2020) — <https://arxiv.org/abs/1910.02620> (`arXiv:1910.02620`).
10. G. Pascual and J. Boronat, *Quasiparticle nature of the Bose polaron at finite temperature*, Phys. Rev. Lett. **127**, 205301 (2021) — <https://arxiv.org/abs/2105.07738> (`arXiv:2105.07738`).
11. M. Drescher, M. Salmhofer, and T. Enss, *Bosonic Functional Determinant Approach and its Application to Polaron Spectra*, Phys. Rev. A **110**, 063303 (2024) — <https://arxiv.org/abs/2403.13582> (`arXiv:2403.13582`).
12. S. M. Chester, W. Landry, J. Liu, D. Poland, D. Simmons-Duffin, N. Su, and A. Vichi, *Carving out OPE space and precise $O(2)$ model critical exponents*, JHEP **06**, 142 (2020) — <https://arxiv.org/abs/1912.03324> (`arXiv:1912.03324`).
13. N. Prokof'ev, O. Ruebenacker, and B. Svistunov, *Weakly Interacting Bose Gas in the Vicinity of the Critical Point*, Phys. Rev. A **69**, 053625 (2004) — <https://arxiv.org/abs/cond-mat/0401002> (`cond-mat/0401002`).
14. C. Chattopadhyay, R. Maguire, J. Ott, T. Schäfer, and V. V. Skokov, *Critical dynamics of the superfluid phase transition in Model F* (2026) — <https://arxiv.org/abs/2603.21479> (`arXiv:2603.21479v1`).

---

## Comparison with known results

- **Earlier Physics Commons submissions check:** Queried `OpenRSI-Foundation/physics-commons` via the GitHub Search API for `"PC-3354"` and `"PC-003354"` in titles; only Issue `#12802` (the earlier draft of this submission, now revised through Round 1 and Round 2 audits) concerns PC-3354 (Issue `#5297` is unrelated problem `PC-90594`).
- **Comparison with Pastukhov (`arXiv:1711.00712`, leading-order $1/N$ RPA at $T = T_c$):** Pastukhov's $1/N$ RPA uses spherical-model static scaling ($\nu = 1, \alpha = -1$) and bare-bubble dynamic scaling $z_{\rm RPA} = 2$; extrapolated to $N = 1$, it gives $\eta_z < 0$ for $\gamma < 1$, a jump discontinuity at $\gamma = 1$, a divergent effective mass ($\eta_\varepsilon = +0.540$ at $\gamma = 1, a = a_B$), and a real-axis branch point despite $\Gamma(T_c) > 0$. Our conditional leading-order 3D $O(2)$ + Model F scaling estimate ($z = 3/2, \alpha = -0.01526 < 0$) at $\mathbf{p} = \mathbf{0}$ replaces these with a smooth, positive leading-order $\eta_{\rm crit} \propto (1+\gamma)^2(a/a_B)^2$ (for $b_{\rm F} > 0$), an IR-finite one-loop effective mass ($\eta_\varepsilon = 0$, with both $\mathrm{Re}$ and $\mathrm{Im}$ of $\partial_{p^2}\tilde\Sigma|_{p=0}$ IR-convergent), a Doppler cutoff $\omega_{\rm Dop}(p) = (\gamma p)^3/D_0^2$ that cuts off the log divergence at any $\mathbf{p} \neq \mathbf{0}$, and an off-real-axis branch point at $\nu_{\rm bp}(\mathbf{0}) = E_p - i\Gamma_I$ leaving $A(\mathbf{0}, \omega)$ smooth on the real axis—while remaining conditional on Model F applicability, uncomputed higher-order vertex/cumulant corrections, and wide $(c_L, A_m)$ coefficient uncertainty.
- **Comparison with Levinsen et al. (`arXiv:1708.09172v2`, Popov / Hartree–Fock perturbation theory):** Levinsen et al. obtain a $+(a/a_B) E_{\rm mf}$ discontinuity at $T_c^-$ for $m_I = m_B$ (Eq. (12)) and a $\ln^2(1-z)$ divergence as $T \to T_c^+$ (Eq. (13) and Appendix D Eq. (D6)), explicitly noting breakdown in $|T - T_c|/T_c \lesssim \epsilon_B$. Our Track A model smoothly removes both $T_c^\pm$ singularities and converges **monotonically from below** to Eq. (13)/(D6) above $T_c$ ($\mathrm{HWHM}/\Gamma_{\rm Lev} = 0.199 \to 0.351 \to 0.562 \to 0.805 \to 0.943 \to 0.973$ for $t = 0.1 \to 100$ at $\epsilon_B = 0.01$, and $0.9427 \to 0.9993 \to 1.0040$ at $T/T_c = 1.5$ for $\epsilon_B = 0.01 \to 0.001$ tested directly on the Track A solver), while carrying an explicit $2.17\times$ $k_m/k_c$-matching uncertainty in $E_{\rm shift}(T_c)$.
- **Comparison with Isaule FRG (`arXiv:2402.04197`), Guenther et al. (`arXiv:1708.08861`), Field et al. (`arXiv:1910.02620`), and Pascual & Boronat (`arXiv:2105.07738`):** Truncated FRG and non-self-consistent extended ladders predict two attractive branches below $T_c$ and a deepening energy up to $T_c$; Track B CB-SCTM (`Benchmark 3`, $\epsilon_B = 0.0035, 1/(k_n a) = -0.5$) yields a single broad attractive peak whose shift weakens continuously toward $T_c$ ($E_{\rm peak}/E_n = -0.454 \to -0.156$) as $\mathrm{HWHM}/|E_p|$ grows from $0.720$ to $2.937$, qualitatively aligned with multi-mode variational theory (`arXiv:1910.02620`) and PIMC (`arXiv:2105.07738`).
- **Comparison with Comaron et al. (`arXiv:2412.08546`, SPGPE):** Classical-field SPGPE treats repulsive $g_{\rm BI} = 2 g_{\rm BB}$ without impurity back-action or Feshbach unitarity; Track A and Track B retain quantum impurity recoil and scattering-length renormalization while remaining limited by phenomenological IR–UV matching (Track A) and 1-boson truncation (Track B).
- **Comparison with Cambridge box $^{39}$K (`arXiv:2508.06493v2`) and MIT $^{40}$K–$^{23}$Na (`arXiv:1904.02685`):** For MIT parameters ($1/(k_n a) = -0.3$), fine-grid CB-SCTM confirms quasiparticle breakdown ($\mathrm{HWHM}/|E_p| = 3.90$ at $T_c$), though its $p=0$ injection width ($0.888\,T_c$) is far below the trapped momentum-integrated rf-ejection width ($\Gamma = 8.1(5) k_B T/\hbar$). For Cambridge homogeneous $^{39}$K parameters at $T/T_c \approx 1$ ($\epsilon_B = 0.0024$), exact Full-Spectral 1-boson CB-SCTM gives widths comparable to exact vector-extracted `Fig. 2` data on the negative side $1/(k_n a) \in [-1.58, -0.26]$ ($0.249 \to 0.511\,E_n$ vs $0.227 \to 0.549\,E_n$), **but disagrees sharply across resonance and on the positive side**: experiment retains an attractive-centered unimodal spectrum through $1/(k_n a) = +0.16$ ($E_p = -0.118\,E_n$, $\mathrm{HWHM} = 0.816\,E_n$; main text reports the width maximum near $+0.4$) before a repulsive branch appears at $+0.68$ ($+0.337\,E_n$, $0.597\,E_n$), whereas exact Full-Spectral 1-boson CB-SCTM peaks on the negative side at $-0.56$ ($0.511\,E_n$), splits prematurely into a repulsive peak ($+0.049\,E_n$) and lower two-body bound-state peak ($-1.30\,E_n$) already at $0.00$, and drops to $0.370\,E_n$ ($0.00$), $0.311\,E_n$ ($+0.16$), and $0.237\,E_n$ ($+0.40$). Our four-level diagnostic (`Benchmark 1B`) shows that adding an uncontrolled thermal pair damping $\Gamma_{\rm mol} = 0.60\,E_n$ shifts the width peak across zero ($+0.16$, $0.544\,E_n$) and delays splitting to $+0.68$, yet still misses experiment's $0.816\,E_n$ width—directly isolating multi-boson ($N \ge 2$) bound-cluster excitations (qualitatively captured for static impurities in ideal-polaron FDA, `arXiv:2403.13582` / `arXiv:2508.06493v2`) as essential on the positive-$a$ side. At $T/T_c = 4$, $1/(k_n a) = 0$, thermally scaled Pole-SCTM ($0.455\,E_n$) and Full-Spectral CB-SCTM ($0.463\,E_n$) agree within $1.5\%$, match experiment ($0.44$–$0.46\,E_n$), and approach the exact high-$T$ two-body limit ($0.513\,E_n$, `arXiv:2508.06493v2` Eq. (D6)).
