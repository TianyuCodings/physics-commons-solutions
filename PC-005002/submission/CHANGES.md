# Revision Notes (`CHANGES.md`) — Response to Review of Issue #12911 (PC-005002)

This document itemizes every change made to [`SOLUTION.md`](file:///workspace/submission/PC-005002/SOLUTION.md) and [`verify.py`](file:///workspace/submission/PC-005002/verify.py) relative to the prior submission in `/workspace/files/PC-005002/previous/` in direct response to the three reviewer requests on Issue `#12911` (plus minor citation/equation-number audits).

---

## Request 1: Narrow Theorem 4 exclusion and incorporate `arXiv:1210.3020`

**Reviewer request**:
> Please withdraw or narrow the Theorem 4 exclusion: in your two-field $U(1)$ case with $m$ much smaller than $a$, the light mode has $\omega$ close to $k^2/(2a)$ for $m \ll k \ll a$ while the other mode stays near $2a$, so the bound at $k < m_{\min}$ does not rule out a single-light-mode quadratic regime and no second mode becomes light as $m_{\min}$ goes to $0$ (see also `arXiv:1210.3020`); what $G^{-1}(0,k) = k^2$ does exclude is quartic dispersion with a momentum-independent residue of $\pi$.

### Exact Old vs. New Claims & Equations
- **Withdrawn overclaim** (old `SOLUTION.md`, `## Result` item 4, `## Which open part`, Sec. 4 lines 186–187):
  - *Old*: Claimed Theorem 4 was a *"No-Go Exclusion of Single-Field Ghost Condensates"* ruling out a single-field quadratic-dispersion regime ($\gamma^2 k^4 \gg c_s^2 k^2$) from $\gamma^2 k^4/(c_s^2 k^2) \le (1-c_s^2)^2 (k/\tilde m_{\min})^2 < 1$ for $k < \tilde m_{\min}$, and erroneously claimed that *"driving $\tilde m_{\min} \to 0$ necessarily brings a second mode light and converts the Goldstone into a Type-B (complex Schrödinger) doublet"*.
  - *New* (`SOLUTION.md`, `## Result` item 4, `## Which open part`, Sec. 4.1–4.2, `## Comparison with known results`):
    1. **Narrowed theorem statement**: Retitled Theorem 4 to *"Exact Static Susceptibility and Local-EFT Bound in Multi-Field Relativistic Scalar (+ Spin-1) Models"*. The bound $\gamma^2 \le c_s^2(1-c_s^2)^2/\tilde m_{\min}^2$ holds inside the **local derivative-expansion regime** $k < \tilde m_{\min}$ (where $(\tilde M^2 + k^2)^{-1}$ expands locally in $k^2/\tilde m_{\min}^2$), proving $\gamma^2 k^4/(c_s^2 k^2) < 1$ for $k < \tilde m_{\min}$, while **what $G_{\pi\pi}^{-1}(0, k) = k^2$ strictly excludes across all $k$ is quartic dispersion $\omega_-^2 \simeq \gamma^2 k^4$ accompanied by a momentum-independent residue of $\pi$** (i.e., a canonical local $(\nabla^2\pi)^2$ ghost condensate with $G_{\pi\pi}^{-1}(0, k) = Z_t\gamma^2 k^4$ and constant $Z_-(k) = Z_t^{-1}$).
    2. **Explicit withdrawal of the "second mode becomes light" and "no single-light-mode quadratic regime" claims** (Sec. 4.2): Added a full analysis of the two-field $U(1)$ model with $m \equiv \tilde m_{\min} \ll a$, showing explicitly that:
       - The upper branch stays gapped at $\omega_+(0) = \sqrt{m^2 + 4a^2} \approx 2a$ even in the exact $m \to 0$ limit ($\omega_+(k) = \sqrt{k^2 + a^2} + a \ge 2a$, $\omega_-(k) = \sqrt{k^2 + a^2} - a \approx k^2/(2a)$): **no second mode becomes light as $\tilde m_{\min} \to 0$**.
       - Across the wide window $m \ll k \ll 2a$, the theory realizes a **single-light-mode quadratic dispersion regime** $\omega_-(k) \approx k^2/(2a) \ll \omega_+(k) \approx 2a$, matching Gwyn, Palma, Sakellariadou, and Sypsas (`arXiv:1210.3020`, Secs. 3.2 & 4.2, Eqs. (3.10), (3.28), (4.11)–(4.22), added as Source #6 and compared in `## Comparison with known results`).
       - In this regime, integrating out the heavy mode gives the spatially nonlocal inverse propagator $G_{\pi\pi}^{-1}(\omega, k) \simeq -\omega^2\frac{m^2+4a^2+k^2}{m^2+k^2} + k^2 \simeq -\frac{4a^2}{k^2}\omega^2 + k^2$, with a **momentum-dependent light-mode residue** $Z_-(k) = \frac{k^2 + m^2 - \omega_-^2}{\omega_+^2 - \omega_-^2} \simeq \frac{k^2 + m^2}{4a^2} \simeq \frac{k^2}{4a^2}$ (reproducing Eq. (3.28) of `arXiv:1210.3020`) and heavy-mode residue $Z_+(k) \simeq 1 - k^2/(4a^2)$, preserving $G_{\pi\pi}(0, k) = Z_-/\omega_-^2 + Z_+/\omega_+^2 = 1/k^2$ and $c_1(k, 1) = 4a^2/(k^2 + m^2) > 0$ identically.
       - Contrasted directly with Model 3 (spatial-gradient mixing $-M\vec h\cdot\nabla\pi$, outside Theorem 4's homogeneous $\nabla\bar\Phi^A = 0$ class), which yields momentum-independent IR residue $Z_-(k) = \frac{1}{2}(1 + M/\sqrt{M^2+4k^2}) \to 1$ and $G_{\pi\pi}^{-1}(0, k) = k^4/(k^2 + M^2) \simeq \gamma^2 k^4$.
- **New verification (`verify.py`, Part 4B)**:
  - Verified the two-field $U(1)$ model at $a = 1$, $m \in \{10^{-3}, 0\}$ across $k \in \{0.02, 0.05, 0.10\}$ (plus $m = 0$ analytic checks down to $k = 10^{-4}$ using cancellation-free formulas): at $m = 10^{-3}, k = 0.05$, $\omega_- = 1.249469 \times 10^{-3}$ (vs $k^2/(2a) = 1.25 \times 10^{-3}$), $\omega_+ = 2.00125$ ($\approx 2a$), $Z_- = 6.240799 \times 10^{-4}$ (vs $k^2/(4a^2) = 6.25 \times 10^{-4}$), $\max|G_{\pi\pi}(0,k)k^2 - 1| = 2.22 \times 10^{-16}$, and $c_1(k, 1) = 4a^2/(k^2+m^2)$ to $1.42 \times 10^{-16}$; contrasted against Model 3's $Z_-(k) \to 1$.

---

## Request 2: Present $1/(\sqrt{6}\gamma)$ as a conditional truncated-EFT estimate, not a tightened ghost-condensate cutoff

**Reviewer request**:
> Please present $1/(\sqrt{6}\gamma)$ as a conditional truncated-EFT estimate, not as a tightened ghost-condensate cutoff, in the summary and comparison sections: it needs $|a_2| \ll \gamma^2$ and $|\eta_6| \ll \gamma^4$, and your own Model 3 has $a_2 = +\gamma^2$ and $\eta_6 = -\gamma^4$ and satisfies $c_1(k,1) \ge 0$ beyond that momentum.

### Exact Old vs. New Claims & Numbers
- **Revised framing across all sections** (`SOLUTION.md`: `## Result` item 2, `## Which open part`, Sec. 1.4, Sec. 2.3, `## Verification` Part 2, `## Comparison with known results`):
  - *Old*: Called $k \le 1/(\sqrt{6}\gamma)$ *"Cutoff Tightening"*, *"strictly sharpening the minimal ghost-condensate UV momentum cutoff from the group-velocity bound $\Lambda_k \le \frac{1}{2\gamma}$ to $\Lambda_k \le \frac{1}{\sqrt{6}\gamma}$"*, and *"tightened momentum cutoff $\Lambda_k \le 1/(\sqrt{6}\gamma)$"* in the summary, `Which open part`, Derivation, and Comparison sections.
  - *New*: Removed all claims of an unconditional tightened UV cutoff. Explicitly labeled the benchmark of Sec. 1.4 as **Model 3** ($\tilde a_2 = +\gamma^2$, $\tilde\eta_6 = -\gamma^4$, $\tilde a_{2,4} = -2\gamma^4$), and stated explicitly in **Result**, **Which open part**, **Derivation (Sec. 2.3)**, **Verification**, and **Comparison with known results** that:
    - $k \lesssim \frac{1}{\sqrt{6}\gamma} \approx \frac{0.4082}{\gamma}$ is strictly a **conditional truncated-EFT estimate**, valid ONLY under the parametric assumptions $|\tilde a_2| \ll \gamma^2$ and $|\tilde\eta_6|, |\tilde a_{2,4}| \ll \gamma^4$ (plus weak coupling $g_3^2 |k|/\gamma^3 \ll 1$).
    - **Model 3** directly demonstrates why $1/(\sqrt{6}\gamma)$ is not an unconditional ghost-condensate cutoff: it has $\tilde a_2 = +\gamma^2$, $\tilde\eta_6 = -\gamma^4$, $\tilde a_{2,4} = -2\gamma^4$, giving $c_1(k, 1) = 1 - 5\gamma^2 k^2 + 13\gamma^4 k^4 - \dots = (1 - \gamma^2 k^2)^2/(1 + \gamma^2 k^2)^3 \ge 0$ well beyond $1/(\sqrt{6}\gamma)$ ($c_1(1/(\sqrt{6}\gamma), 1) = 150/343 \approx 0.4373 > 0$, $c_1(1/(2\gamma), 1) = 36/125 = 0.288 > 0$, touching zero only at $k = M = 1/\gamma$, with $v_g(k) < 1$ for all $k > 0$).
    - The unconditional content of Theorem 2 above $k = 1/(\sqrt{6}\gamma)$ is the mandatory positive lower bound on compensating higher-derivative operators $\tilde a_2 k^2 + (\tilde a_{2,4} - 15\tilde\eta_6) k^4 + \dots \ge 6\gamma^2 k^2 - 1 + \frac{(8\pi-21)g_3^2|k|}{128\pi\gamma^3} + 2\bar C_0\gamma^2 k^4 > 0$.
- **New verification (`verify.py`, Part 2E)**:
  - Replaced the old cutoff-ratio assertion with an explicit comparison between the conditional truncated-EFT estimate $1/(\sqrt{6}\gamma) = 0.408248/\gamma$ and Model 3's exact coefficients ($\tilde a_2 = +\gamma^2$, $\tilde\eta_6 = -\gamma^4$, $\tilde a_{2,4} = -2\gamma^4$), confirming $c_1(1/(\sqrt{6}\gamma), 1) = 150/343$, $c_1(1/(2\gamma), 1) = 36/125$, $c_1(1/\gamma, 1) = 0$, and $0 < v_g(k) < 1$ across $k \in [1/(\sqrt{6}\gamma), 10/\gamma]$.

---

## Request 3: State plainly that Theorem 3 excludes no Covariant Galileon parameter value or branch, and remove the graviton $G^{hh}$ application

**Reviewer request**:
> Please state plainly that Theorem 3 excludes no covariant Galileon parameter value or branch (it restricts off-shell four-derivative terms, which the second-order tree-level tensor equations do not contain), and either justify microcausality, passivity and UV decay for the graviton correlator $G^{hh}$, which is not a gauge-invariant local operator, or remove the graviton application.

### Exact Old vs. New Claims & Scope
- **Plain statement on Covariant Galileon exclusions** (`SOLUTION.md`: `## Result` item 3, `## Which open part`, Sec. 3.3, `## Verification` Part 3, `## Comparison with known results`):
  - *Old*: Claimed Theorem 3 *"constrains the graviton sector on all Cubic Galileon / Kinetic Gravity Braiding cosmologies and on the exact $c_T^2 = 1$ Covariant Galileon self-accelerating de Sitter attractor line $\beta = \frac{2}{3}\alpha$, $\alpha \in (-2, 0)$"* and applied near-luminal bounds to GW170817 ($c_T^2 = 1 - \epsilon$, $\epsilon \lesssim 10^{-15}$).
  - *New*: Stated **plainly** in every relevant section that **Theorem 3 excludes no Covariant Galileon parameter value $(c_2, c_3, c_4, c_5)$ and no Covariant Galileon cosmological branch**, because the Covariant Galileon equations of motion (`arXiv:0901.1314`; `arXiv:1007.2700`) are strictly second-order and contain zero four-derivative terms ($\eta_4 = \tilde a_1 = \tilde a_2 = 0$), which trivially satisfy Theorem 3 ($0 \ge 0$, $0 \ge 0$, $0 \le 0$). Clarified that Theorem 3 constrains only off-shell four-derivative higher-derivative EFT corrections beyond the second-order tree-level equations.
- **Complete removal of the graviton $G_R^{hh}$ application** (`SOLUTION.md`: `## Result`, Sec. 1.1, Sec. 3, `## Comparison with known results`; `verify.py` Part 3):
  - Removed all references to *"dressed graviton/gauge propagators"*, *"fixed-helicity tensor"*, *"tensor graviton $h_{ij}$"*, $c_T = 1$, $G_R^{hh}$, the $c_T^2 = 1$ Covariant Galileon line application, and the GW170817 $c_T^2 = 1 - \epsilon$ graviton bound.
  - Restricted Theorems 1–3 strictly to **Hermitian, gauge-invariant local scalar operators $\mathcal{O}$ of UV scaling dimension $\Delta < d/2$** on fixed / decoupling-limit ($M_{\rm Pl} \to \infty$) backgrounds, and explicitly explained why $G_R^{hh}$ is excluded (non-gauge-invariance and non-locality of $h_{ij}$ and its TT projection in dynamical gravity, $M_{\rm Pl}$-suppressed lightcone fluctuations per `arXiv:2502.04215` Sec. 9.3, and $\Delta_C = 3 > d/2$ UV growth for the gauge-invariant linearized Weyl tensor).
  - Replaced `verify.py` Part 3C–3D with (i) explicit symbolic verification that second-order tree-level Covariant Galileon equations ($\eta_4 = \tilde a_1 = \tilde a_2 = 0$) trivially saturate Theorem 3, and (ii) rigorous near-luminal **scalar** ($c_s^2 = 1 - \epsilon$) off-shell suppression checks.

---

## Additional Technical Audits Fixed During Revision

1. **Near-luminal scalar scaling with 6-derivative operators (Sec. 3.2 & `verify.py` Part 3C)**:
   - Corrected the $c_s^2 = 1 - \epsilon$ derivation to include the exact shift $c_3(0, 1)/Z_t = -\delta_{4,s} - \epsilon\beta_{\rm off} + \mathcal{O}(\epsilon\delta_{4,s}, \epsilon^2)$ (verifying symbolically that $C_{\rm LI} = -\eta_4$ cancels out at $\mathcal{O}(\epsilon)$) and to retain generic $\mathcal{O}(1/\Lambda_{\rm UV}^4)$ 6-derivative contributions to $c_3(k, 1)$. Evaluating at $k = \epsilon^{1/4}\Lambda_{\rm UV}$ yields the unconditional bound $|\beta_{\rm off}| = \mathcal{O}(\epsilon^{1/4}/\Lambda_{\rm UV}^2)$ without truncating 6-derivative operators; we also proved symbolically and numerically that Lorentz-invariant 6-derivative operators $(-\omega^2 + k^2)^3$ contribute identically zero to $c_3(k, 1)$, tightening the bound to $\mathcal{O}(\sqrt{\epsilon}/\Lambda_{\rm UV}^2)$ whenever boost-breaking 6-derivative terms in $c_3$ are suppressed.
2. **Signed $k^4$ notation & $C_{\rm LI}$ identification in Theorem 3 (Sec. 3)**:
   - Replaced the confusingly squared symbol $\gamma^2$ (for a signed coefficient) in Theorem 3 with $\eta_4 \in \mathbb{R}$, and replaced $\tilde a_1 = C_0 Z_t$ with $\tilde a_1 = -\eta_4 = C_{\rm LI} \ge 0$ (accounting for both contact terms $\bar C_0$ and Lorentz-invariant $(\Box\pi)^2$ EFT operators).
3. **Verified arXiv section/equation numbers & bibliography**:
   - Updated section/equation references to match the inspected arXiv TeX sources: `arXiv:2512.10843` (Secs. 3, 6, 8, 9; Eqs. (6.9), (8.13)–(8.14), (9.1), (9.15)) and `arXiv:2502.04215` (Secs. 6.2, 9.3; Eqs. (6.18)–(6.20), (6.37)).
   - Added `arXiv:1210.3020` (Gwyn, Palma, Sakellariadou, and Sypsas, JCAP 04 (2013) 004) to `## Sources` and `## Comparison with known results`.
   - Fixed author initial for `arXiv:2502.19616` (`D. McLoughlin`, verified from `dSCaus_app.tex`) and fixed a comment typo (`g_L^2/M_V^2` $\to$ `g_L/M_V`) in `verify.py` Part 4C.
