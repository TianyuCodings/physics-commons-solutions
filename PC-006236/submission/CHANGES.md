# Revision Summary for PC-006236 (Issue #11831)

This revision addresses all three reviewer requests from GitHub issue [#11831](https://github.com/OpenRSI-Foundation/physics-commons/issues/11831) (plus a thorough citation/equation-number audit of every opened source). All updated computations are reproduced by `/workspace/submission/PC-006236/verify.py` (runtime ~63 s, exit code 0).

---

## Reviewer Request 1: Correct and substantiate the comparison with arXiv:2411.03382 (`v1` & `v2`)

**Reviewer comment:**
> Please correct and substantiate the comparison with arXiv:2411.03382: its Eq. (28) (arXiv v1 and v2) gives $c_{5,1} = 64 i \pi (3\chi^2+1)/(45\chi^4)$ and $c_{5,3} = 8 i \pi (33\chi^2+16)/(45\chi^4)$, not the values in your write-up and `verify.py`, and the generic-spin fifth-order formula is Eq. (86) in arXiv v2; `verify.py` compares only aligned spin, where these coefficients do not appear, so please add a generic-spin comparison using the paper's values and with them set to zero.

**Changes made:**
1. **Corrected expressions and equation references (checked directly against both `arXiv:2411.03382v1` and `v2` LaTeX sources):**
   - Replaced the erroneous expressions previously listed in `SOLUTION.md` and `verify.py` with the actual expressions from `arXiv:2411.03382v2` Eq. (28) (identical expressions in `v1` Eq. (27)):
     $$c_{5,1} = \frac{64 i \pi (3\chi^2 + 1)}{45\chi^4}, \qquad c_{5,3} = \frac{8 i \pi (33\chi^2 + 16)}{45\chi^4}, \qquad c_{5,5} = -c_{5,1} + c_{5,3} = \frac{8 i \pi (9\chi^2 + 8)}{45\chi^4}.$$
     For example, at $\chi = 0.70$: $c_{5,1} = +45.964456\,i$, $c_{5,3} = +74.831809\,i$.
   - Corrected all equation references to `arXiv:2411.03382v2` (`v1` numbers noted alongside): Eq. (22) (`v1` Eq. (21)) for ${}_{-2}\beta_{2,m}^{(5,6)}$, Eq. (25) (`v1` Eq. (24)) for the Compton ansatz, Eqs. (27)–(32) (`v1` Eqs. (26)–(31)) for $c_{4,i}, c_{5,i}$, Table II for ${}_{-2}A_{5,1\dots 9}$, **Eq. (86)** (`v1` Eq. (82)) for the generic-spin fifth-order mass change ${}_{-2}\Delta m_1^{5,\rm Kerr}$, and Eqs. (87)–(89) (`v1` Eqs. (83)–(85)) for its aligned and Schwarzschild limits.
2. **Substantiated the diagnosis algebraically in `SOLUTION.md` Sec. A.4 and verified to $< 10^{-14}$ in `verify.py` `[A.4]`:**
   - Proved from `arXiv:2411.03382v2` Eq. (22) that $\frac{1}{2}({}_{-2}\beta_{2,m}^{(6)} - {}_{-2}\beta_{2,-m}^{(6)}) = \pi\,{}_{-2}\beta_{2,m}^{(5)}$, and from Eqs. (27)–(28) that $c_{5,1} = \frac{2\pi}{\chi} c_{4,2}$, $c_{5,3} = \frac{2\pi}{\chi}(c_{4,1} + c_{4,2})$, $c_{5,5} = \frac{2\pi}{\chi} c_{4,1}$.
   - Proved via the kinematic identity $(w\cdot a)^2 + \xi z = |a|^2 \omega^2$ that the entire $(c_{5,1}, c_{5,3}, c_{5,5})$ block in Eq. (25) equals $(2\pi G m_1 \omega)\mathcal{A}^{(4)}_{A,\rm Kerr}$, replacing the even-in-$\omega$ 1PM Sommerfeld factor $+2\pi G m_1 |\omega|$ (which [arXiv:2212.13095] Sec. III.E strips when matching local worldline operators) by an odd-in-$\omega$ polynomial contact term.
   - Derived the closed-form difference between Eq. (86) with the paper's Eq. (28) coefficients and Eq. (86) with $c_{5,1} = c_{5,3} = 0$:
     $$\Delta\mathcal{F}_{c_{5,1},c_{5,3}} = -\frac{35\pi^2}{128}\,\gamma(\gamma^2-1)\,\chi n_v\Big[8(3\gamma^2-1) + 3\chi^2\big(9\gamma^2 + 15 + (15\gamma^2-28)n_v^2 - 21 n_b^2\big)\Big],$$
     which is strictly odd under spatial parity $P: (n_b, n_v, n_L)\to (-n_b, -n_v, +n_L)$ (hence forbidden in parity-invariant GR) and vanishes when $n_v = 0$ (aligned spin).
3. **Added full generic-spin (non-aligned) numerical comparison in `verify.py` (`F62_2411_eq86_generic`) across 7 spin points** (Schwarzschild limit, aligned spin, and 5 generic non-aligned 3D spins including a spatial-parity pair):

| $\gamma$ | $\chi$ | $(n_b, n_v, n_L)$ | WEFT | Eq. (86) [$c_{5,1}=c_{5,3}=0$] | Rel. err. | Eq. (86) [paper Eq. (28)] | Paper $-$ WEFT | Rel. diff. |
|---:|---:|:---|---:|---:|---:|---:|---:|---:|
| 1.50 | 0.0001 | $(+0.00,+0.00,+1.00)$ | $+83.213874$ | $+83.213874$ | $7.51\times 10^{-15}$ | $+83.213874$ | $+0.000000$ | $7.51\times 10^{-15}$ |
| 1.50 | 0.5000 | $(+0.00,+0.00,+1.00)$ | $+187.984833$ | $+187.984833$ | $7.56\times 10^{-15}$ | $+187.984833$ | $+0.000000$ | $7.56\times 10^{-15}$ |
| 1.50 | 0.7000 | $(+0.41,-0.57,+0.71)$ | $+359.693832$ | $+359.693832$ | $7.43\times 10^{-15}$ | $+552.518420$ | $+192.824588$ | $53.61\%$ |
| 1.50 | 0.7000 | $(-0.41,+0.57,+0.71)$ | $+359.693832$ | $+359.693832$ | $7.43\times 10^{-15}$ | $+166.869244$ | $-192.824588$ | $53.61\%$ |
| 2.20 | 0.8500 | $(+0.50,+0.50,+0.71)$ | $+4134.862553$ | $+4134.862553$ | $7.92\times 10^{-15}$ | $+1733.061813$ | $-2401.800740$ | $58.09\%$ |
| 1.20 | 0.3500 | $(+0.20,+0.90,-0.39)$ | $+31.543561$ | $+31.543561$ | $8.11\times 10^{-15}$ | $+16.003672$ | $-15.539889$ | $49.26\%$ |
| 2.50 | 0.9200 | $(-0.60,+0.30,+0.74)$ | $+6709.574739$ | $+6709.574739$ | $6.78\times 10^{-15}$ | $+3593.464480$ | $-3116.110259$ | $46.44\%$ |

---

## Reviewer Request 2: State plainly that $\mathcal{F}_{6,2}^{(\rm even)}$ is not a new result apart from the proposed correction

**Reviewer comment:**
> Please state plainly that the spin-even term $\mathcal{F}_{6,2}^{(\rm even)}$ is not a new result apart from the proposed correction: in our numerical check at three generic-spin points, Eq. (86) of arXiv:2411.03382 with $c_{5,1} = c_{5,3} = 0$ reproduces your generic-spin value, so the novelty claims and the explicit formula reference should say so.

**Changes made:**
- Added explicit, plain novelty statements in `SOLUTION.md` under `## Result` (Part A, item 3), `## Which open part` (item 1), `## Derivation` (Sec. A.4), and `## Comparison with known results`, stating that $\mathcal{F}_{6,2}^{(\rm even)}(\gamma,\chi,\hat{\mathbf{s}}_{\rm in})$ is **not a new result apart from the proposed $c_{5,1} = c_{5,3} = 0$ correction**: [arXiv:2411.03382v2] Eq. (86) (`v1` Eq. (82)) with $c_{5,1} = c_{5,3} = 0$ already gives the closed-form generic-spin expression, matching our independent WEFT evaluation to $\le 8.1\times 10^{-15}$ across all tested generic-spin points.
- Clearly separated the genuinely new Part A contributions ($\mathcal{F}_{5,3}$, $\Delta p_{1,\rm abs}^{(6)}\cdot\hat{\mathbf{b}}$ and Born cross-term, the proposed $c_{5,1} = c_{5,3} = 0$ correction and proof of its origin, and the complete 1PM Teukolsky spin-odd sector $\mathcal{F}_{6,2}^{(\rm odd)}$) from the reproduction/correction of [arXiv:2411.03382v2] Eq. (86).

---

## Reviewer Request 3: Straight-line validity range, orbital-deflection error estimates, and removal/marking of invalid rows and the `40x to 1127x` headline

**Reviewer comment:**
> Please give a validity range for the straight-line heating results and remove or clearly mark rows and the `40x to 1127x` headline outside it: for SLy4 with $1.4+1.4$ solar masses, $b/R=5$ and $\gamma=1.05$ give a leading-order deflection of about $1.7\text{ rad}$ (about $0.8\text{ rad}$ at $b/R=10$), and because the $f$-mode spectrum depends exponentially on the orbit, the smaller deflections also need an error estimate.

**Changes made:**
1. **Computed leading-order 1PM deflection angles and complete 1PM two-body fractional error estimates** in `verify.py` (`[B.4]`) and derived them in `SOLUTION.md` Sec. B.3:
   - Leading-order 1PM binary deflection angle $\chi_{1\rm PM} = \frac{2 G E}{b}\frac{2\gamma^2-1}{\gamma^2-1}$ with $E = \sqrt{m_1^2 + m_2^2 + 2 m_1 m_2 \gamma}$. For `SLy4` ($1.4+1.4\,M_\odot$), this reproduces $\chi_{1\rm PM} = 1.6816\text{ rad}$ at $(b/R=5, \gamma=1.05)$ and $0.8408\text{ rad}$ at $(b/R=10, \gamma=1.05)$, matching the reviewer's benchmark values.
   - Complete 1PM fractional perturbation $\delta_{\rm 1PM}(\omega) = \frac{G m_2}{b}\alpha_E^{(m_2)}(\gamma,\mathsf{u}) + \frac{G m_1}{b}\alpha_E^{(m_1)}(\gamma,\mathsf{u})$ to $|\tilde E_{ij}(\omega)|^2$, combining complex-contour 1PM Schwarzschild–Marck ($\alpha_E^{(m_2)}$) and 1PM Schwarzschild Teukolsky ($\alpha_E^{(m_1)}$), verified by Newtonian Galilean invariance ($\alpha_{m_1}/\alpha_{m_2} = 0.9990$ at $\gamma = 1.005, \mathsf{u}=5$).
   - Explicitly showed why exponential sensitivity $|\tilde E_{ij}^{(0)}(\omega_f)|^2 \propto e^{-2\mathsf{u}_f}$ produces a $b$-independent orbital saddle-point shift $\sim \frac{\pi G(m_1+m_2)\omega_f}{(\gamma^2-1)^{3/2}}$ at large $\mathsf{u}_f$ (ruling out straight-line resonant $f$-mode heating for $1.4+1.4\,M_\odot$ binaries at $\gamma \le 1.5$), AND isolated the $b$- and $\gamma$-independent wave-zone 1PM self-field Sommerfeld focusing systematic $+2\pi G m_1 \omega_f$ ($+52.7\%$ for `SLy4` $1.4\,M_\odot$; $+76.1\%$ at 4PM via $\operatorname{Im}\Sigma_{\rm R}(\omega_f)-1$).
2. **Removed all strong-deflection rows and the `40x to 1127x` headline from the main results:**
   - Replaced the main `SLy4` tables (`[B.4a]`) with **validated weak-deflection rows** ($\chi_{1\rm PM} \le 0.106\text{ rad}$; $\delta_{\rm 1PM}^{\rm orb} \le 22.6\%$ shear, $\le 28.9\%$ bulk) with $\chi_{1\rm PM}$, $\mathsf{u}_f$, $\delta_{\rm 1PM}^{\rm orb}$, and $\delta_{\rm 1PM}^{\rm tot}$ reported on every row:
     - *Low-$\omega$ weak-deflection:* $(500, 1.05)$ ($\chi_{1\rm PM}=0.0168$, $\delta_{\rm 1PM}^{\rm tot}=+6.5\%$ shear / $+8.8\%$ bulk), $(200, 1.05)$ ($0.0420$, $+16.2\%$/$+22.1\%$), $(50, 1.20)$ ($0.0633$, $+22.6\%$/$+28.9\%$), $(50, 1.50)$ ($0.0442$, $+15.3\%$/$+19.1\%$), $(50, 2.00)$ ($0.0404$, $+14.8\%$/$+22.2\%$).
     - *Relativistic weak-deflection resonant:* $(50, 3.00)$ ($\chi_{1\rm PM}=0.0425$, `heat/low = 7.29x`, $\delta_{\rm 1PM}^{\rm orb}=+9.1\%$, $\delta_{\rm 1PM}^{\rm tot}=+52.2\%$), $(30, 2.00)$ ($0.0673$, `9.41x`, $+16.7\%$, $+61.8\%$), $(30, 3.00)$ ($0.0708$, `293.3x`, $+9.0\%$, $+61.4\%$), $(20, 2.00)$ ($0.1009$, `202.1x`, $+16.5\%$, $+68.7\%$), $(20, 3.00)$ ($0.1061$, `971.6x`, $+10.2\%$, $+62.8\%$).
   - Quarantined all seven previous rows (`(100, 1.05)` marginal at $\chi_{1\rm PM}=0.084\text{ rad}, \delta_{\rm 1PM}^{\rm low}=+32.4\%$; and the six invalid strong-deflection rows `(20, 1.05)`, `(10, 1.05)`, `(5, 1.05)`, `(10, 1.20)`, `(10, 1.50)`, `(5, 1.50)` with $\chi_{1\rm PM} = 0.221\text{--}1.682\text{ rad}$ and nonlinear curved-orbit Marck ratios $2.6\times\text{--}4.2\times 10^5\times$) in a separate clearly marked diagnostic table `[B.4b]`.
   - Moved the 4-EOS comparison from the invalidated $(b/R=10, \gamma=1.20)$ point to the validated weak-deflection resonant point $(b/R=30, \gamma=3.00)$, giving `heat/low = 402.2x` (`Poly_n1`), `293.3x` (`SLy4`), `278.0x` (`APR4`), and `391.7x` (`MPA1`) with $\chi_{1\rm PM} \in [0.0585, 0.0732]\text{ rad}$ and $\delta_{\rm 1PM}^{\rm orb} \in [+7.3\%, +9.3\%]$.

## Additional Source & Citation Corrections
- Corrected equation citations and source metadata verified directly against downloaded arXiv LaTeX sources: `arXiv:2611.31377` Eq. (88)/(89) (was Eq. (38)/(39)), `arXiv:2611.30466` Eq. (76) and full title, `arXiv:2611.14077` author names (R. Patil, G. Martin) and Eqs. (35)–(41), `arXiv:2407.08327` 6th author (A. Buonanno), `arXiv:2602.05766` actual title (*"Waveforms" at the Horizon*), `arXiv:2612.34497` actual authors/title (K. Aoki, T. Sano, M. Tanaka), and restricted `## Sources` strictly to sources actually downloaded and opened.
