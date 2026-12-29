# Changes in Response to Reviewer Feedback on Issue `#11516` (PC-000167)

We thank the reviewers for their careful, technically sharp review of `#11516`. Every point raised by the reviewers was reproduced exactly against our previous code and has been addressed in full in the revised `SOLUTION.md` and `verify.py`.

---

## Response to Reviewer Request 1
> *Please withdraw or narrow the statements that N_LSZ is vacuum-annihilating and removes the O(V) vacuum term, including the transfer to 3+1D QCD: E O - [H,O] cancels only components of O|0> at excitation energy exactly E, while multi-particle states of the same momentum survive (with your functions at P=1, m/mS=0.177, a=1, the value of <0|A^dag A|0> before dividing by Z still grows linearly, 0.111 to 0.189 for N=6 to 16; at fixed L=8 and P=0.8 the normalised value rises from 0.0045 at a=1 to 0.021 at a=0.44), and the two-mode free-field check in Module 5 contains no such states.*

### What we withdrew / narrowed
1. **Terminology and claims withdrawn throughout `SOLUTION.md` and `verify.py`:** Removed all statements calling $\mathcal{N}_{\text{LSZ}}$ "vacuum-annihilating" or claiming that $E\mathcal{O} - [\mathbb{H},\mathcal{O}]$ removes the $\mathcal{O}(V)$ (or $\mathcal{O}(V_3)$) vacuum term in interacting 1+1D $\mathrm{QED}_2$ or 3+1D QCD.
2. **Exact spectral scope stated explicitly (Theorem 4, Step 4.1):** Reframed $\mathcal{N}_{\text{LSZ}}(+P)$ precisely as a **single-meson pole-cancelling directional operator**. Its exact vacuum spectral sum
   $$\langle 0 | \mathcal{A}^\dagger(\mathbf{p})\mathcal{A}(\mathbf{p}) | 0 \rangle = \sum_{n \neq 0} (E - \Delta E_n)^2 |\langle n | \mathcal{O}(\mathbf{p}) | 0 \rangle|^2$$
   cancels **only** components at excitation energy $\Delta E_n = E$, while all multi-particle states of the *same* momentum $-\mathbf{p}$ with $\Delta E_n > E$ (plus open-boundary standing-wave momentum spread in OBC) survive with extensive $\mathcal{O}(V)$ unnormalized norm and quadratic high-energy amplification $(E - \Delta E_n)^2$.
3. **Explicit reproduction and reporting of volume and continuum scaling in `verify.py` and `SOLUTION.md`:**
   - **OBC volume scaling ($P=1.0, m/m_S = 0.177, a=1.0$, Module 4b-i):** Explicitly computed and reported $\langle 0 | \mathcal{A}^\dagger \mathcal{A} | 0 \rangle$ before dividing by $Z$ for $N = 6, 8, 10, 12, 14, 16$: grows linearly from **`0.110958`** to **`0.188907`** (`0.00780*N + 0.06398`, $R^2 = 0.999979$), reproducing the reviewer's `0.111` to `0.189` exactly.
   - **Exact PBC isolation (Module 4b-ii):** Added an exact translation-invariant periodic-boundary Kogut–Susskind $\mathrm{QED}_2$ engine (`build_pbc_schwinger`) where $|\langle 1(-P) | \mathcal{A} | 0 \rangle| \le 1.7 \times 10^{-13}$ vanishes to machine precision, confirming that even with zero open-boundary effects, multi-particle states of the exact same momentum still produce linear $\mathcal{O}(L)$ growth of $\langle 0 | \mathcal{A}^\dagger \mathcal{A} | 0 \rangle$ (`0.013721 -> 0.025937` for $N=6..14$ at $P=0, a=1$) and rising normalized VEV at fine spacing (`0.000608` at $a=0.80 \to 0.001980$ at $a=0.571$ at fixed $L=8, P=2\pi/8$).
   - **OBC fixed-volume continuum scaling ($L=8.0, P=0.8, m/m_S = 0.177$, Module 2d):** Extended from $N=8..12$ to **$N = 8, 10, 12, 14, 16, 18$** ($a = 1.000 \to 0.444$), explicitly displaying the monotonic rise of normalized $\langle 0 | \mathcal{N}_{\text{LSZ}} | 0 \rangle$ from **`0.00449`** ($a=1.0$) to **`0.02051`** ($a=0.444$)—reproducing the reviewer's `0.0045` to `0.021`—and the corresponding reduction of apples-to-apples VEV-to-signal suppression from `289.4x` to `50.9x`.
4. **Revised 3+1D QCD analysis and Module 5:**
   - Withdrew the claim that $\mathcal{A}_\pi(\mathbf{p}) = E_{\mathbf{p}} A_a^0(\mathbf{p}) - [\mathbb{H}_{\text{QCD}}, A_a^0(\mathbf{p})]$ removes the $\mathcal{O}(V_3)$ vacuum divergence in interacting 3+1D QCD.
   - Derived the Källén–Lehmann continuum scaling (Step 4.3): for a pointlike local current $A_a^0$, surviving $3\pi$ and $q\bar{q}$ continuum states scale as $\langle 0 | \mathcal{A}_\pi^\dagger \mathcal{A}_\pi | 0 \rangle \sim V_3(\mathbf{p}^2 + c m_q^2)\Lambda^3$ (both $\mathcal{O}(V_3)$ and cubically UV divergent as $\Lambda \sim 1/a \to \infty$), proving that continuum 4D QCD requires spatial UV smearing and/or Haag–Ruelle smooth time-smearing.
   - Explicitly labeled Module 5a as a **free 2-mode single-pion truncation** containing no multi-pion/continuum states, and added **Module 5b** incorporating a coupled multi-pion/continuum channel ($M_c \in \{3m_\pi, 1.0, 2.0, 5.0\}\text{ GeV}$), explicitly verifying that $|\langle 1_\pi(-\mathbf{p}) | \mathcal{A}_\pi | 0 \rangle| = 0$ while the continuum channel survives with exact $\mathcal{O}(V_3)$ unnormalized VEV growing quadratically with $E_c - E_{\mathbf{p}}$, and showing its exponential suppression under a Haag–Ruelle Gaussian time filter.

---

## Response to Reviewer Request 2
> *Please correct the headline suppression factors, which divide the unnormalised |O5(P)|^2 vacuum value by an LSZ value already divided by Z (normalising each by its own one-meson signal gives about 110, 250 and 2,100 at N=10 instead of 587, 1,371 and 11,734), and drop the unit-occupancy result as evidence or redo it with an independently built meson state, because for the state A^dag|0>/sqrt(Z) a value of at least 1 follows from the Cauchy-Schwarz inequality.*

### Old vs. new headline suppression factors (apples-to-apples dimensionless $\mathrm{VEV}/\text{signal}$ ratios)
Every unnormalized-vs.-normalized suppression ratio was removed from `SOLUTION.md` and `verify.py` and replaced with the dimensionless ratio $(\mathrm{VEV}/\text{1-meson connected signal})_{\text{GZ}} / (\mathrm{VEV}/\text{1-meson connected signal})_{\text{LSZ}}$:

| Benchmark | Old erroneous ratio ($\mathrm{VEV}_{\text{GZ}} / \mathrm{normVEV}_{\text{LSZ}}$) | Corrected apples-to-apples ratio (on old state) | Corrected apples-to-apples ratio (on **independent** meson state) |
|---|---:|---:|---:|
| OBC $N=10, P=1.0, m/m_S = 0.000$ | `587x` | `112.9x` | **`109.3x`** (OBC E-field) / **`140.7x`** (PBC exact $|1(P)\rangle$) |
| OBC $N=10, P=1.0, m/m_S = 0.177$ | `1,371x` | `257.0x` | **`254.8x`** (OBC E-field) / **`1,330.4x`** (PBC exact $|1(P)\rangle$) |
| OBC $N=10, P=1.0, m/m_S = 0.806$ | `11,734x` | `2,099.2x` | **`2,096.3x`** (OBC E-field) / **`1,383.7x`** (PBC exact $|1(P)\rangle$) |
| OBC $N=14, P=0.45, m/m_S = 0.806$ (wavepacket benchmark) | `5,300x` | `784.6x` | **`802.1x`** (OBC E-field; `104.9x–802.1x` across all 4 masses) |

### Independent meson-state unit-occupancy validation (eliminating Cauchy–Schwarz bias)
We dropped $\mathcal{A}^\dagger|0\rangle/\sqrt{Z}$ as evidence for unit occupancy (explicitly noting its trivial Cauchy–Schwarz lower bound $\ge 1$ in Step 4.1) and re-ran the test on **two genuinely independent meson-state constructions**:
1. **OBC independent electric-field meson states** (`build_independent_Efield_meson_states`, Module 4c-i), built solely from the diagonal electric-field operator $L_n$ ($\propto \phi(x)$ in bosonization) with zero reference to $\mathcal{O}_5$ or $\mathcal{A}$: at $N=10, P=1.0$, $\langle \eta_{\text{ind}}(+P) | \mathcal{N}_{\text{LSZ}}(+P) | \eta_{\text{ind}}(+P) \rangle = \{0.99099, 0.99905, 1.00739\}$ across $m/m_S \in \{0.0, 0.177, 0.806\}$ (with two values strictly below $1$, proving absence of Cauchy–Schwarz bias), and directional ratio `69.4x–95.7x` (vs. `2.18x–3.09x` for $|\mathcal{O}_5|^2$).
2. **Exact PBC simultaneous Hamiltonian + momentum eigenstates** $|1(\pm P)\rangle$ of $(\mathbb{H}, T^2)$ (`extract_pbc_momentum_eigenstates`, Module 4c-ii, zero operator ansatz): at $N=10, P=2\pi/10$, $\langle 1(+P) | \mathcal{N}_{\text{LSZ}}(+P) | 1(+P) \rangle = \{0.98769, 1.00879, 1.00045\}$ (again $< 1$ at $m=0$, and `0.99428 < 1` at $N=14, L=8$), with directional ratio `46.3x–54.0x` (vs. `1.74x–2.03x` for $|\mathcal{O}_5|^2$).

---

## Response to Reviewer Request 3
> *Please either prove or label as numerical the QED2 part of Theorem 1: positivity of the ground state with the anomaly term is only checked numerically, and for m/mS below about 0.082 the sign of the pole numerator also rests on truncated-basis numerics and a leading-order estimate, so it is not yet an analytic result for every light mass.*

### Complete, unconditional analytic proof added for both previously unproved parts of $\mathrm{QED}_2$ Theorem 1
Rather than weakening Theorem 1 to numerical, we discovered and proved a complete, elementary, zero-numerics analytic proof covering **both** gaps for every $m/m_S \in (0, 1)$ (Derivation Sec. 1, Steps 1.1 and 1.3):

1. **Analytic proof of ground-state strict positivity, uniqueness, and even parity WITH the anomaly term ($\kappa_{\text{anom}} = 1$):**
   Using the exact identity $(\int_0^1 \phi)^2 = \int_0^1 \phi^2 - \frac{1}{2}\int_0^1\!\int_0^1 (\phi(x)-\phi(y))^2\,dx\,dy$, the quadratic form $Q_\kappa(\phi)$ rewrites identically as
   $$Q_\kappa(\phi) = \int_0^1 \left(\kappa_{\text{anom}} + \frac{\alpha}{x(1-x)}\right)\phi(x)^2\,dx + \frac{1}{2}\int_0^1\!\!\int_0^1 (\phi(x) - \phi(y))^2 \left(\frac{1}{(x-y)^2} - \kappa_{\text{anom}}\right) dx\,dy.$$
   Because $|x - y| < 1$ on $(0,1)^2$, the jump kernel $J_\kappa(x,y) = (x-y)^{-2} - \kappa_{\text{anom}}$ is **strictly positive everywhere on $(0,1)^2 \setminus \{x=y\}$** for every $\kappa_{\text{anom}} \in [0, 1]$ (with $\mathrm{QED}_2$ sitting at $\kappa_{\text{anom}} = 1$). By the first Beurling–Deny criterion and irreducibility (Reed–Simon Vol. IV, Thm. XIII.44), the ground state $\phi_0$ is simple (unique), even, and strictly positive on $(0,1)$ for all $\alpha > 0$ and $\kappa_{\text{anom}} \in [0, 1]$, with $\mu_0^2 \ge \kappa_{\text{anom}} + 4\alpha > 1$ in $\mathrm{QED}_2$.

2. **Analytic proof of $f_0 - I_0(z_*) < 0$ for the entire low-mass regime $0 < m/m_S \lesssim 0.082$ ($\varphi^{-1} < z_* < 2/3$):**
   - Folded kernel symmetry yields the elementary even-subspace Poincaré lower bound $\mathcal{E}_0(v) \ge 4 \|v\|_2^2$ on $V = \{v \in H^{1/2}(0,1) : v(x) = v(1-x), \int_0^1 v = 0\}$ (via $\frac{1}{2}[(x-y)^{-2} + (x+y-1)^{-2}] = \frac{s+t}{(s-t)^2} \ge 4$ for $s, t \in [0, 1/4]$).
   - For $z_* < 2/3$, $\bar{w}_{\text{avg}} = \frac{\mu_0^2}{1-\alpha} = \frac{z_*^2}{1-z_*} \in (1, 4/3)$, so $\mu_0^2 < 4/3 < 4$ and Lax–Milgram gives a unique dual weak solution $g_\alpha \in V$ of $\mathcal{E}_0(v, g_\alpha) - \mu_0^2 \langle v, g_\alpha \rangle = \langle v, \bar{w} - \bar{w}_{\text{avg}} \rangle$.
   - Stampacchia truncation with $u = (g_\alpha - M)_+$ proves $g_\alpha(x) \le M = \frac{\bar{w}_{\text{avg}}^2}{2(4-\mu_0^2)} < \frac{1}{3}$ a.e. (and $g_\alpha \in L^\infty(0,1)$).
   - Testing the weak Bergknoff equation with the logarithmic capacity cutoff $\eta_\epsilon \in \mathcal{D}$ ($\mathcal{E}_0(\eta_\epsilon) \le \frac{2\pi^2/3}{\ln(1/\epsilon)} + \frac{8\zeta(3)}{(\ln(1/\epsilon))^2} + \mathcal{O}(\epsilon) \to 0$) and $\eta_\epsilon g_\alpha \in \mathcal{D}$ proves both the exact first sum rule $(\mu_0^2 - 1)f_0 = \alpha \int_0^1 \frac{\phi_0(x)}{x(1-x)}\,dx$ and the exact identity + strict analytic lower bound
     $$I_0(z_*) - f_0 = \frac{\alpha \mu_0^2}{1 - \alpha} f_0 + \alpha \int_0^1 \big(1 - g_\alpha(x)\big)\frac{\phi_0(x)}{x(1-x)}\,dx > \left[\frac{\alpha \mu_0^2}{1 - \alpha} + \frac{2}{3}(\mu_0^2 - 1)\right] f_0 > 0.$$
   - Combined with Jensen's bound for $z_* \ge 2/3$, this proves $f_0 - I_0(z_*) < 0$ unconditionally for every $m/m_S \in (0, 1)$, with zero basis truncation or numerical input. Module 1 of `verify.py` verifies every constant, sum rule, dual bound $M < 1/3$, and exact analytic lower bound across $m/m_S \in [10^{-4}, 0.95]$ (plus the exact chiral-limit slope formula $-\frac{2\pi}{\sqrt{3}}(1 - g_0(0)) \approx -3.5284$).

---

## Additional Cleanups
- Corrected the published journal reference of `arXiv:2406.01891v2` (Grieninger & Zahed) from `Phys. Rev. D 110, 114006 (2024)` to the verified `Phys. Rev. D 110, 116009 (2024)` and restricted `## Sources` strictly to directly opened and verified arXiv primary sources with clickable links.
