# Revision Summary for Issue `#12908` (PC-004957)

This revision directly addresses both points in the `pc-intake:revision-1` review on issue `#12908`, adds a dedicated verification suite (Suite 8 in `verify.py`) covering every new analytical derivation and numerical check, and corrects minor typos and citation metadata identified during full source audit.

---

## Response to Reviewer Request 1 (Gribov Horizon & Control at $\Lambda \gtrsim 1$)

**Reviewer Request 1:**
> *Please either demonstrate or withdraw the statements that the all-orders growth is regulated non-perturbatively by the Faddeev-Popov Gribov horizon and that control at Lambda of order one or larger follows from it (Result 3 and scope caveat (ii)): at present no solution or bound through the horizon is given, and in the trajectory-conditioned form $H_{\mathrm{eff}} = (\sqrt{1+2\kappa F H} - 1)/(\kappa F)$ the root becomes imaginary there for superhorizon modes, which looks like a breakdown of the description unless you show otherwise.*

**Action taken: Withdrawn and replaced with an explicit demonstration of breakdown at $1 + 2\kappa F H \le 0$.**

- **Old claims withdrawn (`previous/SOLUTION.md`):**
  - Result 3 (line 41): *"is Borel non-summable and regulated non-perturbatively by the WDW Faddeev–Popov Gribov horizon $\Delta_\chi = 0$"*.
  - Claim, scope caveat (ii) (line 58): *"non-perturbative control at $\Lambda_\rho \gtrsim 1$ (far-IR modes $k \ll k_\star$) follows from the exact WDW Gribov horizon $\Delta_\chi = 0$ within the linear-perturbation truncation"*.
  - Derivation Sec. 5 (line 155): *"non-perturbative regulation by the exact WDW Faddeev–Popov turning point (Gribov horizon) $\Delta_\chi = 0$"*.
- **New claims & derivation (`SOLUTION.md`, Result 3, Claim caveat (ii), and Derivation Sec. 5.4; verified in `verify.py` Suite 8E):**
  - Explicitly proved that for superhorizon modes ($\omega^2 < 0$), the inverted-oscillator mode Hamiltonian is strictly negative,
    $$\langle\hat{H}(x)\rangle_0 = \frac{1}{2}\bigl(A(x) + C(x)\bigr) \simeq -\frac{2\nu-1}{8 c_R(\nu)}\,x^{-2\nu-1} < 0, \qquad 1 + 2\kappa F(x)\hat{H}(x) \simeq 1 - \frac{2\nu-1}{2 c_R(\nu)}\,\varepsilon_\chi e^{\Delta_\rho N}\,\hat{w}^2.$$
  - Beyond the Faddeev–Popov Gribov horizon $|w| \ge w_{\mathrm{hor}}(N) = \sqrt{\frac{2 c_R(\nu)}{(2\nu-1)\varepsilon_\chi e^{\Delta_\rho N}}}$, the radicand $1 + 2\kappa F H$ becomes negative and $\sqrt{1 + 2\kappa F H}$ in $H_{\mathrm{eff}} = (\sqrt{1+2\kappa F H} - 1)/(\kappa F)$ turns **purely imaginary** (non-Hermitian).
  - In the full second-order WDW equation, $1 + 2\kappa F H = 0$ is a classical turning point separating Lorentzian oscillatory propagation from a classically forbidden Euclidean region where: (1) expanding ($\sigma = +1$) and contracting ($\sigma = -1$) WKB branches coalesce and mix; (2) the background clock loses monotonicity ($\Delta_\chi = 0$); (3) all higher $\mathcal{O}(\kappa^n)$ terms in $H_{\mathrm{eff}}$ become $\mathcal{O}(1)$ simultaneously; and (4) $|H_{\mathrm{pert}}|/(V_0/\kappa) = |2\kappa F H| = 1$ (100% backreaction, breaking linear cosmological perturbation theory).
  - Along the leading-log characteristic flow $w(\Lambda_\rho) = w_0/\sqrt{1 - \frac{2}{3}\Lambda_\rho w_0^2}$, a typical fluctuation $w_0 = 1$ reaches $w_{\mathrm{hor}}$ at $\Lambda_\rho = \frac{3}{2}(1 - w_{\mathrm{hor}}^{-2}) = \mathcal{O}(1)$ (verified numerically in Suite 8E: $\Lambda_{\mathrm{hor}} = 1.499999, 1.499998, 1.499997$ for $\nu = 1.50, 1.60, 1.75$ at $\varepsilon_\chi = 10^{-6}$, with $\operatorname{Im} H_{\mathrm{eff}} \neq 0$ at $1.5\,w_{\mathrm{hor}}$).
  - Result 3 and scope caveat (ii) now state plainly that perturbative/asymptotic control holds strictly for $\Lambda_\rho \ll 1$ (which holds throughout inflation at CMB scales and permanently for $\epsilon_2 < 0$), while $\Lambda_\rho \gtrsim \mathcal{O}(1)$ marks the **breakdown** of the weak-coupling single-branch WKB gauge-fixed and linear-perturbation description, leaving non-perturbative evolution at $\Lambda_\rho \gtrsim 1$ open.

---

## Response to Reviewer Request 2 (Transport PDE Derivation, $\mathcal{O}(\kappa^2)$ Power Counting & General-$\nu$ Normalization)

**Reviewer Request 2:**
> *If you keep the all-orders series and its Borel non-summability, please derive the transport equation and series in the write-up, including why the omitted $\mathcal{O}(\kappa^2)$ terms in $H_{\mathrm{eff}}$ do not contribute at leading secular order, and fix its normalization for $\nu$ different from $3/2$, where the printed first-order term $3\lambda_{\mathrm{eff}}$ does not equal your own $C_{\mathrm{IR}}(\nu)$ (they differ by the factor $2^{2\nu - 1}\Gamma(\nu)^2/\pi$).*

**Action taken: Full first-principles derivation added in Sec. 5.2–5.3 of `SOLUTION.md`, normalization fixed identically for all $\nu$, exact $\mathcal{O}(\kappa^2)$ WDW reduction and power counting proved (distinguishing $\Delta_\rho = 0$ vs. $\Delta_\rho \neq 0$), and verified in Suite 8A–8D of `verify.py`.**

1. **General-$\nu$ normalization fix (`SOLUTION.md` Result 3 & Derivation Sec. 5.2; `verify.py` Suite 8B):**
   - **Old equations (`previous/SOLUTION.md`, lines 40–41, 155):**
     - Used the unnormalized comoving variable $u = \xi^{\nu-1/2}v$ (for which $\langle u^2\rangle_0 = A_\nu^2 = \frac{2^{2\nu-2}\Gamma(\nu)^2}{\pi} \neq \frac{1}{2}$ when $\nu \neq 3/2$) with $\lambda_{\mathrm{eff}}(\nu) = \frac{(2\nu-1)^2(2\nu+1)}{16\nu}$ and $\Lambda_\rho = \frac{3}{2}\lambda_{\mathrm{eff}}(\nu)\varepsilon_\chi\tau_\rho$, yielding a printed first-order term $3\lambda_{\mathrm{eff}}(\nu)\varepsilon_\chi\tau_\rho \neq C_{\mathrm{IR}}(\nu)\varepsilon_\chi\tau_\rho$ for $\nu \neq 3/2$ (missing the factor $c_R(\nu)^{-1} = \frac{2^{2\nu-1}\Gamma(\nu)^2}{\pi}$: $16.8\%$ error at $\nu = 1.60$, $52.1\%$ error at $\nu = 1.75$).
   - **New equations (`SOLUTION.md`, Result 3 & Sec. 5.2):**
     - Transformed unitarily to the canonically normalized Bunch–Davies variable $w = \sqrt{R_0(x)}\,v$ (where $R_0(x) \simeq c_R(\nu)\,x^{2\nu-1}$, $c_R(\nu) = \frac{\pi}{2^{2\nu-1}\Gamma(\nu)^2}$, and $\langle w^2\rangle_0 = \frac{1}{2}$ **identically for all $\nu$**).
     - Derived both contributions to the transport operator—the direct $-\frac{\kappa}{2}F A B\,\hat{K}_3$ term and the $+2 R_0\phi_4\,\hat{K}_3$ term generated when removing the $\mathcal{O}(\kappa)$ quartic phase $e^{i\phi_4(x) w^4}$ from $\frac{R_0}{2}\hat{p}_w^2$—obtaining:
       $$\partial_{\tau_\rho}\tilde{\Phi} + \gamma_{\mathrm{eff}}(\nu_\rho,\Delta_\rho)\,\varepsilon_\chi\left(w^3\partial_w + \frac{3}{2}w^2\right)\tilde{\Phi} = 0, \qquad \gamma_{\mathrm{eff}}(\nu,\Delta_\rho) = \frac{2^{2\nu-1}\Gamma(\nu)^2}{\pi}\frac{(2\nu-1)^2}{8}\left(1 + \frac{1}{2\nu+\Delta_\rho}\right).$$
     - At $\Delta_\rho = 0$, $\gamma_{\mathrm{eff}}(\nu, 0) = \frac{2^{2\nu-1}\Gamma(\nu)^2}{\pi}\frac{(2\nu-1)^2(2\nu+1)}{16\nu} \equiv \frac{1}{3}C_{\mathrm{IR}}(\nu)$ identically for all $\nu$, and at $\Delta_\rho \neq 0$, integrating $3\gamma_{\mathrm{eff}}(\nu,\Delta_\rho)x^{-1-\Delta_\rho}$ reproduces **both** $\frac{C_{\mathrm{IR}}(\nu)}{\Delta_\rho}$ and $C_2(\nu,\epsilon_1)$ identically.
     - With $\Lambda_\rho(N) := C_{\mathrm{IR}}(\nu_\rho)\,\varepsilon_\chi\,\tau_\rho(N) = 3\gamma_{\mathrm{eff}}(\nu_\rho,0)\,\varepsilon_\chi\,\tau_\rho(N)$, the all-orders leading-log series is
       $$\frac{\mathcal{P}_\rho^{\mathrm{LL}}}{\mathcal{P}_{\rho;0}} = \sum_{m=0}^{\infty} (2m+1)!!\,\left(\frac{\Lambda_\rho}{3}\right)^m = 1 + C_{\mathrm{IR}}(\nu_\rho)\,\varepsilon_\chi\,\tau_\rho + \frac{5}{3}\bigl[C_{\mathrm{IR}}(\nu_\rho)\,\varepsilon_\chi\,\tau_\rho\bigr]^2 + \dots,$$
       matching $C_{\mathrm{IR}}(\nu)$ at $m=1$ and $\frac{5}{3}C_{\mathrm{IR}}(\nu)^2$ at $m=2$ for all $\nu$ (verified to $\le 2.2\times 10^{-7}$ in zero-cancellation Fock-space evolution for $\nu = 1.50, 1.60, 1.75$ in Suite 8B).

2. **First-principles derivation of the series, characteristics, deficiency indices, and Borel singularity (`SOLUTION.md` Sec. 5.2; `verify.py` Suite 8D):**
   - Derived the continuity equation $\partial_{\tau_\rho}\rho + \gamma_{\mathrm{eff}}\varepsilon_\chi\partial_w(w^3\rho) = 0$, moment recursion $\mathrm{d}_{\tau_\rho}\langle w^{2k}\rangle = 2k\gamma_{\mathrm{eff}}\varepsilon_\chi\langle w^{2k+2}\rangle$, characteristic solution $w(\tau_\rho) = w_0/\sqrt{1 - \frac{2}{3}\Lambda_\rho w_0^2}$, formal Borel integral $\frac{2}{\sqrt{\pi}}\int_0^\infty \frac{t^{1/2}e^{-t}}{1 - \frac{2}{3}\Lambda_\rho t}\,\mathrm{d}t$ with positive-axis simple pole at $t_* = \frac{3}{2\Lambda_\rho}$ and lateral ambiguity $\pm i\sqrt{\frac{27\pi}{2}}\Lambda_\rho^{-3/2} e^{-3/(2\Lambda_\rho)}$, and deficiency indices $(0, 2)$ of $-i(w^3\partial_w + \frac{3}{2}w^2)$ on $L^2(\mathbb{R})$.

3. **Exact $\mathcal{O}(\kappa^2)$ WDW reduction and power counting (`SOLUTION.md` Sec. 5.3; `verify.py` Suite 8A–8C):**
   - Derived the exact $\mathcal{O}(\kappa^2)$ Hermitian reduction of $i\partial_\eta\varphi = \hat{H}\varphi + \frac{\kappa}{2}\partial_\eta(F\partial_\eta\varphi) + \kappa Q_0\varphi$:
     $$\hat{\mu}_{\mathrm{FP}}^{1/2} = 1 + \frac{\kappa}{2}F\hat{H} + \kappa^2\left(-\frac{3}{8}F^2\hat{H}^2 + \frac{1}{2}FQ_0\right) + \mathcal{O}(\kappa^3),$$
     $$\hat{H}_{\mathrm{eff}} = \hat{H} - \frac{\kappa}{2}F\hat{H}^2 + \kappa Q_0 + \kappa^2\left[\frac{1}{2}F^2\hat{H}^3 - F Q_0\hat{H} - \frac{1}{4}\bigl(F(F\hat{H})'\bigr)' - \frac{i}{8}F^2[\hat{H},\hat{H}']\right] + \mathcal{O}(\kappa^3),$$
     verified to machine-precision Hermiticity (`0.00e+00`) and $\mathcal{O}(\kappa^3)$ WDW residual (Suite 8A).
   - Proved exact Bunch–Davies-frame power counting for all $\mathcal{O}(\kappa^2)$ terms:
     - All non-algebraic $\mathcal{O}(\kappa^2)$ terms ($-F Q_0\hat{H}$, $-\frac{1}{4}(F(F\hat{H})')'$, $-\frac{i}{8}F^2[\hat{H},\hat{H}']$) are power-suppressed by $x^{4\nu}$ ($\mathcal{O}(x^{2\nu-1-2\Delta_\rho}) \to 0$ as $x \to 0^+$, verified in Suite 8A).
     - For $+\frac{1}{2}\kappa^2 F^2\hat{H}^3$ (and higher $c_n\kappa^n F^n\hat{H}^{n+1}$ terms):
       - **At $\Delta_\rho = 0$** (de Sitter, tensor modes at constant $\epsilon_1$, and exact power-law inflation $\epsilon_2 = 0$ for any $\nu = \frac{3}{2} + \frac{\epsilon_1}{1-\epsilon_1}$): contributes **zero** leading-log $\ln^2(1/\xi)$ term and only an NLL single logarithm $c_{H^3}(\nu)\ln(1/\xi)$ with $c_{H^3}(\nu) = \frac{45(2\nu-1)^3(2\nu+1)}{256\nu c_R(\nu)^2}$ ($= \frac{15}{4}$ at $\nu=3/2$), strictly suppressed by $\mathcal{O}(1/N) = \mathcal{O}(\varepsilon_\chi)$ at fixed $\Lambda_\rho$ (verified in Suite 8B to $\le 4\times 10^{-7}$ for $\nu = 1.50, 1.60, 1.75$).
       - **At finite $\Delta_\rho = \epsilon_2 \neq 0$**: contributes at the **same** IR power $\xi^{-2\Delta_\rho}$ as the second iterate of the $\mathcal{O}(\kappa)$ transport term, suppressed by $\mathcal{O}(\Delta_\rho) = \mathcal{O}(\epsilon_2)$ rather than a power of $\xi$ (verified at $x = 10^{-15}$ for $\Delta_\rho \in \{0.05, 0.10, 0.20\}$ in Suite 8C). Accordingly, the single-vertex transport series is explicitly qualified as exact at leading-log order ($\Delta_\rho = 0$) and at leading-$1/\Delta_\rho$ order ($|\Delta_\rho| \ll 1$), receiving $\mathcal{O}(\Delta_\rho^{n-1})$ corrections at finite $\Delta_\rho$.

---

## Additional Audit Fixes

- **WDW coordinate-expansion typo (`SOLUTION.md` Sec. 1):** Corrected the sign and denominator factor in $i\partial_1(M_0^{1/2}\psi) = \hat{\mathcal{H}}_1(M_0^{1/2}\psi) - \frac{\kappa}{2 M_0^{1/2}}\partial_A(\sqrt{|\tilde{G}|}\tilde{G}^{AB}\partial_B\psi)$ (previously printed with `+` and an extraneous $v^1$ in the denominator, while the downstream $\hat{H}_{\mathrm{eff}}^{(\chi)}$ was already correct).
- **Exact source titles & equation numbers (`SOLUTION.md` Sec. 6, Sources, Comparison; `verify.py` Suite 7A):**
  - Corrected titles verified directly from arXiv LaTeX sources: `2205.09147` (*Beyond semiclassical time*), `2302.07903` (*Beyond semiclassical time: dynamics in quantum cosmology*), and `2302.07001` (*Quantum-gravitational corrections to the power spectrum for a closed universe*).
  - Corrected equation numbers that had previously cited `.tex` line numbers: Thavanesan, Werth & Handley (`2009.05573`) Eq. (11) (was Eq. (188)); Kiefer & Vardanyan (`2111.07835`) Eq. (15) and Eq. (16) (were Eq. (181) and Eq. (191)).
  - Updated the earlier-submission note in `Comparison with known results` to reference issue `#12908`.
