# Changes Addressing Reviewers' Requests on Issue #13077 (`pc-intake:revision-1`)

Both reviewer requests on Physics Commons issue `#13077` (PC-008185 / PC-8185) have been fully addressed analytically and numerically across `SOLUTION.md` and `verify.py`.

---

## Request 1: Correct Proposition 1.4(3), Eq. (13), and Result item 1(v) (large-$\Omega$ asymptotics of MMVH Eq. 51)

> **Reviewer comment:** *"1. Please correct Proposition 1.4(3), Eq. (13) of SOLUTION.md (and result (v)): at large Ω the factor e^{-βħx/2} in Eq. (12) cannot be neglected, and direct integration gives a local exponent that falls well below 4/3 (below 1 by Ω ≈ 10^5 cm^-1). State it as an intermediate-range approximation with its validity range, or derive the true asymptotic form."*

### What was corrected
We derived **both** the exact true large-$\Omega$ asymptotic form (retaining $e^{-\beta\hbar x/2}$ identically) **and** explicitly stated the previous $\Omega^{4/3}$ law as an intermediate-range approximation with its exact parametric and numerical validity ranges:

1. **Exact saddle-point equations retaining $e^{-\alpha x}$ ($\alpha \equiv \beta\hbar/2 = \hbar/(2k_B T)$, $\Lambda \equiv \alpha^3\sigma^2 c(\Omega_R^{\exp})$) — new Eqs. (13a)–(13b):**
   - Positive branch $x_+ = u_+/\alpha > 0$: $\frac{u_+^3 e^{u_+}}{1 + u_+} = \Lambda$, giving $H(x_+) = \frac{u_+^2}{2(\alpha\sigma)^2}\frac{3+u_+}{1+u_+}$ and $H''(x_+) = \frac{1}{\sigma^2}\frac{3+3u_++u_+^2}{1+u_+}$.
   - Negative branch $x_- = -u_-/\alpha < 0$ ($u_- \in (0, 1)$): $\frac{u_-^3 e^{-u_-}}{1 - u_-} = \Lambda$. Because $H(x_-) - H(x_+) = 2\alpha c + \mathcal{O}(\alpha c u_+^2)$ at small $\Lambda$ and grows as $\mathcal{O}(\Omega^2)$ vs. $\mathcal{O}((\ln\Omega)^2)$ at large $\Lambda$, the $x < 0$ branch is exponentially suppressed above $\Omega_{\mathrm{asym}} \equiv (2\alpha c_0)^{-1/2} = \sqrt{k_B T / (\hbar c_0)} = 675.3\text{ cm}^{-1}$ (for PTA).
2. **True large-$\Omega$ asymptotic form — new Eqs. (13c)–(13e):**
   - Asymptotically exact single-branch Laplace form (relative error $+\frac{(\alpha\sigma)^2}{12 u_+} + \mathcal{O}((\alpha\sigma)^2/u_+^2) \to 0$ as $\Omega_R^{\exp} \to \infty$):
     $$\frac{k}{k_0}(\Omega_R^{\exp}) = \sqrt{\frac{1 + u_+}{3 + 3u_+ + u_+^2}}\,\exp\!\left[-\frac{u_+^2}{2(\alpha\sigma)^2}\frac{3 + u_+}{1 + u_+}\right]\left[1 + \frac{(\alpha\sigma)^2}{12 u_+} + \mathcal{O}\!\left(\frac{(\alpha\sigma)^2}{u_+^2}\right)\right].$$
   - Closed-form log-normal asymptotic expansion in $L \equiv \ln\Lambda = 2\ln\Omega_R^{\exp} + \ln(\alpha^3\sigma^2 c_0)$ ($u_+ = L - 2\ln L + \frac{4\ln L + 1}{L} + \mathcal{O}((\ln L)^2/L^2)$):
     $$-\ln\!\left(\frac{k}{k_0}(\Omega_R^{\exp})\right) = \frac{1}{2(\alpha\sigma)^2}\left[L^2 - 4L\ln L + 2L + 4(\ln L)^2 + 4\ln L + \mathcal{O}\!\left(\frac{(\ln L)^2}{L}\right)\right] + \frac{1}{2}\ln L \sim \frac{2}{(\alpha\sigma)^2}\left(\ln\Omega_R^{\exp}\right)^2.$$
   - Envelope-theorem local logarithmic exponent:
     $$p_{\mathrm{loc}}(\Omega_R^{\exp}) \equiv \frac{d\ln(-\ln(k/k_0))}{d\ln\Omega_R^{\exp}} = \frac{4}{3 + u_+(\Omega_R^{\exp})} + \mathcal{O}\!\left(\frac{(\alpha\sigma)^2}{u_+^2}\right) \sim \frac{2}{\ln\Omega_R^{\exp}} \to 0.$$
3. **Explicit intermediate-range validity bounds for the $\Omega^{4/3}$ approximation:**
   - Valid only because $\alpha\sigma = \hbar\sigma/(2k_B T) = 0.03996 \ll 1$ for Thomas (2020) PTA parameters ($\omega_0 = 860\text{ cm}^{-1}$, $T = 298.15\text{ K}$, $\sigma = 39/(2\sqrt{2\ln 2}) = 16.56\text{ cm}^{-1}$), separating $\Omega_{\mathrm{sad}} = \sqrt{\sigma/c_0} = 190.9\text{ cm}^{-1}$ from $\Omega_{\mathrm{asym}} = 675.3\text{ cm}^{-1}$ and $\Omega_{\mathrm{log}} = (\alpha^3\sigma^2 c_0)^{-1/2} = 2.39 \times 10^4\text{ cm}^{-1}$.
   - *Value accuracy on $k/k_0$:* requires $\sigma \ll c \ll k_B T/\hbar$; stays within $4.6\%$ on $[150, 600]\text{ cm}^{-1}$, already failing by $35\%$ at $\Omega = 1000\text{ cm}^{-1}$ as the $x < 0$ branch vanishes.
   - *Log-rate accuracy on $-\ln(k/k_0)$:* within $5\%$ on $[150, 1200]\text{ cm}^{-1}$ ($10.6\%$ at $2000\text{ cm}^{-1}$; off by $218\%$ at $10^5\text{ cm}^{-1}$, $118\times$ at $10^7\text{ cm}^{-1}$, and $1250\times$ at $10^8\text{ cm}^{-1}$).
4. **Direct numerical verification across $\Omega \in [10^1, 10^8]\text{ cm}^{-1}$ in `verify.py` Suite 2D (log-shifted quadrature without underflow or artificial $10\sigma$ truncation):**
   - Strictly monotonic $p_{\mathrm{loc}}(\Omega)$ crosses $4/3$ at $\Omega = 592.4\text{ cm}^{-1}$ (remaining within $10\%$ of $4/3$, i.e. $[1.200, 1.467]$, on $[105.1, 4191.6]\text{ cm}^{-1}$) and crosses $1$ at $\Omega = 27{,}685.4\text{ cm}^{-1}$.
   - Selected verified points:
     - $\Omega = 10\text{ cm}^{-1}$: $p_{\mathrm{loc}} = 1.69906$, $-\ln(k/k_0) = 0.014$.
     - $\Omega = 55\text{ cm}^{-1}$: $p_{\mathrm{loc}} = 1.53395$, $-\ln(k/k_0) = 0.223$.
     - $\Omega = 400\text{ cm}^{-1}$: $p_{\mathrm{loc}} = 1.36371$, $-\ln(k/k_0) = 3.886$.
     - $\Omega = 3 \times 10^4\text{ cm}^{-1}$: $p_{\mathrm{loc}} = 0.98854$ vs. $4/(3+u_+) = 0.98938$ (`Lap2_err = 2.69e-5`).
     - $\Omega = 10^5\text{ cm}^{-1}$: $p_{\mathrm{loc}} = 0.80850$ vs. $4/(3+u_+) = 0.80875$ (`Lap2_err = 1.46e-5`).
     - $\Omega = 10^6\text{ cm}^{-1}$: $p_{\mathrm{loc}} = 0.52569$ vs. $4/(3+u_+) = 0.52573$ (`Lap2_err = 1.59e-5`).
     - $\Omega = 10^7\text{ cm}^{-1}$: $p_{\mathrm{loc}} = 0.36279$ vs. $4/(3+u_+) = 0.36280$ (`Lap2_err = 1.15e-5`).
     - $\Omega = 10^8\text{ cm}^{-1}$: $p_{\mathrm{loc}} = 0.26990$ vs. $4/(3+u_+) = 0.26991$ (`Lap2_err = 8.67e-6`).
   - Verified the subleading Laplace term $+(\alpha\sigma)^2/(12 u_+)$ at $\Omega = 10^{10}\text{ cm}^{-1}$ ($u_+ = 19.95$: observed $+5.672\times 10^{-6}$ vs. $+6.670\times 10^{-6}$, ratio $0.850$) and the closed-form Lambert-$W$ iterate $u_1$ at $\Omega = 10^7\text{ cm}^{-1}$ (relative error $1.56\times 10^{-3}$).
   - Updated Result item 1(v), Proposition 1.4(3), `Comparison with known results`, and Suite 5's `S43` label (`Interm exp(-a*Om^4/3)`).

---

## Request 2: Narrow Theorem 2.1 and the "neither theory" headline; correct correlated dipoles and aligned 3D $r^{-3}$ scaling; credit Ying et al. Sec. 5

> **Reviewer comment:** *"2. Please narrow Theorem 2.1 and the 'neither theory' headline: E[f_bright]=1/N needs couplings C_j independent of the dipole orientations (C_j = d_j·a, u_j = d_j·e gives a mean of about 1/3 at large N), and aligned 3D r^-3 couplings give N_eff growing like ln^2 N, not O(1). Please also credit that the large-N and isotropic-disorder dilution is already stated in Sec. 5 of Ying et al.'s Annual Review article."*

### What was corrected
1. **Narrowed `# Title`, `## Result`, and `## Which open part` (removed the overbroad "neither theory" / "no-go for both" headline):**
   - Replaced the previous title and opening claim ("no-go theorems for both competing collective microscopic rate theories" / "neither proposed collective microscopic theory...") with a sharp distinction:
     - **Mondal et al. (2026) condensation theory:** unconditional mathematical no-go theorem on its own Tavis–Cummings Hamiltonian Eq. (1).
     - **Vega–Ying–Huo (2025) / Ying et al. (2026) FGR rate theory:** exact Sherman–Morrison bright–dark decomposition and **hypothesis-dependent dilution classification** (not an unconditional no-go), plus exact $f_{\mathrm{bright}} = 1$ lineshape-dependent asymptotics and two-point lower bound.
2. **Explicit independence hypothesis for $\mathbb{E}[f_{\mathrm{bright}}] = 1/N$ and full analysis of the correlated counterexample $C_j = \mathbf{d}_j\cdot\mathbf{a}$, $u_j = \mathbf{d}_j\cdot\mathbf{e}$ — Theorem 2.1(1)–(2), Eqs. (17a)–(17d):**
   - Theorem 2.1(1) now states explicitly that $\mathbb{E}[f_{\mathrm{bright}}] = 1/N$ holds when the coupling vector $\mathbf{c} \ne 0$ is **statistically independent** of the exchangeable, sign-symmetric dipole-projection vector $\mathbf{u}$.
   - Theorem 2.1(2) proves that independence is **necessary**: for i.i.d. isotropic dipoles $\mathbf{d}_j \sim \mathrm{Unif}(S^2)$ with spatially uniform orientation-correlated couplings $C_j = \mathbf{d}_j\cdot\mathbf{a}$ and $u_j = \mathbf{d}_j\cdot\mathbf{e}$ ($\mathbf{a}\cdot\mathbf{e} = \cos\theta$), $f_{\mathrm{bright}} \xrightarrow{\text{a.s.}} \cos^2\theta$ with exact finite-$N$ expansion
     $$\mathbb{E}[f_{\mathrm{bright}} \mid \theta] = \cos^2\theta + \frac{3\sin^2\theta\,(1 - 2\cos^2\theta)}{5N} + \mathcal{O}(N^{-2}),$$
     and averaging over an isotropic reactant orientation $\mathbf{a} \sim \mathrm{Unif}(S^2)$ gives
     $$\mathbb{E}_{\mathbf{a},\{\mathbf{d}_j\}}[f_{\mathrm{bright}}] = \frac{1}{3} + \frac{6}{25 N} + \mathcal{O}(N^{-2}) \xrightarrow{N\to\infty} \frac{1}{3} = \Theta(1).$$
   - Verified in `verify.py` Suite 3C across $\theta \in \{0^\circ, 30^\circ, 45^\circ, 60^\circ, 90^\circ\}$ at $N = 50$ ($50{,}000$ trials each) and for random $\mathbf{a} \sim \mathrm{Unif}(S^2)$ at $N \in \{20, 50, 100, 200\}$ ($30{,}000$ trials with exact control variate $\cos^2\theta$: $0.34693, 0.33802, 0.33570, 0.33460$ vs. $\frac{1}{3} + \frac{6}{25N} = 0.34533, 0.33813, 0.33573, 0.33453$).
3. **Corrected aligned 3D $r^{-3}$ coupling scaling ($N_{\mathrm{eff}} = \Theta(\ln^2 N)$, not $\mathcal{O}(1)$) — Theorem 2.1(3), Eq. (17e):**
   - Removed the incorrect $\mathcal{O}(1)$ claim for 3D $r^{-3}$ couplings.
   - Proved that for aligned positive 3D $r^{-3}$ couplings, $S_1(N) = \sum r_j^{-3} = \frac{4\pi\rho}{3}\ln N + \mathcal{O}(1)$ while $S_2(N) = \sum r_j^{-6} = \Theta(1)$, yielding
     $$N_{\mathrm{eff}}(N) = \frac{S_1(N)^2}{S_2(N)} \sim \frac{(4\pi/3)^2}{Z_3(6)}\,\ln^2 N \approx 2.0883\,\ln^2 N \quad (\text{on } \mathbb{Z}^3\setminus\{0\}), \qquad N_{\mathrm{eff}}^{\mathrm{cont}}(N) \sim \frac{4\pi\rho a^3}{3}\,\ln^2 N,$$
     and $f_{\mathrm{bright}} = N_{\mathrm{eff}}/N = \Theta\!\left(\frac{\ln^2 N}{N}\right) \to 0$.
   - Contrasted explicitly against: (i) local / short-range $\alpha > 3$ ($r^{-6}$ gives $N_{\mathrm{eff}} \to 11.382 = \Theta(1)$, $f_{\mathrm{bright}} = \Theta(1/N)$); (ii) physical signed traceless 3D dipole–dipole couplings $(3\cos^2\theta_j - 1)/r_j^3$ and vector dipole tensor $\mathbf{v}_j = (3\hat{\mathbf{r}}_j\hat{\mathbf{r}}_j^T - I)\mathbf{p}_0/r_j^3$ in a Fabry–Pérot slab ($N_{\mathrm{eff}} = 0$ on spherical shells; finite Lorentz-cavity slab limit $\sum v_x \to 4\pi/3$, coherent-mean ratio $(\sum v_x)^2/\sum\|\mathbf{v}_j\|^2 \to (4\pi/3)^2/(2 Z_3(6)) = 1.0442$ and direct correlated-dipole Monte Carlo $\mathbb{E}[N f_{\mathrm{bright}}] = 1.191 \pm 0.079 \implies \mathbb{E}[f_{\mathrm{bright}}] = \mathcal{O}(1/N)$); and (iii) general aligned $r^{-\alpha}$ in $d$ dimensions ($f_{\mathrm{bright}} = \Theta(1)$ for $0 \le \alpha < d/2$).
   - Verified numerically in `verify.py` Suite 3D on $\mathbb{Z}^3\setminus\{0\}$ up to $R = 60$ ($N = 904{,}088$, with spherical-truncation Epstein zeta $Z_3(6) = 8.401924$ matching the exact value $8.40192397...$): $N_{\mathrm{eff}}(r^{-3})$ rises from $68.69$ ($N=514$) to $363.58$ ($N=904{,}088$), with linear fit $\frac{d\sqrt{N_{\mathrm{eff}}}}{d\ln N} = 1.44496$ matching the exact analytical slope $(4\pi/3)/\sqrt{Z_3(6)} = 1.44510$ to $0.01\%$.
4. **Explicit attribution to Ying et al. (*Annu. Rev. Phys. Chem.* 77, 201–224, 2026), Section 5:**
   - Downloaded and read `arpc2.pdf` directly, confirming that Ying et al. explicitly state large-$N$ dilution and isotropic orientational/coupling disorder dilution in Sec. 5 (p. 214, citing Refs. 47, 118, 123, 124) and Sec. 5.4 (p. 218, citing Fig. 5 of Vega, Ying & Huo 2025).
   - Added explicit credit to Ying et al. (2026) Sec. 5 in `## Result`, `## Derivation` (opening of Section 2), and `## Comparison with known results`, clearly separating those prior qualitative/numerical dilution statements from our newly proved exact Sherman–Morrison partition, independence vs. orientation-correlated dichotomy, $\Theta(\ln^2 N)$ aligned 3D $r^{-3}$ scaling, and $f_{\mathrm{bright}} = 1$ lineshape asymptotics.

---

## Additional Referee-Hardening Corrections

During independent adversarial verification of the revision, five additional technical/hygiene defects inherited from the earlier draft were identified and fixed across `SOLUTION.md` and `verify.py`:
1. **Theorem 2.2 Eqs. (19)–(20) ($\mathcal{O}(\Omega_R^{-4})$ coefficient of $J_{\mathrm{bright}}$ and $I_G$):** The previous draft omitted the $\mathcal{O}(\Omega_R^{-2})$ denominator cross-terms, giving $\gamma_m(4x^2 + \kappa^2)/\Omega_R^4$ (which had the wrong sign $-\gamma_m\kappa^2$ at $x=0$, contradicting Eq. 18, and missed $+8\kappa x^2$). Corrected via the RWA susceptibility expansion to $[4(\gamma_m + 2\kappa)x^2 - \gamma_m\kappa^2]/\Omega_R^4$ and $\Omega_\times = \sqrt{[4(\gamma_m+2\kappa)\sigma_0^2 - \gamma_m\kappa^2]/\kappa}$, verified directly in `verify.py` Suite 4A (including explicit RWA $c_4$ assertions at $x = 0$ and $\gamma_m = 10, \kappa = 28$).
2. **Theorem 1.1 edge case ($g_n = 0$) & Theorem 1.3(2) chemical-potential domain:** Separated uncoupled emitters $n \notin S = \{n : g_n \ne 0\}$ in Theorem 1.1 so the secular equation holds without division by zero when an uncoupled emitter lies below $E_1^{\mathrm{coup}}$; fixed $\mu < \hbar E_1$ to the true Eastham–Littlewood grand-canonical stability boundary $\mu < \hbar\omega_c$ in Theorem 1.3(2) (since $\hbar E_1 < \mu_{\mathrm{crit}} < \hbar\omega_c$).
3. **3D Epstein zeta $Z_3(6)$ spherical tail & slab MC verification (`verify.py` Suite 3D):** Fixed `Z3_6` to sum over the sphere $r \le L_{\max}$ matching its spherical continuum tail $4\pi/(3L_{\max}^3)$ ($8.401924$ vs. exact $8.40192397...$, replacing the mismatched cube+sphere sum `8.401932`), relabeled the slab coherent-mean ratio clearly, and added direct slab correlated-dipole Monte Carlo confirming $\mathbb{E}[N f_{\mathrm{bright}}] = 1.191 \pm 0.079 \implies \mathbb{E}[f_{\mathrm{bright}}] = \mathcal{O}(1/N)$.
4. **Source provenance & unverified benchmark hygiene:** Removed the inferred `110.2 cm^-1` benchmark for Gu et al. (*RSC Advances* 2026) from Suite 5B and `SOLUTION.md` (keeping strictly what is verified in its opened OpenAlex abstract—$5.1$-fold $\Delta\mathrm{FSR}$ vs. $\sim 4.25$-fold $\Delta f$ suppression and $\Delta T = 1\text{ K}$ sensitivity—and retaining opened Thomas et al. 2016 as the out-of-sample check); aligned Section 2 equation citations with opened `arpc2.pdf` Sec. 5.
5. **Prose–code alignment, precision & detuning-jitter propagation:** Printed unthresholded Eq. (46) linear RMSEs (`0.0453` best, `0.0496` Fig. 2) directly in Suite 2C, aligned threshold-detection bounds with Suite 6A ($\Omega_{\min} = 25\text{ cm}^{-1}$), removed misused occurrences of "exact" on asymptotic expansions and empirical minimax bounds, and added Suite 6D propagating Gaussian cavity-detuning jitter $\delta \sim \mathcal{N}(0, \sigma_\delta^2)$ into both the spurious apparent dark-state floor $c_0^{\mathrm{app}}$ and the heteroscedastic $5\sigma$ `VG vs CT` $\Omega_{\max}$ bound ($\sigma_\delta \le 5\text{ cm}^{-1} \implies \Omega_{\max} = 123\text{–}124\text{ cm}^{-1}, c_0^{\mathrm{app}} \le 0.0012$; $\sigma_\delta = 20\text{ cm}^{-1} \implies \Omega_{\max} = 156\text{ cm}^{-1}, c_0^{\mathrm{app}} = 0.0171$).

---

## Verification Summary

Running `python3 -W error /workspace/submission/PC-008185/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, no network calls, deterministic seeds, warnings promoted to errors) passes all 6 verification suites with exit code `0`.
