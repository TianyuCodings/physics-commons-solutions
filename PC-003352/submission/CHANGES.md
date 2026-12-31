# Revision Summary for PC-003352 (Issue #14928)

This revision directly addresses all three reviewer requests on issue #14928. Every new and updated number below is reproduced end-to-end by `/workspace/submission/PC-003352/verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; runtime 84.6 s from `/tmp` with `python3 -B -W error`; exit code 0).

---

## Request 1: Regime I Linewidth Claim & Sensitivity to `gam_rec`

> *"1. Please revise the Regime I linewidth claim (Result, item 1, and verify.py Section 2): the widths follow the inserted rate gam_rec (changing it to 0.01 E_n gives a half-width of about 0.01 E_n). Either derive the decay width of the dressed state from the Hamiltonian, or state plainly that Γ/|E| rests on an assumed vacuum-type three-body estimate and drop the description of it as free of phenomenological damping."*

### How Addressed
- **Dropped all "free of phenomenological damping" claims for Regime I real-gas linewidths:** Removed the phrasing *"without phenomenological damping parameters"* from `## Which open part` and explicitly separated what IS derived from the lossless microscopic Hamiltonians from what relies on an assumed loss estimate:
  - **Lossless single-channel GPE Hamiltonian (zero phenomenological damping):** Because the attractive polaron is the ground state below the Bogoliubov excitation continuum, its lossless spectral function is $A_{\rm lossless}(\omega) = Z_{\rm Bog\text{-}GP}\,\delta(\omega - E_{\rm st}) + A_{\rm inc}(\omega)$, with strictly **zero intrinsic Hamiltonian linewidth** ($\Gamma_{\rm int} = 0$) for the coherent peak, while $Z_{\rm Bog\text{-}GP}$, $E_{\rm st}$, and the incoherent shakeup continuum $A_{\rm inc}(\omega)$ are genuine zero-free-parameter outputs.
  - **Real-gas Regime I finite linewidth (explicitly conditional on assumed $\Gamma_{\rm rec}$):** Stated plainly in `## Result` (item 1), `## Which open part`, `## Derivation` (Sec. 2 and Sec. 4), `## Verification` (Sec. `[2A]` and `[6]`), and `## Comparison with known results` that the single-channel modified GPE omits deeply bound molecular channels, so the reported Regime I real-gas linewidth $\hbar\Gamma/|E_{\rm att}|$ is **not** derived from the GPE Hamiltonian; instead, it rests on an **assumed vacuum-type hyperspherical unitarity-bound three-body recombination estimate** $\Gamma_{\rm rec}(\alpha, \eta_*)$ (involving the empirical Efimov inelasticity $\eta_*$) inserted by hand as $e^{-\Gamma_{\rm rec} t}$.
  - Also clarified the Aarhus ejection damping citation (`2604.18033`): $2\gamma_c/E_n = 0.0513, 0.0716, 0.0812$ at $1/(k_n a) = -0.50, -0.35, -0.20$ is the bipolaron damping rate $\gamma_{\rm BP} = 2\gamma_c$, corresponding to single-impurity HWHM $\gamma_c/E_n = 0.0257, 0.0358, 0.0406$.
- **Added explicit `gam_rec` sensitivity test in `verify.py` Section `[2A]`:** Evaluated the real-time 3D TDGPE unitary spectral HWHM across **four** inserted values $\hbar\Gamma_{\rm rec}/E_n \in \{0.010, 0.0644, 0.100, 0.150\}$ (spanning weak loss, the vacuum BEC unitarity-bound estimate at $\eta_* = 0.2$, Cambridge's measured homogeneous-box loss decoherence $\approx 0.10\,E_n$ in `2402.14816` App. F, and an elevated rate above the $\eta_*\to\infty$ BEC bound $0.117\,E_n$), with explicit assertions verifying both regimes:

| $k_n a_B$ (at $1/a=0, r_0=0.04$) | $E_{\rm st}/E_n$ | $Z_{\rm Bog\text{-}GP}$ | Old HWHM ($\Gamma_{\rm rec}=0.0644$) | New HWHM ($\Gamma/|E|$) at $\Gamma_{\rm rec} = 0.010$ | at $\Gamma_{\rm rec} = 0.0644$ | at $\Gamma_{\rm rec} = 0.100$ | at $\Gamma_{\rm rec} = 0.150$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0.008` (Camb 526 G) | `-1.575` | `2.58e-07` | `0.655 (0.89)` | `0.620 (0.82)` | `0.655 (0.89)` | `0.678 (0.94)` | `0.713 (1.02)` |
| `0.028` (Camb 445 G) | `-1.009` | `3.79e-02` | `0.346 (0.42)` | `0.017 (0.02)` | `0.346 (0.42)` | `0.377 (0.47)` | `0.433 (0.55)` |
| `0.050` | `-0.820` | `2.00e-01` | `0.179 (0.22)` | `0.011 (0.01)` | `0.179 (0.22)` | `0.224 (0.29)` | `0.294 (0.40)` |
| `0.080` | `-0.693` | `4.05e-01` | `0.102 (0.15)` | `0.011 (0.02)` | `0.102 (0.15)` | `0.161 (0.24)` | `0.219 (0.33)` |
| `0.120` | `-0.600` | `5.77e-01` | `0.075 (0.13)` | `0.010 (0.02)` | `0.075 (0.12)` | `0.125 (0.21)` | `0.187 (0.32)` |
| `0.200` | `-0.500` | `7.45e-01` | `0.068 (0.14)` | `0.010 (0.02)` | `0.067 (0.14)` | `0.108 (0.22)` | `0.165 (0.34)` |

- This directly reproduces the reviewer's check (`HWHM = 0.010–0.011 E_n` when `gam_rec = 0.01 E_n` at $Z_{\rm Bog} \ge 0.2$), while demonstrating that at $k_n a_B = 0.008$ (Cambridge 526 G) the broad line (`0.620–0.713 E_n`) is genuinely intrinsic multi-boson shakeup insensitive to $\Gamma_{\rm rec}$.

---

## Request 2: Attractive Polaron Spectra and Residues at Negative $1/(k_n a) \in [-1, 0]$

> *"2. Please either compute spectra or residues for the attractive polaron at negative 1/(k_n a) or remove the range -1 ≤ 1/(k_n a) ≤ 0 from Regime I: all attractive-polaron GPE runs in verify.py are at 1/a = 0."*

### How Addressed
- **Computed full static GPE, real-time 3D TDGPE, potential-universality checks, and continuum 2-excitation STM across negative $1/(k_n a) \in [-1, 0]$** in new `verify.py` Section `[2B]` (plus negative-$1/a$ benchmarks in Section `[1]`):
  1. **Exact Pöschl–Teller calibration & potential universality across $-1 \le 1/(k_n a) \le 0$:** Verified the analytic zero-energy scattering length $a(\lambda)/r_0 = \psi(\lambda+1) + \gamma_E - \frac{\pi}{2}\tan(\pi\lambda/2)$ against RK4 integration (max error `7.65e-11`), discrete-operator virial identity (`1.47e-11` to `3.69e-11`), Parseval identity (`5.95e-06` to `1.77e-05`), and Pöschl–Teller vs Gaussian universality at $1/(k_n a) = -1.0, -0.5, 0.0$ (`E_rel <= 4.20e-04`, `Z_rel <= 4.01e-04`).
  2. **Interaction-dependent static Bogoliubov-squeezed GPE residues, energies, cloud numbers $\Delta N$, and survival thresholds $(k_n a_B)_c$ ($\alpha = 1, r_0 = 0.03, k_n R = 0.0315$):**

| $1/(k_n a)$ | $(k_n a_B)_c[Z=0.1]$ | $(k_n a_B)_c[Z=0.2]$ | $(k_n a_B)_c[Z=0.5]$ | $Z_{\rm Bog}$ ($a_B=0.008$) | $Z_{\rm Bog}$ ($a_B=0.028$) | $Z_{\rm Bog}$ ($a_B=0.050$) | $Z_{\rm Bog}$ ($a_B=0.080$) | $Z_{\rm Bog}$ ($a_B=0.120$) | $Z_{\rm GS}^{\rm (2ex)}$ ($a_B=0.05$) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `-1.00` | `0.0064` | `0.0108` | `0.0325` | `0.139` | `0.457` | `0.618` | `0.730` | `0.807` | `0.694` |
| `-0.75` | `0.0114` | `0.0176` | `0.0451` | `0.049` | `0.341` | `0.534` | `0.673` | `0.769` | `0.622` |
| `-0.50` | `0.0181` | `0.0260` | `0.0588` | `0.008` | `0.225` | `0.439` | `0.607` | `0.726` | `0.530` |
| `-0.25` | `0.0254` | `0.0350` | `0.0731` | `0.000` | `0.127` | `0.342` | `0.536` | `0.677` | `0.421` |
| `0.00` | `0.0328` | `0.0439` | `0.0874` | `0.000` | `0.061` | `0.253` | `0.462` | `0.625` | `0.303` |

  3. **Real-time 3D TDGPE across negative $1/(k_n a) \in \{-1.0, -0.50, -0.25, 0.0\}$ ($r_0 = 0.04$):** Computed for $k_n a_B = 0.008, 0.028, 0.050$ (plus long-time convergence test at $t_{\max} = 32\,t_n$ for $k_n a_B = 0.05, 1/(k_n a) = -0.50$: $|S(32)| = 0.436$ converging toward $Z_{\rm st} = 0.403$, $E = -0.490\,E_n$, HWHM $= 0.092\,E_n$ at conservative unitary $\Gamma_{\rm rec} = 0.0644\,E_n$).
  4. **Conclusion:** All three methods (static GPE, real-time TDGPE, and 2-excitation STM) prove monotonically increasing $Z$ and monotonically decreasing threshold $(k_n a_B)_c$ as $1/(k_n a)$ moves from $0$ to $-1$, justifying retaining $-1 \le 1/(k_n a) \le 0$ in Regime I with explicit computed data rather than extrapolation from $1/a = 0$.

---

## Request 3: Regime III Narrow-Resonance Threshold $k_n R^*$ Under Multi-Boson Dressing

> *"3. Please correct or justify the Regime III threshold k_n R* ≳ 1.5–2.0: your multi-boson exponent at k_n a_B = 0.02 is 3.97 at k_n R* = 2 (weight factor about 0.02) and 1.59 at k_n R* = 5, so a peak with appreciable weight does not follow there once that dressing is included."*

### How Addressed
- **Identified and corrected a factor-of-4 overestimate in the previous narrow-resonance multi-boson exponent, AND replaced the invalid $a_B$-independent threshold "$k_n R^* \gtrsim 1.5\text{--}2.0$" with the self-consistent, two-criterion $k_n a_B$-dependent boundary $(k_n R^*)_c(k_n a_B)$:**
  1. **Root cause of the previous factor-of-4 error:** The previous submission equated $T_{2\rm ch}(0, \pm\Omega_R) = \pm g/\sqrt{n}$ to $2\pi a_{\rm eff}/m_r$, yielding $\mathcal{N}_{\rm ph}^{\rm (old)} = \frac{\mathcal{I}(\eta_m)}{4\pi}\frac{k_n\bar\xi}{k_n R^*} = 7.93/(k_n R^*)$ at $k_n a_B = 0.02$ (`3.97` at $k_n R^* = 2$, `1.59` at $k_n R^* = 5$). Because $E_\pm(n) = \pm g\sqrt{n}$, the true long-wavelength density coupling is $\partial E_\pm/\partial n = \pm g/(2\sqrt{n})$ (half of $E_\pm/n$), matching the exact $2\times 2$ two-channel intra-branch phonon-emission vertex $V_{\pm,\mathbf{k}\to 0} = \pm g c_o c_d (u_k - v_k) \to \pm \frac{g}{2}\sqrt{W_k}$ (verified numerically in `verify.py` Section `[1]` against the exact Hellmann–Feynman derivative $\partial E_1/\partial n$ across $k_n R^* \in [2, 20]$ to max diff `3.25e-03`).
  2. **Two-channel Bogoliubov–Fröhlich exponents $\mathcal{N}_{\rm ph}^{(\pm)}(k_n R^*, k_n a_B, \alpha)$:** Derived by exactly diagonalizing the $2\times 2$ 1-phonon block $H_{1\rm ph}(k)$ at every momentum $k$ (with closed-form asymptotic limit $\mathcal{N}_{\rm ph}^{\rm (asymp)} = \frac{J(\gamma_{\rm hyb})}{2\pi \eta_m^2}\frac{k_n\xi}{k_n R^*} = \frac{0.2851}{(k_n R^*)\sqrt{k_n a_B}}$ for $\alpha = 1$). Also explained why truncated 2-excitation STM misses this infrared OC (artificial gap $E_1 - E_{\rm GS2} > 0$).
  3. **Old vs. New numbers at $k_n a_B = 0.02$ ($\alpha = 1, 1/a = 0$):** Even after correcting the factor-of-4 error, **$k_n R^* = 2.0$ still fails** our sharpness and weight criteria ($Z_{\rm dr}^- = 0.174 < 0.20$, $Z_{\rm dr}^+ = 0.152 < 0.20$, and $\hbar\Gamma_+/E_+ = 0.342$):

| $k_n R^*$ ($a_B=0.02$) | Old $\mathcal{N}_{\rm ph}^{\rm (old)}$ (factor $e^{-\mathcal{N}}$) | New $\mathcal{N}_{\rm ph}^{(-)} / \mathcal{N}_{\rm ph}^{(+)}$ | $Z_{2\rm ex}^- / Z_{2\rm ex}^+$ | New $Z_{\rm dr}^- / Z_{\rm dr}^+$ ($Z_{\rm ndc}^-$) | $\hbar\Gamma_+/E_+$ | Meets $Z_{\rm dr}^\pm \ge 0.20$ & $\Gamma_+/E_+ \le 0.25$? |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `1.0` | `7.93 (0.0004)` | `1.83 / 2.15` | `0.407 / 0.596` | `0.065 / 0.069 (0.101)` | `0.751` | No |
| `2.0` | `3.97 (0.019)` | `0.90 / 1.09` | `0.427 / 0.452` | `0.174 / 0.152 (0.235)` | `0.342` | **No** ($Z_{\rm dr}^\pm < 0.20$, $\Gamma_+/E_+ > 0.25$) |
| `3.0` | `2.64 (0.071)` | `0.59 / 0.73` | `0.439 / 0.446` | `0.243 / 0.215 (0.308)` | `0.246` | **Yes** |
| `5.0` | `1.59 (0.204)` | `0.35 / 0.44` | `0.453 / 0.451` | `0.319 / 0.289 (0.380)` | `0.165` | **Yes** |
| `8.0` | `0.99 (0.371)` | `0.21 / 0.28` | `0.465 / 0.456` | `0.375 / 0.345 (0.427)` | `0.112` | **Yes** |
| `10.0` | `0.79 (0.452)` | `0.17 / 0.23` | `0.470 / 0.459` | `0.397 / 0.367 (0.443)` | `0.094` | **Yes** |

  4. **Corrected $k_n a_B$-dependent Regime III threshold $(k_n R^*)_c(k_n a_B)$ ($\alpha = 1$, requiring BOTH $Z_{\rm dr}^\pm \ge 0.20$ AND $\hbar\Gamma_+/E_+ \le 0.25$):**
     - **Old claim:** Fixed $k_n R^* \gtrsim 1.5\text{--}2.0$ (ignoring multi-boson dressing in the headline boundary).
     - **New self-consistent boundary:** $(k_n R^*)_c(k_n a_B) = \max\{(k_n R^*)_{\rm width} = 2.91,\; (k_n R^*)_{\rm OC}(k_n a_B)\}$:
       - $k_n a_B = 0.005$: $(k_n R^*)_c = 5.23$ (multi-boson OC limited; $Z_{\rm dr}^-/Z_{\rm dr}^+ = 0.213/0.201$, $\hbar\Gamma_+/E_+ = 0.160$);
       - $k_n a_B = 0.008$: $(k_n R^*)_c = 4.17$ (multi-boson OC limited; $Z_{\rm dr}^-/Z_{\rm dr}^+ = 0.216/0.200$, $\hbar\Gamma_+/E_+ = 0.190$);
       - $k_n a_B = 0.020$: $(k_n R^*)_c = 2.91$ (repulsive-width limited; $Z_{\rm dr}^-/Z_{\rm dr}^+ = 0.238/0.211$, $\hbar\Gamma_+/E_+ = 0.250$);
       - $k_n a_B = 0.050$: $(k_n R^*)_c = 2.91$ (repulsive-width limited; $Z_{\rm dr}^-/Z_{\rm dr}^+ = 0.320/0.270$, $\hbar\Gamma_+/E_+ = 0.250$);
       - $k_n a_B = 0.080$: $(k_n R^*)_c = 2.91$ (repulsive-width limited; $Z_{\rm dr}^-/Z_{\rm dr}^+ = 0.361/0.295$, $\hbar\Gamma_+/E_+ = 0.244$).
     - For stricter repulsive sharpness $\hbar\Gamma_+/E_+ \le 0.20$, the width floor increases to $(k_n R^*)_{\rm width} = 3.85$.

---

## Additional Cleanups
- Tightened `brentq` tolerance (`xtol=1e-5`) in `[2B](i)` and `[3]` so equal-mass unitary thresholds match identically across sections (`0.0328 / 0.0439 / 0.0874`).
- Updated the static GPE discrete energy functional check to use the consistent finite-difference kinetic operator, reducing the virial/energy identity discrepancy from `3.76e-03` to `1.47e-11–3.69e-11`.
- Restricted `## Sources` strictly to the 12 papers directly opened and verified from arXiv LaTeX sources during this revision, and updated `## Comparison with known results` to reference prior issue #14928.
