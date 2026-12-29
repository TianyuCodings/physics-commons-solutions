# PC-8185: On-resonance scaling of thermal rate suppression under vibrational strong coupling

# PC-8185 (PC-008185): On-Resonance Scaling of Thermal Rate Suppression under Vibrational Strong Coupling

## Result

We establish rigorous theoretical no-go theorems for **both** competing collective microscopic rate theories referenced in PC-8185 directly on their own published Hamiltonians—without requiring wet-lab measurements—and derive exact quantitative identifiability and experimental-design bounds on the published 1-phenyl-2-trimethylsilylacetylene (PTA) desilylation data ($\nu_{\mathrm{Si-C}} \approx 860\text{ cm}^{-1}$):

1. **Exact No-Go Theorem for the 2026 Macroscopic Condensation Theory (Mondal, Montillo Vega & Huo, *Nat. Commun.* 17, 8592, 2026):**
   Directly for the authors' own Tavis–Cummings Hamiltonian Eq. (1) (even *without* invoking dipole self-energy or counter-rotating terms), we prove the exact global operator inequality
   $$\hat{H}_{\mathrm{TC}} \ge \hbar E_1 \left(\hat{a}^\dagger \hat{a} + \sum_{n=1}^N \hat{\sigma}_n^\dagger \hat{\sigma}_n\right),$$
   where $E_1$ is the exact lowest single-excitation polariton eigenvalue, and $E_1 > 0$ (hence $\hat{H}_{\mathrm{TC}} \ge 0$ strictly) whenever $\eta \equiv \omega_c^{-1}\sum_{n=1}^N g_n^2/\omega_n < 1$. For PTA ($\eta_{\mathrm{iso}} = 0.00318$, $\eta_{\mathrm{hom}} = 0.00954 \ll 1$), every state in every excitation sector $M$ has $\langle \hat{H}_{\mathrm{TC}}\rangle \ge M\hbar E_1 > 0 > \mathcal{F}_0 = -N k_B T \ln(1 + e^{-\beta\hbar\omega_0})$, **strictly forbidding** the negative-energy pure-state condensation criterion Eqs. (38)–(40). We isolate **six** distinct mathematical failures in Mondal et al. (2026):
   - **(i) Collective Schrieffer–Wolff breakdown:** The true expansion parameter on the bright mode is $\Lambda_{\mathrm{coll}} = \sqrt{\sum_n (g_n/\delta_n)^2}$, which equals $\Omega_R/(2|\delta_0|) = 28.0\text{–}84.0 \gg 1$ in the homogeneous case ($|\delta_0| = 1\text{–}3\text{ cm}^{-1}$, $\Omega_R = 168.0\text{ cm}^{-1}$) and $\Lambda_{\mathrm{coll}}(\varepsilon) = \Omega_R / [\sqrt{2}(2\pi)^{1/4}\sqrt{\sigma\varepsilon}] \approx 49.9 \gg 1$ independently of $N$ in the disordered case ($\varepsilon = 0.01\text{ cm}^{-1}$ in `Smontillo/BCS_VSC/BCS.py`), generating an unphysical $1/\delta_0$ pole that overestimates exact Dicke energy lowering by $27.6\times$–$83.8\times$. In `BCS.py`, enforcing the perturbative regime ($\varepsilon = 1\text{ cm}^{-1}$, $\max|\lambda_n| = 0.18$) collapses $\max|\Delta_n|$ to $0.016\text{ cm}^{-1} \ll k_B T$, whereas shrinking $\varepsilon \to 0.001\text{ cm}^{-1}$ drives $\max|\Delta_n|$ to $19{,}831\text{ cm}^{-1}$ and crashes the variational energy $121{,}780\text{ cm}^{-1}$ below the exact Tavis–Cummings lower bound.
   - **(ii) Sign inversion between Eq. (14) and Eq. (55):** The exact second-order Schrieffer–Wolff interaction $+\sum_{n\ne m} G_{nm}\hat{\sigma}_n^\dagger \hat{\sigma}_m$ with $G_{nm} > 0$ for $\delta_n = \omega_n - \omega_c > 0$ is *repulsive* for red-detuned cavities ($\omega_c < \omega_0$); Eq. (55) flips the sign to $-\sum_{n\ne m} G_{nm} u_n v_m^* u_m^* v_n$ and Eqs. (32), (36), (40), (46), (52) insert $|\omega_0-\omega_c|$, manufacturing symmetric energy lowering on both sides of resonance.
   - **(iii) Exact equilibrium & constrained-$\bar{n}$ phase diagrams:** The exact Hepp–Lieb canonical free energy of Eq. (1) is strictly convex in $y^2$ with unique minimum at $y = 0$ (no condensation of any order) whenever $\sum_n \frac{g_n^2}{\omega_n\omega_c}\tanh(\beta\hbar\omega_n/2) \le 1$, requiring $\Omega_{R,\mathrm{crit}}^{\mathrm{HL}} = 1747.3\text{ cm}^{-1}$ for PTA ($10.4\times$–$18.0\times$ above Thomas 2020's maximum splitting) and $5940.0\text{ cm}^{-1}$ for Ebbesen's C–H NMR mode ($41.3\times$–$71.6\times$ above experiment). Even with an artificially conserved excitation number $\bar{n}$ (Eastham–Littlewood grand-canonical threshold), condensation requires excitation fraction $p_{\mathrm{EL}} = 0.480\text{–}0.493$ for PTA ($31\times$ above thermal $p_{\mathrm{th}} = 0.0155$) and $8.1\times 10^5\times$ above thermal for C–H ($2970\text{ cm}^{-1}$).
   - **(iv) Orientational-disorder double counting:** Substituting $\Omega_R = \sqrt{3}\Omega_R^{\exp}$ into the aligned gap formula Eq. (32) overcounts the isotropic rank-1 interaction eigenvalue by $3\times$ ($\mathbb{E}[\cos^2\varphi] = 1/3$) and the sign-aligned mean gap by $4\times$ ($\mathbb{E}[|\cos\varphi|]^2 = 1/4$).
   - **(v) Exact on-resonance scaling contradiction (Eq. 51):** At exact resonance ($\omega_c = \omega_0$), homogeneous Eq. (46) diverges ($k/k_0 \to 0$, $\Omega_{\mathrm{crit}} \to 0$), while Mondal et al.'s inhomogeneously broadened Eq. (51) exhibits **no threshold** and scales by Laplace's method as a stretched exponential $-\ln(k/k_0) \sim \frac{3}{2}(c/\sigma)^{2/3} \propto (\Omega_R^{\exp})^{4/3}$ (effective exponent $1.39\text{–}1.58$), **not** $-\Omega^2$.
   - **(vi) Internal contradictions on PTA (Eqs. 49 & 52):** Combining Eq. (40) with Eq. (52) implies a **detuning-independent forbidden gap** $k/k_0 \notin (r_{\max}, 1)$ with $r_{\max}(\beta\hbar\omega_0) = \exp[-(1+\beta\hbar\omega_0)e^{-\beta\hbar\omega_0/2}] = 0.5238$ for PTA ($0.5162$ at Fig. 2's $850\text{ cm}^{-1}, 300\text{ K}$). Thomas et al. (2020)'s lowest point ($55\text{ cm}^{-1}, k/k_0 = 0.667$) lies strictly inside this forbidden gap (at Fig. 2's $|\delta_0| = 3\text{ cm}^{-1}$, $\Omega_{\mathrm{crit}}^{\exp} = 65.07\text{ cm}^{-1} > 55\text{ cm}^{-1}$), so enforcing Eq. (52)'s Heaviside step degrades the PTA RMSE from $0.0496$ to $0.0967$ (linear) / $0.1414$ (log-MLE). Moreover, Eq. (49) ($\Delta(\Delta G^\ddagger) \approx -k_B T \ln(1-X)$) becomes undefined/complex for $\Omega_R^{\exp} \ge 80.02\text{ cm}^{-1}$ (Fig. 2 parameters) / $81.25\text{ cm}^{-1}$ (PTA $860\text{ cm}^{-1}, 298.15\text{ K}$).

2. **Exact Bright–Dark Decomposition & Scaling Theorem for the 2025/2026 Spectator-Mode FGR Rate Theory (Vega, Ying & Huo, *JACS* 147, 19727, 2025; Ying et al., *ARPC* 77, 201, 2026):**
   Directly on their exact Pauli–Fierz harmonic-spectator Hamiltonian, we prove via the Sherman–Morrison resolvent that for arbitrary spectator–reaction couplings $\{C_j\}$ and dipole angles $\{\varphi_j\}$,
   $$J_{\mathrm{eff}}^{\mathrm{exact}}(\omega; \Omega_R) = (1 - f_{\mathrm{bright}}) J_0(\omega) + f_{\mathrm{bright}} J_{\mathrm{bright}}(\omega; \Omega_R), \qquad f_{\mathrm{bright}} = \frac{(\sum_{j=1}^N C_j \cos\varphi_j)^2}{(\sum_{j=1}^N C_j^2)(\sum_{j=1}^N \cos^2\varphi_j)} \in [0, 1],$$
   implying $1 - k(\Omega_R)/k_0 \le f_{\mathrm{bright}}(1 - k_D/k_0) \le f_{\mathrm{bright}}$. For any exchangeable, sign-symmetric (unpolarized) orientational distribution, we prove the **exact finite-$N$ identity** $\mathbb{E}[f_{\mathrm{bright}}] = 1/N$ for *every* coupling vector $\mathbf{c} \ne 0$ (verified numerically to persist as $\le \mathcal{O}(1/N)$ under inhomogeneous frequency disorder). Even for perfectly aligned dipoles ($\cos\varphi_j \equiv 1$), $f_{\mathrm{bright}} = N_{\mathrm{eff}}/N$ where $N_{\mathrm{eff}} = (\sum_j C_j)^2/\sum_j C_j^2 = \mathcal{O}(1)$ for intramolecular or short-range $r^{-3}$ couplings. Thus macroscopic isotropic thermal VSC yields $1 - k/k_0 \le \mathcal{O}(1/N) \sim 10^{-12}\text{–}10^{-6}$ at all $\Omega_R$. Even in the idealized $f_{\mathrm{bright}} = 1$ limit, we derive exact on-resonance asymptotics showing that $k_{\mathrm{bright}}(\Omega_R)$ obeys a **lineshape-dependent scaling**:
   - **Gaussian $\mathcal{A}_0$ (width $\sigma_0$):** $I_G(\Omega_R) = \Lambda\omega_0[\kappa/\Omega_R^2 + \gamma_m(4\sigma_0^2 + \kappa^2)/\Omega_R^4 + \mathcal{O}(\Omega_R^{-6})]$, producing an intermediate **$1/\Omega_R^4$ regime** in high-$Q$ cavities ($\kappa \ll \gamma_m, \sigma_0$) below $\Omega_\times = \sqrt{\gamma_m(4\sigma_0^2+\kappa^2)/\kappa}$ before crossing over to $1/\Omega_R^2$;
   - **Lorentzian $\mathcal{A}_0$ (HWHM $\gamma_0$):** $I_L(\Omega_R) = \Lambda\omega_0(\kappa + 2\gamma_0)/\Omega_R^2 + \mathcal{O}(\Omega_R^{-4})$, preserving $1/\Omega_R^2$ even as $\kappa \to 0$;
   - **Two-point bound for floored Lorentzian-denominator fits** $f(\Omega) = c_0 + (1-c_0)/(1+b\Omega^2)$: $f(\Omega_2) \ge y_1 / [y_1 + (1-y_1)(\Omega_2/\Omega_1)^2]$, forcing $f(97) \ge 0.3917$ whenever $f(55) = 0.667$ (vs observed $0.231$).

3. **Exact Quantitative Re-Analysis & Minimax Experimental-Design Numerical Bounds for PTA:**
   - Across the digitized 6-point Thomas et al. (2020) PTA series ($\Omega_R^{\exp} \in [55, 97]\text{ cm}^{-1}$), all smooth phenomenological models achieve log-RMSE between $10.10\%$ and $13.78\%$—**below** the $17\%$ $\Delta f$-vs-$\Delta\mathrm{FSR}$ readout discrepancy and comparable to the $12.5\%$ ($\Delta T = 1\text{ K}$) thermal-drift error measured in *RSC Advances* (2026). The exact minimax GLRT SNR between clamped $1/\Omega^2$ (`P2`), exact PTA-Gaussian VYH (`VG`), and thresholded $\exp(-a\Omega^2)$ (`CT`) on Thomas (2020) at $\sigma_{\ln k} = 10\%$ is only $1.56\sigma\text{–}1.75\sigma$ ($3.11\sigma\text{–}4.14\sigma$ even on $M=8\text{–}10$ points spanning $[55, 115]\text{ cm}^{-1}$).
   - **Minimum splitting range & precision bounds (for a future cavity-independent wet-lab experiment):** Achieving symmetric $5\sigma$ separation between $1/\Omega^2$ (`P2`) and thresholded $\exp(-a\Omega^2)$ (`CT`) with $M = 10$ uniform splittings from $\Omega_{\min} = 55\text{ cm}^{-1}$ requires $\Omega_{\max} \ge \mathbf{107\text{ cm}^{-1}}$ at $\sigma_{\ln k} = 5\%$, **$\ge 128\text{ cm}^{-1}$** at $\sigma_{\ln k} = 10\%$, and **$\ge 145\text{ cm}^{-1}$** at $\sigma_{\ln k} = 15\%$ (for $M = 6$: $112, 136, 159\text{ cm}^{-1}$; for $M = 15$: $103, 122, 137\text{ cm}^{-1}$). Resolving a nonzero bare-reaction floor $c_0 = k_D/k_0 \in \{0.05, 0.10, 0.15\}$ from unfloored $1/\Omega^2$ at $5\sigma$ ($M=10$, $\sigma_{\ln k}=10\%$) requires $\Omega_{\max} \ge \{166, 112, 96\}\text{ cm}^{-1}$. Testing a threshold jump at $\Omega_c \approx 50\text{ cm}^{-1}$ requires $\Omega_{\min} \le 35\text{ cm}^{-1}$ (any grid with $\Omega_{\min} \ge 55\text{ cm}^{-1}$ has $\mathrm{SNR} = 0$).
   - **Detuning-control diagnostic:** Achieving $\le 5\%$ ($\le 10\%$) rate error at $\Omega_R^{\exp} = 97\text{ cm}^{-1}$ requires $\sigma_\delta \le \mathbf{0.105\text{ cm}^{-1}}$ ($\mathbf{0.211\text{ cm}^{-1}}$) under condensation Eq. (46) ($|\delta_0|=3\text{ cm}^{-1}$), versus $|\delta| \le \mathbf{9.17\text{–}13.50\text{ cm}^{-1}}$ ($\mathbf{14.01\text{–}18.45\text{ cm}^{-1}}$) under resonant VYH—an **$87\times$–$128\times$ diagnostic contrast**.

## Claim

partial result

## Which open part

PC-8185 asks: *"How does the ratio $k/k_0$ of the in-cavity rate to the rate of an otherwise identical uncoupled sample depend on $\Omega$ when the cavity stays on resonance?"*, specifically contrasting the $k \propto 1/\Omega^2$ rate-theory prediction (Vega–Ying–Huo 2025 / ARPC 2026) against the thresholded $\ln(k/k_0) \propto -\Omega^2$ condensation prediction (Mondal–Montillo Vega–Huo 2026) and asking which form, if either, holds over a wider $\Omega$ range than the published $55\text{–}115\text{ cm}^{-1}$ PTA series with controlled detuning and cavity-independent readout.

- **Resolved here (theoretical & quantitative-design parts):**
  1. Rigorous proof that **neither** proposed collective microscopic theory sustains its predicted macroscopic on-resonance scaling law in an unpumped, isotropic thermal Fabry–Pérot cavity: both fail mathematically on their own published Hamiltonians (the 2026 condensation theory via exact positivity/variational violation, collective Schrieffer–Wolff divergence, sign inversion, and exact Hepp–Lieb/Eastham–Littlewood thresholds; the 2025/2026 FGR theory via exact finite-$N$ bright–dark $1/N$ dilution, plus lineshape-dependent $1/\Omega^4$ crossover and a strict $k_D/k_0$ floor even at $f_{\mathrm{bright}} = 1$).
  2. Exact internal audit of the published PTA comparisons (forbidden gap $(0.524, 1)$ in Eq. 52, complex-log pole at $80.0\text{ cm}^{-1}$ in Eq. 49, stretched-exponential $\Omega^{4/3}$ asymptotics of Eq. 51, two-point lower bound $f(97) \ge 0.3917$ for anchored Lorentzian VYH).
  3. Exact minimax numerical bounds on $(\Omega_{\min}, \Omega_{\max}, M, \sigma_{\ln k}, \sigma_\delta)$ required for a future cavity-independent wet-lab experiment to empirically separate the phenomenological forms ($1/\Omega^2$, floored VYH, thresholded $\exp(-a\Omega^2)$, $\exp(-\tilde{a}\Omega^{4/3})$, and null $k/k_0 = 1$).
- **Still open (experimental part):** Performing the actual wet-lab kinetic measurement of PTA desilylation (or an analogous VSC reaction) with matched solvent/concentration/temperature, controlled detuning, and a non-optical readout (e.g., inline NMR, GC-MS, or HPLC in a continuous-flow cavity) spanning $\Omega \lesssim 35\text{ cm}^{-1}$ through $\Omega \gtrsim 130\text{–}170\text{ cm}^{-1}$ to determine empirically whether any genuine non-null suppression survives after eliminating optical/pathlength artifacts (as recently found null for urethane addition by Simpkins & Michon, May 2026) and, if so, what empirical curve it follows.

## Derivation

### 1. Exact No-Go Theorem for the 2026 Macroscopic Condensation Theory

Mondal, Montillo Vega & Huo (*Nat. Commun.* 17, 8592, 2026, Eq. 1) model $N$ two-level molecular vibrations coupled to a single cavity mode via the Tavis–Cummings Hamiltonian:
$$\hat{H}_{\mathrm{TC}} = \sum_{n=1}^N \hbar\omega_n \hat{\sigma}_n^\dagger \hat{\sigma}_n + \hbar\omega_c \hat{a}^\dagger \hat{a} + \sum_{n=1}^N \hbar g_n \left(\hat{\sigma}_n^\dagger \hat{a} + \hat{a}^\dagger \hat{\sigma}_n\right), \qquad \omega_n, \omega_c > 0,\ g_n \in \mathbb{R}. \tag{1}$$
Note that $\hat{H}_{\mathrm{TC}}$ commutes with the total excitation number $\hat{N}_{\mathrm{exc}} \equiv \hat{a}^\dagger \hat{a} + \sum_{n=1}^N \hat{\sigma}_n^\dagger \hat{\sigma}_n$.

#### Theorem 1.1 (Exact Global Operator Lower Bound & Positivity of $\hat{H}_{\mathrm{TC}}$)
*Let $E_1$ be the smallest eigenvalue of the $(N+1)\times(N+1)$ single-excitation Hamiltonian matrix $H^{(1)} = \begin{pmatrix} \omega_c & \mathbf{g}^T \\ \mathbf{g} & \mathrm{diag}(\omega_n) \end{pmatrix}$, which satisfies $E_1 < \min(\omega_c, \min_n \omega_n)$ and the secular equation $\omega_c - E_1 = \sum_{n=1}^N \frac{g_n^2}{\omega_n - E_1}$. Then on the full many-body Hilbert space $(\mathbb{C}^2)^{\otimes N} \otimes L^2(\mathbb{R})$, for arbitrary $N \ge 1$, arbitrary frequency disorder $\{\omega_n > 0\}$, and arbitrary couplings $\{g_n\}$:*
$$\hat{H}_{\mathrm{TC}} \ge \hbar E_1 \, \hat{N}_{\mathrm{exc}}. \tag{2}$$
*Moreover, defining $\eta \equiv \frac{1}{\omega_c}\sum_{n=1}^N \frac{g_n^2}{\omega_n}$, one has $E_1 > 0$ (and hence $\hat{H}_{\mathrm{TC}} \ge 0$ strictly, with unique ground state $|0\rangle$ of energy $0$) if and only if $\eta < 1$.*

**Proof.** Define $\hat{B} \equiv \sqrt{\omega_c - E_1}\,\hat{a} + \frac{1}{\sqrt{\omega_c - E_1}}\sum_{n=1}^N g_n \hat{\sigma}_n$. Expanding $\hat{B}^\dagger \hat{B} \ge 0$ gives the exact operator identity:
$$\hat{H}_{\mathrm{TC}} - \hbar E_1 \hat{N}_{\mathrm{exc}} = \hbar \hat{B}^\dagger \hat{B} + \hbar\sum_{n=1}^N (\omega_n - E_1)\hat{\sigma}_n^\dagger \hat{\sigma}_n - \frac{\hbar}{\omega_c - E_1}\left(\sum_{n=1}^N g_n \hat{\sigma}_n^\dagger\right)\left(\sum_{m=1}^N g_m \hat{\sigma}_m\right). \tag{3}$$
For any state $|\psi\rangle$, let $|\phi_n\rangle \equiv \sqrt{\omega_n - E_1}\,\hat{\sigma}_n|\psi\rangle$. By the Cauchy–Schwarz inequality in Hilbert space,
$$\left\|\sum_{n=1}^N g_n \hat{\sigma}_n |\psi\rangle\right\|^2 = \left\|\sum_{n=1}^N \frac{g_n}{\sqrt{\omega_n - E_1}} |\phi_n\rangle\right\|^2 \le \left(\sum_{n=1}^N \frac{g_n^2}{\omega_n - E_1}\right) \sum_{n=1}^N \|\phi_n\|^2 = (\omega_c - E_1) \langle\psi|\sum_{n=1}^N (\omega_n - E_1)\hat{\sigma}_n^\dagger \hat{\sigma}_n |\psi\rangle, \tag{4}$$
where the last equality uses the secular equation. Substituting Eq. (4) into Eq. (3) yields $\langle\psi|\hat{H}_{\mathrm{TC}} - \hbar E_1 \hat{N}_{\mathrm{exc}}|\psi\rangle \ge \hbar\|\hat{B}|\psi\rangle\|^2 \ge 0$. Since $f(E) \equiv \omega_c - E - \sum_n g_n^2/(\omega_n - E)$ is strictly decreasing on $(-\infty, \min_n \omega_n)$ with $f(0) = \omega_c(1 - \eta)$, we have $E_1 > 0 \iff \eta < 1$. $\square$

In the homogeneous case ($\omega_n = \omega_0$, $\sum_n g_n^2 = \Omega_{\mathrm{eff}}^2/4$, $\delta_0 = \omega_0 - \omega_c$), $E_1$ is the exact lower-polariton frequency
$$\omega_- = \frac{\omega_0 + \omega_c}{2} - \frac{1}{2}\sqrt{\delta_0^2 + \Omega_{\mathrm{eff}}^2}, \tag{5}$$
and $\eta = \Omega_{\mathrm{eff}}^2 / (4\omega_0 \omega_c)$. For PTA ($\omega_0 = \omega_c = 860\text{ cm}^{-1}$, $\Omega_R^{\exp} = 97\text{ cm}^{-1}$), $\eta_{\mathrm{iso}} = 0.00318$ (and $\eta_{\mathrm{hom}} = 0.00954$ even with MMVH's aligned $\Omega_R = \sqrt{3}\Omega_R^{\exp} = 168.01\text{ cm}^{-1}$).

**Immediate variational contradiction with Mondal et al. (2026) Eqs. (36)–(40):** Mondal et al. compare the pure-state energy $\widetilde{\mathcal{F}}_0 = \bar{\mathcal{E}} - T \ln 1 = \bar{\mathcal{E}}$ of their condensate ansatz $|\widetilde{0}\rangle$ against the normal thermal free energy $\mathcal{F}_0 = -N k_B T \ln(1 + e^{-\beta\hbar\omega_0}) < 0$ (Eq. 34), imposing $\bar{\mathcal{E}} < \mathcal{F}_0 < 0$ (Eq. 38) to obtain their condensation threshold $\hbar\Omega_R^2 > 4|\omega_0-\omega_c|(\hbar\omega_0 + k_B T)$ (Eq. 40). By Theorem 1.1, however, **no** quantum state of $\hat{H}_{\mathrm{TC}}$ can have negative energy when $\eta < 1$: in every excitation sector $M$,
$$\langle\Psi|\hat{H}_{\mathrm{TC}}|\Psi\rangle \ge M\hbar E_1 > 0 > \mathcal{F}_0.$$
Even relative to the uncoupled excited energy $M\hbar\omega_0$, the maximum possible energy lowering per excitation in $\hat{H}_{\mathrm{TC}}$ is bounded by $\hbar(\omega_0 - \omega_-) \le \hbar\Omega_{\mathrm{eff}}/2$ (at $\delta_0 = 0$), whereas Mondal et al. Eq. (36) claims $\Delta\varepsilon_{\mathrm{MMVH}} = \hbar\Omega_R^2/(4|\delta_0|)$, which exceeds the exact bound by a factor $\sim \Omega_R/(2|\delta_0|)$ ($27.6\times$ at $|\delta_0| = 3\text{ cm}^{-1}$, $83.8\times$ at $|\delta_0| = 1\text{ cm}^{-1}$, and $+\infty$ as $|\delta_0| \to 0$).

#### Proposition 1.2 (Origin of the Contradiction: Collective SW Breakdown, Sign Inversion, and Dipole Double Counting)
1. **Collective Schrieffer–Wolff parameter:** With generator $\hat{S} = \sum_{n=1}^N \lambda_n (\hat{\sigma}_n^\dagger \hat{a} - \hat{\sigma}_n \hat{a}^\dagger)$ and $\lambda_n = g_n/\delta_n$ ($\delta_n = \omega_n - \omega_c$), the collective operator norm on the bright mode is governed not by $\max_n |\lambda_n| \sim N^{-1/2}$, but by
   $$\Lambda_{\mathrm{coll}} = \sqrt{\sum_{n=1}^N \lambda_n^2}. \tag{6}$$
   In the homogeneous case, $\Lambda_{\mathrm{coll}} = \Omega_R/(2|\delta_0|)$, and the perturbative series $\omega_\pm = \frac{\omega_0+\omega_c}{2} \pm \frac{\delta_0}{2}\sqrt{1 + \Omega_R^2/\delta_0^2}$ converges only in the dispersive regime $|\delta_0| > \Omega_R$ ($\Lambda_{\mathrm{coll}} < 1/2$). In the near-resonant VSC regime ($|\delta_0| = 1\text{–}3\text{ cm}^{-1}$, $\Omega_R = 168\text{ cm}^{-1}$), $\Lambda_{\mathrm{coll}} = 28.0\text{–}84.0 \gg 1$, so truncating $e^{\hat{S}}\hat{H}_{\mathrm{TC}}e^{-\hat{S}}$ at 2nd order creates a spurious $1/\delta_0$ pole driving the spectrum to $-\infty$.
   In the Gaussian-disordered case ($\omega_n \sim \mathcal{N}(\omega_0, \sigma^2)$ with cutoff $|\omega_n - \omega_c| > \varepsilon$ at $\omega_c = \omega_0$, as implemented in `Smontillo/BCS_VSC/BCS.py`),
   $$\Lambda_{\mathrm{coll}}(\varepsilon) = \sqrt{N g_0^2 \cdot \frac{2}{\sqrt{2\pi}\sigma}\int_\varepsilon^\infty \frac{e^{-x^2/(2\sigma^2)}}{x^2}\,dx} = \frac{\Omega_R}{\sqrt{2}(2\pi)^{1/4}\sqrt{\sigma\varepsilon}}\left[1 + \mathcal{O}(\varepsilon/\sigma)\right], \tag{7}$$
   which is **independent of $N$** and diverges as $\varepsilon^{-1/2}$: at MMVH's `BCS.py` parameters ($\Omega_R = 50\text{ cm}^{-1}$, $\sigma = 20\text{ cm}^{-1}$, $\varepsilon = 0.01\text{ cm}^{-1}$), $\Lambda_{\mathrm{coll}} = 49.93 \gg 1$ for *all* $N$ (including $N = 10^7$).
2. **Sign inversion between Eq. (14) and Eq. (55):** Evaluating $\frac{1}{2}[\hat{S}, \hat{V}]$ explicitly gives, in the $n_{\mathrm{ph}} = 0$ projection (which itself discards the resonant $50\%$ photonic fraction $\langle \hat{a}^\dagger \hat{a}\rangle \approx M/2$ at $\delta_0 = 0$),
   $$\hat{\mathcal{H}}_{\mathrm{SW}}^{(2)} = \sum_{n=1}^N \hbar\left(\omega_n + \frac{g_n^2}{\delta_n}\right)\hat{\sigma}_n^\dagger \hat{\sigma}_n \mathbf{+} \sum_{n\ne m} G_{nm} \hat{\sigma}_n^\dagger \hat{\sigma}_m, \qquad G_{nm} = +\frac{\hbar}{2} g_n g_m\left(\frac{1}{\delta_n} + \frac{1}{\delta_m}\right), \tag{8}$$
   matching Mondal et al. Eqs. (14)–(16). Its exact expectation value in $|\widetilde{0}\rangle = \prod_n (u_n + v_n \hat{\sigma}_n^\dagger)|0\rangle$ is $\sum_n \hbar\widetilde{\omega}_n |v_n|^2 \mathbf{+} \sum_{n\ne m} G_{nm} u_n v_n^* u_m^* v_m$. In Eq. (55), Mondal et al. invert this $+$ sign to a $-$ sign (and write $|\omega_0-\omega_c|$ in Eqs. 32, 36, 40, 46, 52), converting a repulsive interaction ($G_{nm} > 0$, $\delta_0 > 0$, upper polariton) into a symmetric apparent energy lowering on both sides of resonance.
3. **Orientational-disorder overcounting:** For 3D isotropic dipoles $g_n = g_c \cos\varphi_n$ ($\cos\varphi_n \sim \mathrm{Uniform}[-1,1]$), $\Omega_R^{\exp} = 2\sqrt{\sum_n g_n^2} = 2\sqrt{N}g_c/\sqrt{3}$, so $N g_c^2 = \frac{3}{4}(\Omega_R^{\exp})^2$. Substituting this boosted $N g_c^2$ into the *aligned* gap formula Eq. (32) ignores the $\cos\varphi_n \cos\varphi_m$ factor in $G_{nm}$: the actual rank-1 eigenvalue of $G_{nm}$ is proportional to $\sum_n g_n^2 = \frac{1}{3} N g_c^2 = \frac{1}{4}(\Omega_R^{\exp})^2$ ($3\times$ smaller), and even if $u_m v_m$ aligns in sign with $\cos\varphi_m$, $\mathbb{E}[|\Delta_n|]$ carries $\mathbb{E}[|\cos\varphi|]^2 = \frac{1}{4}$ ($4\times$ smaller than Eq. 46).

#### Theorem 1.3 (Exact Equilibrium & Constrained-$\bar{n}$ Phase Diagrams of $\hat{H}_{\mathrm{TC}}$)
1. **Unconstrained thermal equilibrium ($\mu = 0$, Hepp–Lieb 1973):** In the thermodynamic limit $N \to \infty$ at fixed $\sum_n g_n^2$, the exact canonical free energy per molecule of Eq. (1) is $f_{\mathrm{TC}}(T) = \min_{y \ge 0} \Phi(y)$ with
   $$\Phi(y) = \hbar\omega_c y^2 + \frac{1}{N}\sum_{n=1}^N \left\{ \frac{\hbar\omega_n}{2} - \frac{1}{\beta}\ln\left[2\cosh\!\left(\frac{\beta\hbar}{2}\sqrt{\omega_n^2 + 4 N g_n^2 y^2}\right)\right] \right\}. \tag{9}$$
   Differentiating with respect to $x \equiv y^2 \ge 0$ gives
   $$\frac{d\Phi}{dx} = \hbar\omega_c - \frac{1}{N}\sum_{n=1}^N \frac{N\hbar g_n^2}{\sqrt{\omega_n^2 + 4Ng_n^2 x}}\tanh\!\left(\frac{\beta\hbar}{2}\sqrt{\omega_n^2 + 4Ng_n^2 x}\right).$$
   Since $u \mapsto \tanh(u)/u$ is strictly decreasing on $(0, \infty)$, $d\Phi/dx$ is strictly increasing in $x$ ($\Phi$ is strictly convex in $x = y^2$). Hence $y = 0$ is the **unique global minimum** (precluding both first- and second-order condensation transitions) if and only if
   $$\sum_{n=1}^N \frac{g_n^2}{\omega_n \omega_c}\tanh\!\left(\frac{\beta\hbar\omega_n}{2}\right) \le 1. \tag{10}$$
   At resonance ($\omega_n = \omega_c = \omega_0$), condensation requires $\Omega_R > \Omega_{R,\mathrm{crit}}^{\mathrm{HL}} = 2\omega_0 / \sqrt{\tanh(\beta\hbar\omega_0/2)}$ ($1747.3\text{ cm}^{-1}$ for PTA at $298.15\text{ K}$, $4520.1\text{ cm}^{-1}$ for Simpkins' NCO at $2260\text{ cm}^{-1}$, $5940.0\text{ cm}^{-1}$ for Ebbesen's C–H at $2970\text{ cm}^{-1}$)—an order of magnitude or more above every VSC experiment.
2. **Conserved excitation number ($\langle \hat{N}_{\mathrm{exc}}\rangle = \bar{n}$, Eastham–Littlewood 2001):** Even if one introduces a chemical potential $\mu < \hbar E_1$ to fix $\langle \hat{N}_{\mathrm{exc}}\rangle = N p$, instability of the normal phase at $\omega_n = \omega_c = \omega_0$ occurs at $x_{\mathrm{crit}} = \hbar\omega_0 - \mu_{\mathrm{crit}} > 0$ solving $x_{\mathrm{crit}}^2 = \frac{1}{4}\hbar^2\Omega_{\mathrm{eff}}^2 \tanh(\beta x_{\mathrm{crit}}/2)$, requiring an excited fraction $p_{\mathrm{EL}} = (e^{\beta x_{\mathrm{crit}}} + 1)^{-1} > (e^{\beta\hbar\Omega_{\mathrm{eff}}/2} + 1)^{-1}$. For PTA ($\Omega_R = 168.0\text{ cm}^{-1}$ aligned / $97.0\text{ cm}^{-1}$ isotropic), $p_{\mathrm{EL}} = 0.4795$ / $0.4932$, versus thermal $p_{\mathrm{th}} = 0.01552$ ($31\times$ below threshold; $2.6\times 10^4\times$ below for NCO; $8.1\times 10^5\times$ below for C–H).

#### Proposition 1.4 (Internal Contradictions of Mondal et al. Eqs. 49, 51, and 52)
1. **Parameter-free forbidden gap in Eq. (52):** Combining the condensation condition $\Delta\mathcal{F} = \frac{3}{4}\hbar(\Omega_R^{\exp})^2 - |\omega_0-\omega_c|(\hbar\omega_0 + k_B T) > 0$ (Eq. 40/52) with the rate law Eq. (46) cancels $|\omega_0 - \omega_c|$ identically: whenever $\Delta\mathcal{F} > 0$,
   $$\frac{k}{k_0} = \exp\!\left[-\frac{3\hbar(\Omega_R^{\exp})^2}{4|\omega_0-\omega_c|}\frac{e^{-\beta\hbar\omega_0/2}}{k_B T}\right] < \exp\!\left[-\left(1 + \beta\hbar\omega_0\right) e^{-\beta\hbar\omega_0/2}\right] \equiv r_{\max}(\beta\hbar\omega_0). \tag{11}$$
   Thus Eq. (52) strictly forbids $k/k_0 \in (r_{\max}, 1)$ at *any* detuning $|\omega_0-\omega_c|$. For PTA ($\omega_0 = 860\text{ cm}^{-1}$, $T = 298.15\text{ K}$), $r_{\max} = 0.5238$ ($0.5162$ at Fig. 2's $850\text{ cm}^{-1}, 300\text{ K}$), excluding Thomas (2020)'s lowest splitting point ($55\text{ cm}^{-1}, k/k_0 = 0.667$). At Fig. 2b's $|\delta_0| = 3\text{ cm}^{-1}$, $\Omega_{\mathrm{crit}}^{\exp} = 65.07\text{ cm}^{-1} > 55\text{ cm}^{-1}$, so Eq. (52) actually predicts $k/k_0 = 1$ at $55\text{ cm}^{-1}$ (Fig. 2b plotted unthresholded Eq. 46 without $\Theta(\Delta\mathcal{F})$).
2. **Complex-logarithm singularity of Eq. (49):** Plugging the linear Taylor expansion $1 - X$ (Eq. 47) into $-k_B T \ln(k/k_0)$ produces Eq. (49), $\Delta(\Delta G^\ddagger) \approx -k_B T \ln(1 - X)$, where $X = \frac{3\hbar(\Omega_R^{\exp})^2}{4 k_B T |\omega_0-\omega_c|}e^{-\beta\hbar\omega_0/2}$. For $|\delta_0| = 3\text{ cm}^{-1}$, $X \ge 1$ for $\Omega_R^{\exp} \ge 80.02\text{ cm}^{-1}$ ($850\text{ cm}^{-1}, 300\text{ K}$) or $81.25\text{ cm}^{-1}$ ($860\text{ cm}^{-1}, 298.15\text{ K}$), making Eq. (49) singular/complex across the upper half of Fig. 2c (which actually plotted $k_B T X$ from Eqs. 46+48).
3. **Exact on-resonance asymptotics of Eq. (51) ($\Omega^{4/3}$, not $\Omega^2$):** At exact resonance $\omega_c = \omega_0$, Eq. (51) reads
   $$\frac{k}{k_0}(\Omega_R^{\exp}) = \int_{-\infty}^\infty \frac{dx}{\sqrt{2\pi}\sigma} \exp\!\left[-\frac{x^2}{2\sigma^2} - \frac{c(\Omega_R^{\exp})\, e^{-\beta\hbar x/2}}{|x|}\right], \qquad c(\Omega_R^{\exp}) = \frac{3\hbar(\Omega_R^{\exp})^2 e^{-\beta\hbar\omega_0/2}}{4 k_B T}. \tag{12}$$
   This integral is strictly less than $1$ for all $\Omega_R^{\exp} > 0$ (zero threshold). Neglecting the subleading $e^{-\beta\hbar x/2}$ asymmetry at leading order, minimizing $h(x) = x^2/(2\sigma^2) + c/|x|$ yields symmetric saddle points $x_* = \pm (c\sigma^2)^{1/3}$ with $h(x_*) = \frac{3}{2}(c/\sigma)^{2/3}$ and $h''(x_*) = 3/\sigma^2$, giving Laplace's asymptotic law
   $$\frac{k}{k_0}(\Omega_R^{\exp}) \sim \frac{2}{\sqrt{3}}\exp\!\left[-\frac{3}{2}\left(\frac{c(\Omega_R^{\exp})}{\sigma}\right)^{2/3}\right] \implies -\ln\!\left(\frac{k}{k_0}\right) \propto (\Omega_R^{\exp})^{4/3}. \tag{13}$$

---

### 2. Exact Bright–Dark Decomposition & Scaling Theorem for Vega–Ying–Huo (2025/2026)

Vega, Ying & Huo (*JACS* 147, 19727, 2025, Eqs. 1–4) and Ying et al. (*ARPC* 77, 201, 2026, Eq. 19) couple a reactive coordinate $R_0$ linearly with couplings $\mathbf{c} = (C_1, \dots, C_N)^T$ ($\Lambda = \|\mathbf{c}\|^2/(2\omega_Q^2)$) to $N$ degenerate harmonic spectator modes $\{Q_j\}$ of frequency $\omega_Q$ and damping $\gamma_m = 2\lambda_Q/\gamma_Q$, which in turn couple to a single damped cavity mode $q_c$ (frequency $\omega_c$, loss rate $\kappa = \tau_c^{-1}$) with dipole projection vector $\mathbf{u} = (\cos\varphi_1, \dots, \cos\varphi_N)^T$ via $\hat{H}_{\mathrm{LM}} = \frac{\hat{p}_c^2}{2} + \frac{\omega_c^2}{2}\!\left(\hat{q}_c + \sqrt{\frac{2}{\omega_c}}\eta_c \sum_{j=1}^N \hat{Q}_j \cos\varphi_j\right)^2$.

#### Theorem 2.1 (Exact Bright–Dark Partition & Finite-$N$ Isotropic $1/N$ Dilution)
*Eliminating the harmonic cavity mode $q_c$ exactly in frequency space yields the $N \times N$ inverse spectator susceptibility*
$$G^{-1}(\omega) = D_0(\omega)^{-1} I_N + \Sigma_c(\omega)\,\hat{\mathbf{u}}\hat{\mathbf{u}}^T, \qquad D_0(\omega)^{-1} = \omega_Q^2 - \omega^2 - i\omega\gamma_m, \tag{14}$$
*where $\hat{\mathbf{u}} = \mathbf{u}/\|\mathbf{u}\|$, $\Omega_R^2 = 2\omega_c \eta_c^2 \|\mathbf{u}\|^2$ is the collective Rabi splitting squared, and $\Sigma_c(\omega) = \Omega_R^2 \frac{-\omega^2 - i\omega\kappa}{\omega_c^2 - \omega^2 - i\omega\kappa} = \tilde{R}(\omega) - i\omega \Delta\Gamma_c(\omega)$ with $\tilde{R}(\omega) = \frac{\Omega_R^2 \omega^2(\omega^2 - \omega_c^2 + \kappa^2)}{(\omega_c^2 - \omega^2)^2 + \omega^2\kappa^2}$ and $\Delta\Gamma_c(\omega) = \frac{\Omega_R^2 \omega_c^2 \kappa}{(\omega_c^2 - \omega^2)^2 + \omega^2\kappa^2}$. Decomposing $\mathbf{c}$ along $\hat{\mathbf{u}}$ and $\hat{\mathbf{u}}^\perp$ gives the exact effective spectral density $J_{\mathrm{eff}}(\omega) = \frac{1}{2}\mathrm{Im}[\mathbf{c}^T G(\omega)\mathbf{c}]$:*
$$J_{\mathrm{eff}}^{\mathrm{exact}}(\omega; \Omega_R) = (1 - f_{\mathrm{bright}})\, J_0(\omega) + f_{\mathrm{bright}}\, J_{\mathrm{bright}}(\omega; \Omega_R), \qquad f_{\mathrm{bright}} \equiv \frac{(\mathbf{c}\cdot\mathbf{u})^2}{\|\mathbf{c}\|^2\,\|\mathbf{u}\|^2} \in [0, 1], \tag{15}$$
*where $J_0(\omega)$ is the cavity-free spectral density and $J_{\mathrm{bright}}(\omega; \Omega_R)$ is Vega–Ying–Huo Eq. (8) (ARPC Eq. 22). Consequently, the exact FGR rate ratio $k/k_0 = k_D/k_0 + (1 - k_D/k_0)k_{\mathrm{VSC}}(\Omega_R)/k_{\mathrm{VSC}}(0)$ obeys*
$$1 - \frac{k(\Omega_R)}{k_0} = f_{\mathrm{bright}}\left(1 - \frac{k_D}{k_0}\right)\left[1 - \frac{k_{\mathrm{bright}}(\Omega_R)}{k_{\mathrm{bright}}(0)}\right] \le f_{\mathrm{bright}}. \tag{16}$$
*Furthermore:*
1. *(Exact finite-$N$ isotropic dilution)* If the dipole projections $\{u_j\}$ are exchangeable and sign-symmetric ($\mathbb{E}[u_i u_j / \|\mathbf{u}\|^2] = 0$ for $i \ne j$, as in any unpolarized liquid), then for **every** $N \ge 1$ and **every** nonzero coupling vector $\mathbf{c} \in \mathbb{R}^N$:
   $$\mathbb{E}[f_{\mathrm{bright}}] = \frac{1}{\|\mathbf{c}\|^2}\sum_{j=1}^N C_j^2\,\mathbb{E}\!\left[\frac{u_j^2}{\|\mathbf{u}\|^2}\right] = \frac{1}{N} \quad (\text{exact}). \tag{17}$$
2. *(Aligned-dipole short-range dilution)* Even under perfect ferroelectric alignment ($u_j \equiv 1$), $f_{\mathrm{bright}} = N_{\mathrm{eff}}/N$ where $N_{\mathrm{eff}} = (\sum_{j=1}^N C_j)^2 / \sum_{j=1}^N C_j^2$. For intramolecular spectator coupling ($C_1 \ne 0, C_{j>1} = 0$, e.g., C–Si coupled to Si–Me$_3$ on the same PTA molecule), $N_{\mathrm{eff}} = 1 \implies f_{\mathrm{bright}} = 1/N$; for 3D short-range dipolar couplings ($C_j \propto r_j^{-3}$), $N_{\mathrm{eff}} = \mathcal{O}(1) \implies f_{\mathrm{bright}} = \mathcal{O}(1/N)$.

Thus, in a macroscopic unpolarized liquid cavity ($N \sim 10^6\text{–}10^{12}$ molecules per cavity mode), the entire Vega–Ying–Huo suppression amplitude is bounded by $\mathcal{O}(1/N) \sim 10^{-12}\text{–}10^{-6}$ at all $\Omega_R$, including under inhomogeneous frequency disorder $\{\omega_j\}$ (where Sherman–Morrison applied to $D_0(\omega) = \mathrm{diag}[(\omega_j^2 - \omega^2 - i\omega\gamma_m)^{-1}]$ yields even stronger dilution because frequency disorder further degrades bright-mode coherence).

#### Theorem 2.2 (Exact On-Resonance $\Omega_R$-Asymptotics & Two-Point Bound at $f_{\mathrm{bright}} = 1$)
Even if one sets $f_{\mathrm{bright}} = 1$ (single-molecule / perfectly aligned infinite-range limit), evaluate $I(\Omega_R) = \int_0^\infty d\omega\, J_{\mathrm{bright}}(\omega; \Omega_R)\mathcal{A}_0(\omega - \omega_0)$ at exact resonance $\omega_c = \omega_Q = \omega_0$:
1. **Narrow broadening ($\mathcal{A}_0(x) = \delta(x)$):** At $\omega = \omega_0$, $\tilde{R}(\omega_0) = \Omega_R^2$ and $\Gamma_B(\omega_0) = \gamma_m + \Omega_R^2/\kappa$, giving the exact closed form
   $$\frac{k_{\mathrm{bright}}(\Omega_R)}{k_{\mathrm{bright}}(0)} = \frac{1 + \Omega_R^2/(\gamma_m \kappa)}{\left(\frac{\Omega_R^2}{\omega_0 \gamma_m}\right)^2 + \left(1 + \frac{\Omega_R^2}{\gamma_m \kappa}\right)^2} \approx \frac{1}{1 + \Omega_R^2/(\gamma_m \kappa)} \quad (Q = \omega_0/\kappa \gg 1), \tag{18}$$
   with zero-free-parameter crossover scale $\Omega_* = \sqrt{\gamma_m \kappa}$ ($33.0\text{ cm}^{-1}$ for PTA: $\gamma_m = 39$, $\kappa = 28\text{ cm}^{-1}$).
2. **Central-region expansion & Gaussian vs Lorentzian dichotomy:** For $\omega = \omega_0 + x$ with $|x| \ll \Omega_R \ll \omega_0$, $\omega_0^2 - \omega^2 + \tilde{R}(\omega) \approx \frac{2\omega_0 x\,\Omega_R^2}{4x^2 + \kappa^2}$ and $\omega\Gamma_B(\omega) \approx \omega_0\left(\gamma_m + \frac{\Omega_R^2\kappa}{4x^2+\kappa^2}\right)$. The sum of squares in the denominator simplifies identically to $\omega_0^2\Omega_R^4 / (4x^2 + \kappa^2)$, yielding
   $$J_{\mathrm{bright}}(\omega_0 + x; \Omega_R) = \Lambda\omega_0\left[\frac{\kappa}{\Omega_R^2} + \frac{\gamma_m(4x^2 + \kappa^2)}{\Omega_R^4} + \mathcal{O}(\Omega_R^{-6})\right]. \tag{19}$$
   - For **Gaussian $\mathcal{A}_0$** (inhomogeneous width $\sigma_0$), the polariton peaks at $x \approx \pm\Omega_R/2$ contribute $\mathcal{O}(e^{-\Omega_R^2/(8\sigma_0^2)})$, leaving
     $$I_G(\Omega_R) = \Lambda\omega_0\left[\frac{\kappa}{\Omega_R^2} + \frac{\gamma_m(4\sigma_0^2 + \kappa^2)}{\Omega_R^4} + \mathcal{O}(\Omega_R^{-6})\right]. \tag{20}$$
     For high-$Q$ cavities ($\kappa \ll \gamma_m, \sigma_0$), $I_G(\Omega_R)$ exhibits an intermediate **$1/\Omega_R^4$ regime** below the crossover $\Omega_\times = \sqrt{\gamma_m(4\sigma_0^2+\kappa^2)/\kappa}$ before transitioning to $\kappa/\Omega_R^2$.
   - For **Lorentzian $\mathcal{A}_0$** (HWHM $\gamma_0$), the two polariton peaks each carry integrated spectral weight $\frac{\pi}{4}\Lambda\omega_0$ and sample the algebraic wings $\mathcal{A}_0(\pm\Omega_R/2) \sim \frac{4\gamma_0}{\pi\Omega_R^2}$, adding $2\Lambda\omega_0\gamma_0/\Omega_R^2$ to the central $\kappa/\Omega_R^2$ term:
     $$I_L(\Omega_R) = \Lambda\omega_0\frac{\kappa + 2\gamma_0}{\Omega_R^2} + \mathcal{O}(\Omega_R^{-4}), \tag{21}$$
     preserving $1/\Omega_R^2$ even as $\kappa \to 0$.
3. **Exact two-point lower bound for floored Lorentzian-denominator curves:** For any $f(\Omega) = c_0 + (1-c_0)/(1+b\Omega^2)$ with $c_0 \in [0, 1)$, $b > 0$ anchored at $f(0) = 1$, fixing $f(\Omega_1) = y_1$ and parametrizing $u = (1+b\Omega_1^2)^{-1} \in (0, y_1]$ gives $f(\Omega_2) = y_1 - \frac{u(1-y_1)(r^2-1)}{u + r^2(1-u)}$ ($r = \Omega_2/\Omega_1 > 1$), which is strictly minimized at $u = y_1$ ($c_0 = 0$):
   $$f(\Omega_2) \ge \frac{y_1}{y_1 + (1 - y_1)(\Omega_2/\Omega_1)^2}. \tag{22}$$
   For Thomas (2020) ($\Omega_1 = 55\text{ cm}^{-1}$, $y_1 = 0.667$, $\Omega_2 = 97\text{ cm}^{-1}$), Eq. (22) forces $f(97) \ge 0.3917$, whereas the observed ratio is $0.231$ (a $0.161$ gap).

---

### 3. Published PTA Data Re-Analysis & Minimax Experimental-Design Bounds

**Data provenance:** From Thomas et al. (*Nanophotonics* 9, 249, 2020; open-access `hal-02516518v2`), the six Rabi splittings at $25^\circ\text{C}$ ($[\mathrm{PTA}] = 0.5\text{–}2.5\text{ M}$, $[\mathrm{TBAF}] = 0.5\text{ M}$, $\kappa = 28\text{ cm}^{-1}$, $\gamma_m = 39\text{ cm}^{-1}$) are printed explicitly in Fig. 2A–F as $\Omega_R^{\exp} = \{55, 66, 78, 87, 92, 97\}\text{ cm}^{-1}$. Pixel-centroid extraction of the $6\times 6$ red square markers in embedded Fig. 3D gives $k/k_0 = \{0.667, 0.430, 0.333, 0.251, 0.299, 0.231\}$ (digitization uncertainty $\pm 0.005$; cross-checked against Mondal et al. 2026 Fig. 2b: $\{0.663, 0.422, 0.328, 0.241, 0.287, 0.222\}$, with identical model rankings). Higher-splitting benchmarks from different TBAF concentrations are Thomas et al. (2016, $3.37\text{ M}$ PTA, $0.36\text{ M}$ TBAF, $\Omega_R^{\exp} = 114\text{ cm}^{-1}$, up to $5.5$-fold suppression $\Rightarrow k/k_0 = 0.1818$) and *RSC Advances* (2026, $3\text{ M}$ PTA, $0.3\text{ M}$ TBAF, $m=3$ mode with $\Omega_R = 90\text{ cm}^{-1}$ at $2\text{ M} \Rightarrow 110.2\text{ cm}^{-1}$ at $3\text{ M}$, $5.1$-fold $\Delta\mathrm{FSR}$ suppression $\Rightarrow k/k_0 = 0.1961$ vs $4.25$-fold $\Delta f$ suppression $\Rightarrow 0.2353$). Because reagent concentrations and cavity order differ across studies, only the matched 6-point Thomas (2020) series is fitted; the 2016 and 2026 points serve purely as qualitative out-of-sample checks.

For multiplicative kinetic errors $\ln(k_i/k_{0,i}) = \ell(\Omega_i) + \epsilon_i$, $\epsilon_i \sim \mathcal{N}(0, \sigma_{\ln k}^2)$, the non-centrality parameter of the generalized likelihood-ratio test separating true curve $\ell_{\mathrm{true}}$ from a rival model family $\mathcal{M}_{\mathrm{rival}}$ on a splitting grid $\{\Omega_i\}_{i=1}^M$ is
$$\mathrm{SNR} = \Delta\chi = \frac{1}{\sigma_{\ln k}} \min_{\ell \in \mathcal{M}_{\mathrm{rival}}} \left(\sum_{i=1}^M \left[\ell_{\mathrm{true}}(\Omega_i) - \ell(\Omega_i)\right]^2\right)^{1/2}, \tag{23}$$
with $\Delta\chi \ge 3$ ($5$) corresponding to $3\sigma$ ($5\sigma$) model separation.

1. **Non-identifiability on $[55, 115]\text{ cm}^{-1}$:** On Thomas (2020), all smooth phenomenological models yield log-RMSE of $10.10\%$–$13.78\%$ (`P2` $10.10\%$, `VG` $11.16\%$, `CU` $12.50\%$, `S43` $13.47\%$, `VL` $13.78\%$), all *smaller* than the $17\%$ $\Delta f$-vs-$\Delta\mathrm{FSR}$ systematic bias and comparable to the $12.5\%$ ($\Delta T = 1\text{ K}$) thermal-drift error documented in *RSC Advances* (2026). At $\sigma_{\ln k} = 10\%$, the minimax SNR between `P2` and `CT` is only $1.56\sigma\text{–}1.60\sigma$ on Thomas (2020) and $3.11\sigma\text{–}3.80\sigma$ on $M = 8\text{–}10$ points over $[55, 115]\text{ cm}^{-1}$.
2. **Required splitting range and precision:** Achieving symmetric $5\sigma$ separation between `P2` ($1/\Omega^2$) and `CT` (thresholded $\exp(-a\Omega^2)$) with $M = 10$ points from $\Omega_{\min} = 55\text{ cm}^{-1}$ requires $\Omega_{\max} \ge 107\text{ cm}^{-1}$ ($\sigma_{\ln k} = 5\%$), $\ge 128\text{ cm}^{-1}$ ($10\%$), or $\ge 145\text{ cm}^{-1}$ ($15\%$). Detecting a bare-reaction floor $c_0 = 0.05$ ($0.10$) in `VG` vs unfloored `P2` at $5\sigma$ ($M=10$, $\sigma_{\ln k}=10\%$) requires $\Omega_{\max} \ge 166\text{ cm}^{-1}$ ($112\text{ cm}^{-1}$). Detecting a discontinuous threshold at $\Omega_c = 50\text{ cm}^{-1}$ requires probing below $\Omega_c$ ($\Omega_{\min} \le 35\text{ cm}^{-1}$ gives $7.4\sigma$ at $5\%$ / $3.7\sigma$ at $10\%$, whereas $\Omega_{\min} \ge 55\text{ cm}^{-1}$ has $\mathrm{SNR} = 0$).
3. **Detuning-tolerance diagnostic:** Under Eq. (46) ($\ln(k/k_0) = -A\Omega^2/|\delta_0|$), $\sigma_{\ln k} = |\ln(k/k_0)|\,\sigma_\delta/|\delta_0|$, so $\sigma_{\ln k} \le 5\%$ at $|\delta_0| = 3\text{ cm}^{-1}$, $\Omega_R^{\exp} = 97\text{ cm}^{-1}$ ($|\ln(k/k_0)| = 1.425$) requires $\sigma_\delta \le 0.105\text{ cm}^{-1}$ ($20\times$ tighter than the $2.12\text{ cm}^{-1}$ equilibrated cavity drift in *RSC Advances* 2026). By contrast, resonant VYH Eq. (22) is quadratically flat at resonance ($\partial\ln k/\partial\delta \approx 0$), tolerating $|\delta| \le 9.17\text{ cm}^{-1}$ (blue) / $13.50\text{ cm}^{-1}$ (red) for $\le 5\%$ error ($87\times$–$128\times$ looser).

## Verification

All theorems, exact diagonalizations, disordered BCS cutoff audits, Sherman–Morrison resolvent identities, asymptotic scaling laws, published-data fits, detuning tolerances, and minimax experimental-design bounds are independently verified by `/workspace/submission/PC-008185/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, no network calls, deterministic seeds, exit code `0`, runtime `12.92 s`). Exact observed output:

```text
==============================================================================
SUITE 1: EXACT OPERATOR BOUNDS, ED, AND PHASE DIAGRAMS OF H_TC (MMVH EQ. 1)
==============================================================================
[1A] Disordered many-body H_TC ED (N=6, eta=0.004925 < 1, E1=781.8394 cm^-1):
     M=1 (dim= 7): E_min= 781.8394 >= M*E1= 781.8394 (Pauli margin=  +0.0000)
     M=2 (dim=22): E_min=1580.5990 >= M*E1=1563.6788 (Pauli margin= +16.9202)
     M=3 (dim=42): E_min=2393.0683 >= M*E1=2345.5181 (Pauli margin= +47.5502)
     M=4 (dim=57): E_min=3213.8045 >= M*E1=3127.3575 (Pauli margin= +86.4470)
     M=5 (dim=63): E_min=4040.6869 >= M*E1=3909.1969 (Pauli margin=+131.4900)
     M=6 (dim=64): E_min=4871.6891 >= M*E1=4691.0363 (Pauli margin=+180.6528)

[1B] Homogeneous Dicke ED (N=10000, M=155, p_th=0.01552, Om_R=168.01 cm^-1):
     eta_hom=0.009541, eta_iso=0.003180, normal free energy F0=-32410.2 cm^-1
     d0=-200.0 | Lam_coll= 0.42 | E_exact= 128613.8 >= M*w-= 128556.8 (<n_ph>= 18.0) | E_SW(true)=  127831.0 | E_MMVH=  127831.0 ( 1.17x)
     d0= -50.0 | Lam_coll= 1.68 | E_exact= 123651.8 >= M*w-= 123589.9 (<n_ph>= 55.5) | E_SW(true)=  111424.1 | E_MMVH=  111424.1 ( 2.27x)
     d0=  -3.0 | Lam_coll=28.00 | E_exact= 120560.8 >= M*w-= 120509.7 (<n_ph>= 76.4) | E_SW(true)= -231298.8 | E_MMVH= -231298.8 (28.62x)
     d0=  +0.0 | Lam_coll=  inf | E_exact= 120329.4 >= M*w-= 120279.3 (<n_ph>= 77.8) | E_SW(true)=       nan | E_MMVH=      -inf
     d0=  +1.0 | Lam_coll=84.00 | E_exact= 120251.4 >= M*w-= 120201.6 (<n_ph>= 78.3) | E_SW(true)= 1227096.2 | E_MMVH= -960496.2 (83.82x)
     d0=  +3.0 | Lam_coll=28.00 | E_exact= 120094.0 >= M*w-= 120044.7 (<n_ph>= 79.2) | E_SW(true)=  497898.8 | E_MMVH= -231298.8 (27.61x)
     d0= +50.0 | Lam_coll= 1.68 | E_exact= 115874.2 >= M*w-= 115839.9 (<n_ph>= 99.9) | E_SW(true)=  155175.9 | E_MMVH=  111424.1 ( 1.26x)
     d0=+200.0 | Lam_coll= 0.42 | E_exact=  97564.3 >= M*w-=  97556.8 (<n_ph>=136.9) | E_SW(true)=  138769.0 | E_MMVH=  127831.0 ( 0.15x)

[1C] Exact Hepp-Lieb (mu=0) & Eastham-Littlewood (fixed n_bar) thresholds + convexity:
     PTA (Thomas 2020, max)   : Om_HL=1747.3 cm^-1 (10.4x aligned, 18.0x iso) | p_EL=0.4795/0.4932 vs p_th=1.55e-02 (3.1e+01x)
     PTA (Thomas 2016, max)   : Om_HL=1747.3 cm^-1 ( 8.8x aligned, 15.3x iso) | p_EL=0.4717/0.4905 vs p_th=1.55e-02 (3.0e+01x)
     Simpkins NCO (Ahn 2023)  : Om_HL=4520.1 cm^-1 (23.3x aligned, 40.4x iso) | p_EL=0.4727/0.4909 vs p_th=1.83e-05 (2.6e+04x)
     Ebbesen NMR C-H (ref 35) : Om_HL=5940.0 cm^-1 (41.3x aligned, 71.6x iso) | p_EL=0.4850/0.4950 vs p_th=5.96e-07 (8.1e+05x)
     PASSED Suite 1.

==============================================================================
SUITE 2: INTERNAL AUDIT OF MMVH (2026) BCS ALGORITHM, EQ. (49), EQ. (51), EQ. (52)
==============================================================================
[2A] Disordered BCS fixed-point map (N=20000, w0=wc=1000, Om_R=50, sigma=20 cm^-1):
     eps=1.000 cm^-1 | max|lam_n|=  0.18, Lam_coll=   5.0 | max|Delta|=    0.016 | E_MMVH(55)=  155539.3 | E_TC_LB= 149072.4
     eps=0.100 cm^-1 | max|lam_n|=  1.73, Lam_coll=  16.5 | max|Delta|=  209.865 | E_MMVH(55)=  135363.4 | E_TC_LB= 149038.0
     eps=0.010 cm^-1 | max|lam_n|= 16.69, Lam_coll=  55.2 | max|Delta|= 2159.752 | E_MMVH(55)=   96645.1 | E_TC_LB= 149041.4
     eps=0.001 cm^-1 | max|lam_n|=142.09, Lam_coll= 229.3 | max|Delta|=19831.324 | E_MMVH(55)=   27261.6 | E_TC_LB= 149041.2

[2B] N-independence of collective SW norm Lambda_coll (analytic=49.93):
     N=  5000: max|lam_n|=32.166 (O(N^-1/2)), Lambda_coll=52.07 (O(1)!)
     N= 50000: max|lam_n|=11.121 (O(N^-1/2)), Lambda_coll=50.48 (O(1)!)
     N=250000: max|lam_n|= 4.992 (O(N^-1/2)), Lambda_coll=50.94 (O(1)!)

[2C] Forbidden-gap theorem (Eq. 52) & complex-log pole (Eq. 49):
     PTA (860 cm^-1, 298.15 K): forbidden gap (0.5238, 1.0000); Thomas(55)=0.667 is INSIDE gap!
     Fig.2 (850 cm^-1, 300 K, |d0|=3): forbidden gap (0.5162, 1), Om_crit=65.07 cm^-1 (> 55!)
     Eq. (49) ln(1-X) pole: Om_R^exp = 80.02 cm^-1 (Fig.2 params) / 81.25 cm^-1 (PTA 860)
     Best Eq. (52) WITH threshold enforced: |d0|=2.125 cm^-1, RMSE=0.0967

[2D] MMVH Eq. (51) at exact resonance wc=w0=860 cm^-1 (sigma=16.56 cm^-1):
     k/k0 at Om=[25.0, 55.0, 97.0, 200.0, 400.0]: [0.93764, 0.80002, 0.59231, 0.22628, 0.02054]
     Effective exponent p in -ln(k/k0) ~ Om^p: [1.5761, 1.5038, 1.4412, 1.3867] -> exact 4/3 = 1.3333
     Laplace check at Om=400: exact=2.053576e-02, Laplace=2.069819e-02, ratio=0.9922
     PASSED Suite 2.

==============================================================================
SUITE 3: EXACT SHERMAN-MORRISON BRIGHT-DARK THEOREM & 1/N DILUTION (VYH 2025)
==============================================================================
[3A] Exact (N+1)x(N+1) resolvent vs Sherman-Morrison (N=100, f_B=0.000108): max err = 2.842e-14

[3B] Finite-N isotropic dilution identity E[f_bright] = 1/N (40,000 trials each):
     N= 10, uniform C_j=1 : E[f_B]=0.09947 +/- 0.00064 (exact 1/N=0.10000)
     N= 10, local C=e_1   : E[f_B]=0.10000 +/- 0.00045 (exact 1/N=0.10000)
     N= 10, dipolar 1/j^3 : E[f_B]=0.10001 +/- 0.00046 (exact 1/N=0.10000)
     N= 50, uniform C_j=1 : E[f_B]=0.01992 +/- 0.00014 (exact 1/N=0.02000)
     N= 50, local C=e_1   : E[f_B]=0.01989 +/- 0.00009 (exact 1/N=0.02000)
     N= 50, dipolar 1/j^3 : E[f_B]=0.01994 +/- 0.00009 (exact 1/N=0.02000)
     N=200, uniform C_j=1 : E[f_B]=0.00496 +/- 0.00003 (exact 1/N=0.00500)
     N=200, local C=e_1   : E[f_B]=0.00496 +/- 0.00002 (exact 1/N=0.00500)
     N=200, dipolar 1/j^3 : E[f_B]=0.00496 +/- 0.00002 (exact 1/N=0.00500)

[3C] Inhomogeneous frequency disorder w_j ~ N(860, 16.56^2) + isotropic dipoles:
     N= 20: mean (1 - J_cav/J_0) = 0.02771 +/- 0.00503 (1/N = 0.05000)
     N=100: mean (1 - J_cav/J_0) = 0.00566 +/- 0.00136 (1/N = 0.01000)
     N=500: mean (1 - J_cav/J_0) = 0.00131 +/- 0.00048 (1/N = 0.00200)
     PASSED Suite 3.

==============================================================================
SUITE 4: EXACT ASYMPTOTICS (1/Om^2 vs 1/Om^4) & TWO-POINT BOUND OF VYH
==============================================================================
[4A] Gaussian A_0 asymptotic I_G(Om) ~ w0*[kappa/Om^2 + gm*(4*s^2+kappa^2)/Om^4]:
     gm=39.0, kap=28.00 (Om_x=   51.2 cm^-1): slope[100,150]=-2.289 | Om=600 ratio exact/asym=1.00129
     gm=39.0, kap= 1.00 (Om_x=  207.0 cm^-1): slope[100,150]=-4.532 | Om=600 ratio exact/asym=1.00974
     gm=39.0, kap= 0.01 (Om_x= 2068.6 cm^-1): slope[100,150]=-5.085 | Om=600 ratio exact/asym=1.02144

[4B] Lorentzian A_0 asymptotic I_L(Om) ~ w0*(kappa + 2*g0)/Om^2 (g0 = 19.5 cm^-1):
     kap=28.00: Om=400 exact=3.503182e-01, asym=3.601250e-01, ratio=0.97277
     kap= 1.00: Om=400 exact=2.134333e-01, asym=2.150000e-01, ratio=0.99271
     kap= 0.01: Om=400 exact=2.083274e-01, asym=2.096787e-01, ratio=0.99356

[4C] Two-point Lorentzian-VYH lower bound: f(55)=0.667 => f(97) >= 0.3917 (observed: 0.2310, gap=0.1607)
     PASSED Suite 4.

==============================================================================
SUITE 5: PUBLISHED PTA DATA RE-ANALYSIS & DETUNING-TOLERANCE DIAGNOSTIC
==============================================================================
[5A] Log-space MLE fits on Thomas (2020) Fig. 3D [and MMVH Fig. 2b robustness check]:
     M0: Null (k/k0 = 1)          | RMSE=0.6486 | logRMSE=112.55% [115.50%] | BIC(10%)=760.10 | pars=[]
     P2: min(1, (Om0/Om)^2)       | RMSE=0.0320 | logRMSE=10.10% [ 9.54%] | BIC(10%)=  7.91 | pars=[45.56132]
     VG: Exact PTA-Gauss VYH      | RMSE=0.0509 | logRMSE=11.16% [11.33%] | BIC(10%)=  9.26 | pars=[0.030539]
     CU: Unthresh exp(-a*Om^2)    | RMSE=0.0456 | logRMSE=12.50% [12.51%] | BIC(10%)= 11.17 | pars=[0.000163]
     C52: MMVH Eq.52 (enforced)   | RMSE=0.1414 | logRMSE=20.40% [20.55%] | BIC(10%)= 26.77 | pars=[2.771, 62.793624]
     S43: On-res exp(-a*Om^4/3)   | RMSE=0.0661 | logRMSE=13.47% [13.89%] | BIC(10%)= 12.68 | pars=[0.00317]
     VL: c0+(1-c0)/(1+b*Om^2)     | RMSE=0.0672 | logRMSE=13.78% [14.43%] | BIC(10%)= 14.98 | pars=[0.0, 0.000314]
     M3: Linear dG exp(-a*Om)     | RMSE=0.0859 | logRMSE=17.48% [18.13%] | BIC(10%)= 20.12 | pars=[0.013808]

[5B] Out-of-sample extrapolation from Thomas (2020) to higher-splitting benchmarks:
     RSC Adv 2026 (3M FSR)  (Om=110.2, obs=0.1961): P2=0.1709, VG=0.1848, Cond=0.1382, VL=0.2077
     Thomas 2016 (3.37M)    (Om=114.0, obs=0.1818): P2=0.1597, VG=0.1733, Cond=0.1202, VL=0.1968

[5C] Detuning tolerance at Om_R^exp = 97 cm^-1 (for <= 5% / <= 10% rate error):
     MMVH Eq.(46) (|d0|=3): sigma_delta <= 0.105 cm^-1 (5%) / 0.211 cm^-1 (10%)
     VYH Gaussian (res)   : |delta|     <= 9.17 (blue) / 13.50 (red) cm^-1 (5%); 14.01 / 18.45 cm^-1 (10%)
     Tolerance contrast   : 87.1x to 128.2x
     PASSED Suite 5.

==============================================================================
SUITE 6: EXACT MINIMAX EXPERIMENTAL-DESIGN & SEPARABILITY BOUNDS
==============================================================================
[6A] Exact minimax GLRT SNR (Delta chi at sigma_ln_k = 10%):
     Thomas 2020 [55,97] M=6    | VG vs CT= 1.75 | P2 vs CT= 1.56 | CT vs P2= 1.60 | CT vs VL= 3.02 | Thresh vs Unth=0.00
     Published [55,115] M=8     | VG vs CT= 3.78 | P2 vs CT= 3.11 | CT vs P2= 3.52 | CT vs VL= 6.33 | Thresh vs Unth=0.00
     Published [55,115] M=10    | VG vs CT= 4.14 | P2 vs CT= 3.39 | CT vs P2= 3.80 | CT vs VL= 6.91 | Thresh vs Unth=0.00
     Extend down [25,115] M=10  | VG vs CT= 3.80 | P2 vs CT= 2.96 | CT vs P2= 3.38 | CT vs VL= 8.99 | Thresh vs Unth=3.97
     Extend up [55,150] M=10    | VG vs CT= 8.85 | P2 vs CT= 8.24 | CT vs P2=14.06 | CT vs VL=16.73 | Thresh vs Unth=0.00
     Extend up [55,200] M=10    | VG vs CT=15.99 | P2 vs CT=15.18 | CT vs P2=38.42 | CT vs VL=39.67 | Thresh vs Unth=0.00
     Extend both [25,175] M=10  | VG vs CT=11.53 | P2 vs CT=10.77 | CT vs P2=23.53 | CT vs VL=26.64 | Thresh vs Unth=3.01

[6B] Minimum upper splitting Om_max (cm^-1) for symmetric P2 (1/Om^2) vs CT (thresh exp(-a*Om^2)):
     M= 6 (3s/5s, Om_min=55):  sig= 5%:  95/112  |  sig=10%: 118/136  |  sig=15%: 132/159
     M=10 (3s/5s, Om_min=55):  sig= 5%:  95/107  |  sig=10%: 112/128  |  sig=15%: 124/145
     M=15 (3s/5s, Om_min=55):  sig= 5%:  95/103  |  sig=10%: 108/122  |  sig=15%: 119/137

[6C] Minimum Om_max (cm^-1) to resolve nonzero floor c0=k_D/k_0 in VG vs unfloored 1/Om^2 (M=10, sig=10%):
     floor c0 = 0.05 -> 5-sigma requires Om_max >= 166 cm^-1
     floor c0 = 0.10 -> 5-sigma requires Om_max >= 112 cm^-1
     floor c0 = 0.15 -> 5-sigma requires Om_max >= 96 cm^-1
     PASSED Suite 6.

==============================================================================
ALL 6 VERIFICATION SUITES PASSED (runtime: 12.92 s)
==============================================================================
```

## Sources

1. **Ying, W., Mondal, M. E., Koessler, E. R., Montillo Vega, S. & Huo, P. (2026)** — *Collective Effects in Polariton Chemistry and Photophysics*, *Annual Review of Physical Chemistry* **77**, 201–224. DOI: `10.1146/annurev-physchem-082624-023219` (PDF `arpc2.pdf` and ChemRxiv preprint `10.26434/chemrxiv-2025-x1smr`, `ARPC_chemrxiv.pdf`).
2. **Vega, S. M., Ying, W. & Huo, P. (2025)** — *Theoretical Insights into the Resonant Suppression Effect in Vibrational Polariton Chemistry*, *J. Am. Chem. Soc.* **147**, 19727–19737. DOI: `10.1021/jacs.5c03182`, PMCID: `PMC12164353`.
3. **Mondal, M. E., Montillo Vega, S. & Huo, P. (2026)** — *A macroscopic condensation theory for vibrational strong coupling effects*, *Nature Communications* **17**, 8592 (July 13, 2026). DOI: `10.1038/s41467-026-75222-2`, PMCID: `PMC13487170`, plus official code repository `https://github.com/Smontillo/BCS_VSC` (`BCS.py`, `Plot.py`, `README.md`).
4. **Thomas, A. et al. (2016)** — *Ground-State Chemical Reactivity under Vibrational Coupling to the Vacuum Electromagnetic Field*, *Angew. Chem. Int. Ed.* **55**, 11462–11466. DOI: `10.1002/anie.201605504`, PMCID: `PMC5113700`.
5. **Thomas, A., Jayachandran, A., Lethuillier-Karl, L., Vergauwe, R. M. A., Nagarajan, K., Devaux, E., Genet, C., Moran, J. & Ebbesen, T. W. (2020)** — *Ground state chemistry under vibrational strong coupling: dependence of thermodynamic parameters on the Rabi splitting energy*, *Nanophotonics* **9**(2), 249–255. DOI: `10.1515/nanoph-2019-0340` (`hal-02516518v2`).
6. **RSC Advances (2026)** — *Validating free spectral range tracking as a robust method for mitigating artifacts in VSC kinetics*, *RSC Advances* (May 18, 2026). DOI: `10.1039/D6RA01794K`, PMCID: `PMC13185703`.
7. **Simpkins, B. S. & Michon, M. (2026)** — *Dynamic Fabry–Pérot Cavities for Rigorous Study of Chemical Reactivity Under Vibrational Strong Coupling*, Nordita/Stockholm Polaritonic Chemistry Workshop (4 May 2026), `https://indico.fysik.su.se/event/9481/contributions/14927/`.
8. **Goel, D. (Dec 2026)** — *Optical-Cavity Chemistry Paradox Resolved: Bulk Shifts Dilute Away, Leaving Three Escape Routes*, Zenodo `10.5281/zenodo.25446898` (`v5`, Dec 26, 2026), `https://doi.org/10.5281/zenodo.25446898`.

## Comparison with known results

- **Earlier Physics Commons submissions:** Zero prior GitHub issues exist for `PC-8185`, `PC-008185`, or `8185` on `OpenRSI-Foundation/physics-commons` (verified via GitHub Search API on 2026-12-28).
- **Relative to Mondal, Montillo Vega & Huo (*Nat. Commun.* 17, 8592, July 2026):** No published comment, erratum, or audit existed as of Dec 28, 2026 (verified across all 13 citing papers in OpenAlex). Goel (Dec 2026, `zenodo.25446898`) noted only that Mondal et al. omitted the dipole self-energy and explicitly wrote *"We do not repeat that calculation."* Our work proves a strictly stronger result: even **without** adding dipole self-energy or counter-rotating terms, Mondal et al.'s claimed room-temperature condensation phase transition and thresholded $\ln(k/k_0) \propto -\Omega^2$ rate law are mathematically impossible for their **own** Tavis–Cummings Hamiltonian Eq. (1) (violating exact operator positivity $\hat{H}_{\mathrm{TC}} \ge \hbar E_1 \hat{N}_{\mathrm{exc}} \ge 0$, failing by $\Lambda_{\mathrm{coll}} \approx 28\text{–}84 \gg 1$ in homogeneous SW and $\Lambda_{\mathrm{coll}} \approx 50$ independently of $N$ in `BCS.py`, inverting the sign of Eq. 14 in Eq. 55, falling $10\text{–}18\times$ below Hepp–Lieb and $31\times$ below Eastham–Littlewood thresholds, contradicting their own Eq. 52 forbidden gap $(0.524, 1)$ and Eq. 49 pole at $80.0\text{ cm}^{-1}$, and yielding $\Omega^{4/3}$ stretched-exponential rather than $\Omega^2$ scaling at exact resonance via Eq. 51).
- **Relative to Vega, Ying & Huo (*JACS* 147, 19727, 2025) & Ying et al. (*ARPC* 77, 201, 2026):** Those works noted qualitatively via numerical plots ($N=1000$) that isotropic dipole or coupling disorder reduces the cavity effect. Our Theorem 2.1 proves the exact closed-form Sherman–Morrison bright–dark partition $J_{\mathrm{eff}}(\omega) = (1 - f_{\mathrm{bright}})J_0(\omega) + f_{\mathrm{bright}}J_{\mathrm{bright}}(\omega)$ and exact finite-$N$ identity $\mathbb{E}[f_{\mathrm{bright}}] = 1/N$ for *all* coupling vectors $\{C_j\}$ (and $N_{\mathrm{eff}}/N$ even for aligned dipoles), establishing a strict $\mathcal{O}(1/N)$ ceiling on macroscopic liquid-phase suppression. Even at $f_{\mathrm{bright}} = 1$, our Theorem 2.2 refines their headline $1/\Omega^2$ scaling by deriving the exact Gaussian $1/\Omega^4 \to 1/\Omega^2$ crossover ($\Omega_\times = \sqrt{\gamma_m(4\sigma_0^2+\kappa^2)/\kappa}$), the exact Lorentzian coefficient $\kappa + 2\gamma_0$, and the exact two-point lower bound $f(97) \ge 0.3917$ for anchored Lorentzian-denominator fits.
- **Relative to Thomas et al. (2016, 2020), *RSC Advances* (2026), and Simpkins & Michon (May 2026):** While Thomas (2020) and *RSC Advances* (2026) provided empirical kinetic points on $[55, 114]\text{ cm}^{-1}$ and quantified single-mode readout artifacts ($17\%$ $\Delta f$-vs-$\Delta\mathrm{FSR}$, $12.5\%$ for $\Delta T = 1\text{ K}$), and Simpkins & Michon (2026) demonstrated null results ($k/k_0 = 1$) once pathlength relaxation/nonuniformity are controlled in urethane addition, no prior work established quantitative minimax model-separability bounds on the published PTA series or the exact $(\Omega_{\min}, \Omega_{\max}, M, \sigma_{\ln k}, \sigma_\delta)$ experimental design bounds required to resolve the remaining empirical question of PC-8185.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-127 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
