# Revision Log for PC-001391 (Issue #14845)

## Reviewer's Request (Issue #14845, revision-1)

> 1. Please correct the passive-emission bound in the title, Result item 1, Sec. 3 (Regime I) and verify.py: with your Sec. 1 spectra and S_J(0) = 2 k_B T^2 G_th(0), the excess ratio is x^3/[4 pi^2 (e^x - 1)], with maximum about 3.6% rather than 1.8% (so about 0.9% rather than 0.45% at rho = 0.25). The same factor of 2 should be fixed in the Sec. 4 leakage expression and the first form of Q_min (your numerical Q_min values are unaffected).

---

## Root Cause

In the previous submission's Module 3 (`verify.py` lines 271–283), the normalized emission and absorption spectra `SJ_em_n(E)`, `SJ_fdt_em_n(E)`, and `SJ_abs_n(E)` carried a spurious prefactor `0.5` (approaching `0.5` rather than `1.0` as $E \to 0^+$), dividing the Sec. 1 spectra $S_J(\pm\omega) = 2\hbar\omega T G_{\rm th}(0)\,[n_B(\omega) + \frac{1\pm 1}{2}][1 + (\hbar\omega/2\pi k_B T)^2]$ by $4 k_B T^2 G_{\rm th}(0)$ instead of the true two-sided zero-frequency value $S_J(0) = 2 k_B T^2 G_{\rm th}(0)$.

With the consistent normalization $S_J(0) = 2 k_B T^2 G_{\rm th}(0)$ ($x = \hbar\omega/k_B T$):
$$\frac{S_J^{\rm em}(\omega)}{S_J(0)} = \frac{x}{e^x - 1}\left[1 + \left(\frac{x}{2\pi}\right)^2\right], \qquad \frac{S_J^{\rm abs}(\omega)}{S_J(0)} = \frac{x}{1 - e^{-x}}\left[1 + \left(\frac{x}{2\pi}\right)^2\right], \qquad \frac{S_J^{\rm em,exc}(\omega)}{S_J(0)} = \frac{x^3}{4\pi^2(e^x - 1)}.$$

---

## 1. Changes Addressing Reviewer Request #1

### 1.1 Recommended Issue Title Update (for submission/recheck on Issue #14845)
- **Old**: `[PC-1391] Solution: Calibrated detector scheme for excess heat-current noise of a tunnel junction at hbar*omega >~ k_B*T; passive emission excess capped at 1.8%`
- **New**: `[PC-1391] Solution: Calibrated detector scheme for excess heat-current noise of a tunnel junction at hbar*omega >~ k_B*T; passive emission excess capped at 3.6%`

### 1.2 Passive-Emission Excess Bound (`SOLUTION.md` and `verify.py`)
- **`SOLUTION.md` — `## Result`, item 1**:
  - **Old**: $\max_{\omega > 0} \frac{S_J^{\rm em,exc}(\omega)}{S_J(0)} = \frac{x_*^2(3 - x_*)}{8\pi^2} = 0.018003 \quad (1.800\% \text{ at the Wien constant } x_* = 2.821439)$
  - **New**: $\max_{\omega > 0} \frac{S_J^{\rm em,exc}(\omega)}{S_J(0)} = \max_{x>0}\frac{x^3}{4\pi^2(e^x - 1)} = \frac{x_*^2(3 - x_*)}{4\pi^2} = 0.036005 \quad (3.601\% \text{ at the Wien constant } x_* = 2.821439)$ (explicitly stating $S_J(0) = 2 k_B T^2 G_{\rm th}(0)$)
- **`SOLUTION.md` — `## Claim`, item 2**:
  - **Old**: `the $1.800\%$ universal upper bound on passive emission excess`
  - **New**: `the $3.601\%$ universal upper bound on passive emission excess`
- **`SOLUTION.md` — `## Derivation`, Sec. 3 (Regime I)**:
  - **Old**: $S_J^{\rm em,exc}(\omega_0)/S_J(0) = x^3/[8\pi^2(e^x - 1)]$, $\max = x_*^2(3-x_*)/(8\pi^2) = 0.018003$ ($1.800\%$), $\le 0.45\%$ at $\rho \le 0.25$
  - **New**: $S_J^{\rm em}(\omega_0)/S_J(0) = \frac{x}{e^x-1}[1 + (x/2\pi)^2]$, $S_J^{\rm em,exc}(\omega_0)/S_J(0) = x^3/[4\pi^2(e^x - 1)]$, $\max = x_*^2(3-x_*)/(4\pi^2) = 0.036005$ ($3.601\%$), $\le 0.90\%$ ($0.9001\%$) at $\rho \le 0.25$
- **`SOLUTION.md` — `## Verification`, item 3 & output snippet**:
  - **Old**: `0.01800269`
  - **New**: `0.03600538` (`3.6005%`; `0.9001%` at $\rho = 0.25$)
- **`SOLUTION.md` — `## Comparison with known results`**:
  - **Old**: `universal $1.800\%$ passive-emission ceiling`
  - **New**: `universal $3.601\%$ passive-emission ceiling`

### 1.3 Sec. 4 Thermal-Tail Leakage, First Form of $Q_{\rm min}$, and Active UV Asymptotic (`SOLUTION.md` and `verify.py`)
- **`SOLUTION.md` — `## Result`, item 4**:
  - **Old**: $Q > Q_{\rm min}(x) = \frac{10 C_{\rm leak}}{\pi x^2 S_J^{\rm em}(x)/S_J(0)}$
  - **New**: $Q > Q_{\rm min}(x) = \frac{20 C_{\rm leak}}{\pi x^2 S_J^{\rm em}(x)/S_J(0)}$ (numerical values $Q_{\rm min} = 20.8$ at $x=2\pi$ and $120.4$ at $x=10$ unchanged)
- **`SOLUTION.md` — `## Derivation`, Sec. 4, item 1**:
  - **Old**: $\delta I_{\rm leak}/S_J(0) = \frac{C_{\rm leak}}{\pi Q x^2}$, $Q > Q_{\rm min}(x) = \frac{10\, C_{\rm leak}}{\pi x^2\, S_J^{\rm em}(x)/S_J(0)} = \frac{20\, C_{\rm leak}(e^x - 1)}{\pi x^3[1 + (x/2\pi)^2]}$
  - **New**: $\delta I_{\rm leak}/S_J(0) = \frac{2\, C_{\rm leak}}{\pi Q x^2}$, $Q > Q_{\rm min}(x) = \frac{20\, C_{\rm leak}}{\pi x^2\, S_J^{\rm em}(x)/S_J(0)} = \frac{20\, C_{\rm leak}(e^x - 1)}{\pi x^3[1 + (x/2\pi)^2]}$ (both forms are now algebraically identical; numerical values `20.81` at $x=2\pi$, `120.43` at $x=10$, `Conv/Delta = 4.46`, and apparent excess `0.541` at $Q=5, x=10$ are unaffected)
- **`SOLUTION.md` — `## Derivation`, Sec. 4, item 2**:
  - Clarified exact $1 - e^{-x}$ factor in the 1-pole UV ratio:
    $$\frac{I_{\rm 1-pole}(\Lambda)}{I_{\rm peak}} \simeq 1 + \frac{x(1 - e^{-x})}{2\pi^3 Q\,[1 + (x/2\pi)^2]}\,\frac{\Lambda}{k_B T}$$
    (matching the previous asymptotic when $e^{-x} \ll 1$, and matching `verify.py` to machine precision).
- **`verify.py` — Module 3**:
  - Removed the spurious factor `0.5` from `SJ_em_n(E)`, `SJ_fdt_em_n(E)`, and `SJ_abs_n(E)` (all now tend to `1.0` as $E \to 0^+$).
  - Added direct quadrature cross-checks verifying `SJ_em_n(w)` and `SJ_abs_n(w)` against the Sec. 1 continuum integrals divided by $S_J(0) = 2 G_0$ (`< 1e-11`).
  - Updated `peak_em_exc`, `peak_em_exc_alg`, and `d_peak` from `8.0 * np.pi**2` to `4.0 * np.pi**2`, asserting `0.0360053812` (`3.6005%`, and `0.9001%` at $\rho = 0.25$) and exact equality with `SJ_em_n(x_star) - SJ_fdt_em_n(x_star)`.
  - Verified the leakage integral $\int_0^\infty dE\, E\,[S_J^{\rm em}(E)/S_J(0)] = C_{\rm leak}$ (`< 1e-12`), updated `q_min = 20.0 * C_leak / (np.pi * x**2 * d_ap)`, and asserted algebraic equivalence with `20.0 * C_leak * (np.exp(x) - 1.0) / (np.pi * x**3 * (1.0 + (x / (2*np.pi))**2))` (`< 1e-12`).
  - Fixed the matching factor of 2 in the unnormalized 1-pole UV asymptotic (`asymp = peak + (x**2 / (2.0 * np.pi**3 * Q)) * Lam`, previously `4.0 * np.pi**3 * Q`), confirming unchanged ratios (`6.0758` numerical, `6.0566` asymptotic at $x=2\pi, Q=100, \Lambda/T=10^4$).

---

## 2. Additional Audit Fixes (Literature & Internal Consistency)

During full verification against all 14 downloaded arXiv papers (PDF + TeX source), the following secondary citation and consistency issues were also corrected (none of which affect the Protocol 1–3 numerical results):

1. **Averin & Pekola (2010, `arXiv:1003.2146`) equation numbers**: Corrected `Eq. (22)` $\to$ `Eq. (18)` (and `Eqs. (14), (18), (22)` $\to$ `Eqs. (14), (18)`) in `SOLUTION.md` and `verify.py`. The earlier draft cited the LaTeX label `\label{e22}` rather than the rendered equation number Eq. (18) in the published/arXiv paper.
2. **Karimi & Pekola (2021, `arXiv:2104.09238`) section numbers**: Corrected `Secs. II–IV` $\to$ `Secs. II–V` (inductance-modulation down-conversion is in Sec. V).
3. **Wang *et al.* (`arXiv:1910.09448`) bibliographic reference**: Removed the erroneous journal reference `Phys. Rev. B 101, 144505 (2020)` (which belongs to an unrelated paper) in `SOLUTION.md` and `verify.py`, citing `arXiv:1910.09448 (2020)` accurately.
4. **Full DOIs & arXiv metadata in `## Sources`**: Added verified DOIs for all published articles and noted the arXiv preprint title for Karimi *et al.* (`arXiv:1904.05041`, published as *Nat. Commun.* **11**, 367 (2020)).
5. **Non-equilibrium electron-phonon bath noise cross-check**: Added a Module 4 check in `verify.py` verifying that $5\Sigma\mathcal{V}k_B(T_{\rm on}^6 + T_{\rm base}^6)$ is exact at $T_{\rm on} = T_{\rm base}$ and agrees with the exact Pekola & Karimi (2018) Bose–Fermi integral to $1.69\%$ (`exact/GK = 0.9831`, slightly conservative) at $T_{\rm on} = 115.51\,\text{mK}, T_{\rm base} = 50\,\text{mK}$, and fixed a minor comment typo in `verify.py` (`115.54 mK` $\to$ `115.51 mK`).
6. **Prior Physics Commons submissions**: Updated `## Comparison with known results` to note Issue #14845 as the initial version of this solution (with 0 other independent submissions).
