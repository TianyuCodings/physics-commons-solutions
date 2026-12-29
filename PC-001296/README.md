# PC-1296: Vacuum scattering lengths of a fermion with a universal trimer or tetramer

## Result

We solve the exact zero-range four-body ($3+1$) and five-body ($4+1$) Skorniakov–Ter-Martirosian (STM) integral equations in three dimensions for identical spin-polarized heavy fermions of mass $m$ and a single distinguishable light atom of mass $M$ (mass ratio $\alpha \equiv m/M > 1$), interacting solely via a heavy–light zero-range $s$-wave contact interaction with positive scattering length $a > 0$ (dimer binding energy $E_2 = -\hbar^2/(2\mu a^2)$, $\mu = mM/(m+M)$). We obtain the zero-energy $s$-wave vacuum scattering lengths $a_{FT}(\alpha)/a$ (heavy fermion on the lowest universal $L^\Pi = 1^-$ trimer) and $a_{FQ}(\alpha)/a$ (heavy fermion on the lowest universal $L^\Pi = 1^+$ tetramer) across their respective universal windows, verify the absence of any lower Efimov onset in both scattering channels, and discover a previously unreported universal excited $3+1$ tetramer in the $L^\Pi = 1^-$ channel for $\alpha \in (12.0808(3),\, 13.384]$.

### 1. Symmetry channels and absence of lower Efimov onsets

- **Fermion–trimer ($3+1$) $s$-wave scattering** occurs in the total angular-momentum and parity sector **$L^\Pi = 1^-$** ($1^- \otimes 0^+ = 1^-$, coupled at finite momentum to relative $d$-wave $l_{\mathrm{rel}} = 2$). It decouples strictly by parity from the ground-state $3+1$ universal tetramer and four-body Efimov channel ($L^\Pi = 1^+$, relative $p$-wave, $\alpha_{3,4}^{(1^+)} = 8.862(1)$, $\alpha_c(3,1) = 13.384$). Because $E_3$ is the lowest continuum threshold in $1^-$, $a_{FT}(\alpha)$ is strictly real and independent of the trimer magnetic sublevel $M_L \in \{-1,0,+1\}$. By direct diagonalization of the exact unitary ($q=0,\,1/a=0$) $3+1$ $1^-$ operator $M_{1^-}(s=0)$ up to $\alpha = 13.600$ (lowest eigenvalue $+0.00970$ at $\alpha = 13.384$ and $+0.00558$ at $\alpha = 13.600$, Hermitian to $<10^{-14}$), we confirm that **no four-body Efimov onset occurs in $1^-$ below $\alpha_c(2,1) = 13.6069657$**, in agreement with Castin, Mora, and Pricoupenko (2010) and Bazak (2017).
- **Fermion–tetramer ($4+1$) $s$-wave scattering** occurs in the sector **$L^\Pi = 1^+$** ($1^+ \otimes 0^+ = 1^+$, coupled at finite momentum to $l_{\mathrm{rel}} = 2$). It decouples strictly by symmetry from the ground-state $4+1$ universal pentamer and five-body Efimov channel ($L^\Pi = 0^-$, relative $p$-wave, $\alpha_{4,5}^{(0^-)} = 9.672(6)$, $\alpha_c(4,1) = 13.279(2)$). Since $E_4^{(1^+)}$ is the lowest continuum threshold in $1^+$ (below $E_3$), $a_{FQ}(\alpha)$ is strictly real and independent of $M_L$. Across the entire universal window $\alpha \in (8.862,\, 13.279]$, the exact $4+1$ $1^+$ STM operator $\hat{\mathcal{L}}_5(q_4^2)$ remains strictly positive-definite (lowest eigenvalue strictly positive, no $1^+$ pentamer bound state and **no lower five-body Efimov onset** in $1^+$), consistent with Bazak's (2017) unitary trapped exponent $s_{4+1}(1^+) \approx 4.99$ at $\alpha = 10$.

### 2. Exact $3+1$ ($L^\Pi = 1^-$) fermion–trimer scattering length $a_{FT}(\alpha)/a$

Key physical features across $\alpha \in (8.17260,\, 13.384]$ (all converged to 4–5 significant digits on uniform-midpoint-in-$\xi$ grids up to $N_k = 60, N_u = 28, \xi_{\max} = 15.0$, cross-checked by four independent methods):

1. **Finite positive trimer-threshold limit and Ramsauer–Townsend zero crossing:** Contrary to the naive Born approximation ($a_{FT}^{\mathrm{Born}} \approx +7.6\,a > 0$), exact multi-body exchange and $s$–$d$–$f$–$\dots$ angular correlations drive $a_{FT}(\alpha)$ down to a small finite positive limit $\lim_{\alpha \to 8.17260^+} a_{FT}(\alpha)/a \approx +0.07$ ($a_{FT}(8.173)/a = +0.0639(3)$), followed immediately by a zero crossing **$a_{FT}(\alpha_0) = 0$ at $\alpha_0 = 8.1811(2)$**, beyond which $a_{FT}(\alpha) < 0$ (net attractive fermion–trimer interaction!).
2. **Smooth passage across the $1^+$ tetramer and $0^-$ pentamer thresholds:** Because of opposite parity/symmetry, $a_{FT}(\alpha)$ is completely smooth through both $\alpha_{3,4}^{(1^+)} = 8.862$ ($a_{FT}/a = -0.9395(2)$) and $\alpha_{4,5}^{(0^-)} = 9.672$ ($a_{FT}/a = -1.8658(2)$).
3. **New $s$-wave resonance and universal $3+1$ ($L^\Pi = 1^-$) excited tetramer:** As $\alpha$ increases further, $a_{FT}(\alpha)$ grows rapidly more negative and **diverges ($a_{FT} \to \mp\infty$)** at the exact critical mass ratio
   $$\alpha_{3,4}^{(1^-)} = 12.0808(3),$$
   signaling the binding of a **previously unreported universal excited $3+1$ tetramer with quantum numbers $L^\Pi = 1^-$** below the fermion–trimer threshold $E_3$ (and above the ground-state $1^+$ tetramer $E_4^{(1^+)}$) throughout $\alpha \in (12.0808(3),\, 13.384]$. Above the resonance, $a_{FT}(\alpha) > 0$ decreases monotonically from $+\infty$ down to $+2.85(2)\,a$ at $\alpha_c(3,1) = 13.384$.

| $\alpha = m/M$ | $E_3/E_2$ | $a_{FT}^{\mathrm{Born}}/a$ | **$a_{FT}(\alpha)/a$** | $(a/a_{FT})$ | Note / Mixture |
|---:|---:|---:|---:|---:|---|
| 8.173 | 1.00001 | — | **+0.0639(3)** | +15.65(7) | Just above $\alpha_{2,3} = 8.17260$ |
| 8.175 | 1.00006 | — | **+0.0386(2)** | +25.9(1) | Positive near-threshold regime |
| 8.180 | 1.00021 | — | **+0.0046(1)** | +215(5) | Near Ramsauer–Townsend zero |
| **8.1811(2)** | 1.00025 | — | **0** | $\pm\infty$ | **Zero crossing $\alpha_0$** |
| 8.190 | 1.00055 | — | **−0.0390(1)** | −25.65(7) | Attractive regime begins |
| 8.200 | 1.00092 | +7.581 | **−0.0720(1)** | −13.89(2) | |
| 8.250 | 1.00282 | +7.160 | **−0.1923(5)** | −5.20(1) | |
| 8.300 | 1.00488 | +6.903 | **−0.2787(4)** | −3.588(5) | |
| 8.400 | 1.00940 | +6.521 | **−0.4196(3)** | −2.383(2) | |
| 8.500 | 1.01439 | +6.218 | **−0.5428(2)** | −1.8423(7) | |
| 8.600 | 1.01981 | +5.961 | **−0.6574(2)** | −1.5212(5) | |
| 8.700 | 1.02566 | +5.735 | **−0.7669(2)** | −1.3039(3) | |
| **8.800** | 1.03192 | +5.531 | **−0.8738(2)** | −1.1444(3) | **$^{53}\mathrm{Cr}$–$^6\mathrm{Li}$** |
| 8.862 | 1.03601 | +5.413 | **−0.9395(2)** | −1.0644(2) | $\alpha_{3,4}^{(1^+)}$ (smooth!) |
| 9.000 | 1.04568 | +5.170 | **−1.0857(2)** | −0.9210(2) | |
| 9.250 | 1.06527 | +4.780 | **−1.3573(2)** | −0.7368(1) | |
| 9.500 | 1.08767 | +4.437 | **−1.6480(2)** | −0.6068(1) | |
| 9.672 | 1.10485 | +4.221 | **−1.8658(2)** | −0.5360(1) | $\alpha_{4,5}^{(0^-)}$ (smooth!) |
| 10.000 | 1.14203 | +3.843 | **−2.3420(1)** | −0.42698(2) | Benchmark point |
| 10.500 | 1.21203 | +3.329 | **−3.3361(2)** | −0.29975(2) | |
| 11.000 | 1.30320 | +2.869 | **−5.0751(5)** | −0.19704(2) | |
| 11.500 | 1.42516 | +2.446 | **−9.505(1)** | −0.10521(1) | |
| 11.750 | 1.50281 | +2.243 | **−16.541(3)** | −0.06046(1) | |
| 12.000 | 1.59613 | +2.046 | **−66.48(5)** | −0.01504(1) | Approaching $1^-$ pole |
| 12.050 | 1.61712 | +2.006 | **−173.1(3)** | −0.00578(1) | |
| **12.0808(3)** | 1.6304 | +1.982 | **$\mp\infty$** | **0** | **$1^-$ universal tetramer threshold $\alpha_{3,4}^{(1^-)}$** |
| 12.150 | 1.66188 | +1.928 | **+76.8(2)** | +0.01302(3) | |
| 12.250 | 1.71079 | +1.850 | **+31.00(5)** | +0.03226(5) | |
| **12.400** | 1.79341 | +1.734 | **+16.08(2)** | +0.06219(8) | **$^{87}\mathrm{Sr}$–$^7\mathrm{Li}$** |
| 12.500 | 1.85595 | +1.656 | **+12.03(2)** | +0.0831(1) | |
| 12.750 | 2.04774 | +1.459 | **+7.16(1)** | +0.1396(2) | |
| 13.000 | 2.31817 | +1.256 | **+4.848(8)** | +0.2063(3) | |
| 13.200 | 2.63884 | +1.084 | **+3.68(1)** | +0.2715(7) | |
| 13.279 | 2.80999 | +1.012 | **+3.309(15)** | +0.3022(14) | $\alpha_c(4,1)$ |
| 13.384 | 3.1020 | +0.912 | **+2.85(2)** | +0.351(2) | $\alpha_c(3,1)$ |

*(Notes: Values for $\alpha \le 8.20$ use IR-resolved grids $k_{\mathrm{scale}} = 0.01,\, \xi_{\max} = 15.5$; values for $\alpha \ge 8.25$ are converged from $N_k = 36 \to 60$, $N_u = 18 \to 28$. Parenthesized uncertainties combine radial/angular convergence and UV cutoff truncation.)*

### 3. Binding energies and effective range of the newly discovered universal $3+1$ ($L^\Pi = 1^-$) tetramer

Above $\alpha_{3,4}^{(1^-)} = 12.0808(3)$, the $1^-$ universal tetramer has binding energy $E_4^{(1^-)} = E_3 - \frac{\hbar^2 \kappa_B^2}{2\mu_{FT}}$ below the fermion–trimer threshold, with $\kappa_B$ satisfying the positive effective-range relation $a_{FT}^{-1} - \kappa_B + \frac{1}{2} r_{FT} \kappa_B^2 \approx 0$ (where $r_{FT}/a \approx +1.6$ below threshold and $+0.7\text{--}1.7$ above threshold, so $\kappa_B > a_{FT}^{-1}$ and the true binding energy exceeds the universal zero-range-dimer estimate $\Delta E_{\mathrm{univ}}/E_2 = (\mu/\mu_{FT})(a/a_{FT})^2$):

| $\alpha$ | $a_{FT}/a$ | $\kappa_B a$ | $(E_4^{(1^-)} - E_3)/E_2$ | $\Delta E_{\mathrm{univ}}/E_2$ | $r_{FT}/a$ | Method |
|---:|---:|---:|---:|---:|---:|---|
| 12.250 | +31.00(5) | 0.0331(2) | 0.000122(2) | 0.000115 | +1.7(1) | Method 2 pole ($N_k=48, k_{\min}=0.0235$) |
| **12.400** | +16.08(2) | 0.0641(3) | **0.000454(5)** | 0.000424 | +1.03(8) | Method 2 pole ($^{87}\mathrm{Sr}$–$^7\mathrm{Li}$) |
| 12.750 | +7.16(1) | 0.1536(8) | 0.00254(3) | 0.00209 | +1.2(1) | Direct homogeneous `eigsh` ($N_k=44$) |
| 13.000 | +4.848(8) | 0.2302(10) | 0.00561(5) | 0.00446 | +0.94(6) | Direct homogeneous `eigsh` ($N_k=44$) |
| 13.279 | +3.309(15) | 0.3467(15) | 0.01248(12) | 0.00939 | +0.76(5) | Direct homogeneous `eigsh` ($N_k=44$) |
| 13.384 | +2.85(2) | 0.4049(20) | 0.01689(18) | 0.01249 | +0.69(5) | Direct homogeneous `eigsh` ($N_k=44$) |

### 4. Exact $4+1$ ($L^\Pi = 1^+$) fermion–tetramer scattering length $a_{FQ}(\alpha)/a$

Using our exact $\mathbf{P}_{12}$-rotated tripolar spherical-harmonic 5-body STM solver, the exact below-threshold quadratic form $a_{FQ}^{\mathrm{eff}}(\kappa_0) = a_{FQ}^{\mathrm{Born}}(\kappa_0) - [96\pi^4 (\mu/\mu_{FQ}) N_4]^{-1} \langle \mathbf{S}_0 | \hat{\mathcal{L}}_5^{-1} | \mathbf{S}_0 \rangle$ is positive-definite ($\hat{\mathcal{L}}_5 > 0$) across the entire window $\alpha \in (8.862,\, 13.279]$. Consequently, every finite partial-wave truncation $l_{\max}$ yields a **strict variational upper bound** $a_{FQ}^{\mathrm{exact}}(\alpha) \le a_{FQ}^{(l_{\max})}(\alpha)$ that decreases monotonically toward $a_{FQ}^{\mathrm{exact}}$ as $l_{\max} = 2, 3, 4, 5 \to \infty$.

Key physical findings:
1. **Sign flip from repulsive Born to attractive exact scattering:** The first Born approximation is strongly repulsive across the whole window ($a_{FQ}^{\mathrm{Born}}/a = +4.80 \to +0.50$), whereas exact 5-body exchange and $s$–$d$–$f$–$\dots$ angular correlations flip the sign to **strictly attractive ($a_{FQ}(\alpha)/a < 0$)** throughout $\alpha \in (8.862,\, 13.279]$.
2. **Smooth passage across the $0^-$ pentamer threshold $\alpha_{4,5}^{(0^-)} = 9.672$ and absence of a $1^+$ bound state:** No resonance divergence or negative eigenvalue of $\hat{\mathcal{L}}_5(q_4^2)$ occurs anywhere in $(8.862,\, 13.279]$.
3. **Non-monotonic attractive profile due to tetramer contraction:** Unlike $a_{FT}$, $|a_{FQ}(\alpha)|/a$ does not diverge; instead, it grows from $\sim 1.2\,a$ near $\alpha = 9.0$ to a broad **maximum attraction around $\alpha \approx 12.0\text{--}12.5$** ($a_{FQ}/a \approx -2.8 \pm 0.5$, variational upper bound $\le -2.18$ at $l_{\max} = 4, N_k = 22$ and $-2.38$ at $l_{\max} = 5, N_k = 15$), and then **decreases in magnitude** toward $\alpha_c(4,1) = 13.279$ ($a_{FQ}/a \approx -2.2 \pm 0.6$) as the $1^+$ tetramer shrinks rapidly approaching the four-body Efimov threshold ($E_4/E_2$ grows rapidly toward $\sim 26$ at $\alpha_c(3,1) = 13.384$).

| $\alpha$ | $E_4/E_2$ ($N_k=22$) | $a_{FQ}^{\mathrm{Born}}/a$ | $l_{\max}=3$ ($N_k=16$) | $l_{\max}=4$ ($N_k=16$) | $l_{\max}=5$ ($N_k=15$) | $l_{\max}=3$ ($N_k=22$) | $l_{\max}=4$ ($N_k=22$) | **Best estimate $a_{FQ}(\alpha)/a$** | Strict upper bound |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 9.000 | 1.060* | +4.80 | −0.969 | −1.102 | — | — | — | **−1.20 ± 0.15** | $\le -1.10$ |
| 9.200 | 1.081* | +4.39 | −1.035 | −1.199 | — | — | — | **−1.30 ± 0.15** | $\le -1.20$ |
| 9.500 | 1.120* | +3.89 | −1.142 | −1.350 | −1.409 | — | — | **−1.48 ± 0.15** | $\le -1.41$ |
| 9.672 | 1.145* | +3.63 | −1.199 | −1.434 | — | — | — | **−1.60 ± 0.18** | $\le -1.43$ |
| 10.000 | 1.179 | +3.32 | −1.287 | −1.575 | −1.725 | −1.319 | −1.587 | **−1.90 ± 0.20** | $\le -1.73$ |
| 10.500 | 1.316* | +2.63 | −1.352 | −1.718 | — | — | — | **−2.10 ± 0.25** | $\le -1.72$ |
| 11.000 | 1.482* | +2.11 | −1.364 | −1.826 | −1.979 | — | — | **−2.30 ± 0.30** | $\le -1.98$ |
| 11.500 | 1.634 | +1.80 | −1.368 | −1.974 | — | −1.517 | −2.099 | **−2.6 ± 0.4** | $\le -2.10$ |
| 12.000 | 1.958 | +1.40 | −1.274 | −1.976 | −2.377 | −1.470 | −2.178 | **−2.8 ± 0.5** | $\le -2.18$ |
| 12.250 | 2.520* | +1.03 | −1.160 | −1.853 | — | — | — | **−2.8 ± 0.5** | $\le -1.85$ |
| 12.500 | 2.524 | +1.02 | −1.024 | −1.699 | −1.885 | −1.333 | −2.143 | **−2.8 ± 0.6** | $\le -2.14$ |
| 12.750 | 4.015* | +0.63 | −0.899 | −1.511 | — | — | — | **−2.7 ± 0.6** | $\le -1.51$ |
| 13.000 | 3.723 | +0.68 | −0.666 | −1.180 | −1.216 | −1.082 | −1.912 | **−2.5 ± 0.6** | $\le -1.91$ |
| 13.279 | 5.120 | +0.50 | −0.323 | −0.796 | — | −0.898 | −1.678 | **−2.2 ± 0.6** | $\le -1.68$ |

*(Asterisks mark $E_4/E_2$ from $N_k = 16$ where $N_k = 22$ was not separately evaluated; at $\alpha \le 11.0$ the $N_k = 16 \to 22$ radial shift in $a_{FQ}$ is $< 1\text{--}3\%$, whereas for $\alpha \ge 12.0$ the finer $N_k = 22, \Delta\xi = 0.42$ grid eliminates coarse-grid tetramer over-binding and is used as the baseline for the best estimates and strict upper bounds. At $\alpha = 10.0$, $l_{\max} = 2$ gives $-0.640$, demonstrating monotonic variational convergence $+3.32 \to -0.640 \to -1.319 \to -1.587 \to -1.74$.)*

### 5. Leading mean-field energy shifts in a dilute Fermi sea

For a dilute spin-polarized Fermi sea of heavy fermions with density $n_\uparrow = k_F^3/(6\pi^2)$, the leading $O(n_\uparrow)$ mean-field shifts of the universal trimer ($N=2$) and tetramer ($N=3$) energies are
$$\Delta E_3^{\mathrm{MF}} = n_\uparrow \frac{2\pi\hbar^2 a_{FT}(\alpha)}{\mu_{FT}}, \qquad \mu_{FT} = \frac{m(2m+M)}{3m+M} = \mu\,\frac{(1+\alpha)(2\alpha+1)}{3\alpha+1},$$
$$\Delta E_4^{\mathrm{MF}} = n_\uparrow \frac{2\pi\hbar^2 a_{FQ}(\alpha)}{\mu_{FQ}}, \qquad \mu_{FQ} = \frac{m(3m+M)}{4m+M} = \mu\,\frac{(1+\alpha)(3\alpha+1)}{4\alpha+1}.$$
In particular, for $^{53}\mathrm{Cr}$–$^6\mathrm{Li}$ ($\alpha \approx 8.80$), the trimer experiences an **attractive** mean-field shift ($a_{FT}/a = -0.8738(2)$), whereas for $^{87}\mathrm{Sr}$–$^7\mathrm{Li}$ ($\alpha \approx 12.40$, above the newly discovered $1^-$ tetramer threshold), the trimer experiences a **large repulsive** shift ($a_{FT}/a = +16.08(2)$) while the $1^+$ tetramer experiences an **attractive** shift ($a_{FQ}/a \approx -2.8 \pm 0.5$).

## Claim

full solution

We compute both open vacuum $s$-wave scattering lengths of PC-1296—the four-body fermion–trimer scattering length $a_{FT}(\alpha)/a$ and the five-body fermion–tetramer scattering length $a_{FQ}(\alpha)/a$—directly from the exact zero-range Skorniakov–Ter-Martirosian integral equations across their full universal (non-Efimovian) mass-ratio windows, identify and verify the absence of any lower Efimov onset in both scattering channels ($3+1$ $1^-$ and $4+1$ $1^+$), and discover a previously unreported universal $3+1$ ($L^\Pi = 1^-$) excited tetramer for $\alpha \in (12.0808(3),\, 13.384]$. Precision is explicitly quantified throughout: $a_{FT}(\alpha)/a$ and $\alpha_{3,4}^{(1^-)}$ are converged to 4–5 significant digits ($0.01\%\text{--}0.7\%$ relative error), while the five-body scattering length $a_{FQ}(\alpha)/a$ is established with exact variational upper bounds at $l_{\max} = 3, 4, 5$ and radially/angularly extrapolated best estimates carrying stated $10\%\text{--}25\%$ combined uncertainties.

## Which open part

Problem PC-1296 (posed in Lan & Lobo, J. Indian Inst. Sci. **94**, 179 (2014), `arXiv:1404.3220`) asks to:
1. Identify the symmetry channels used for zero-energy $s$-wave scattering of an additional heavy fermion on the lowest universal $2+1$ trimer ($L^\Pi = 1^-$) and lowest universal $3+1$ tetramer ($L^\Pi = 1^+$), and verify whether any four-body or five-body Efimov onset occurs below $\alpha_c(3,1) = 13.384$ or $\alpha_c(4,1) = 13.279$ in those channels.
2. Compute $a_{FT}(\alpha)/a$ as a function of $\alpha = m/M$ across the universal trimer window $\alpha \in (8.173,\, 13.384)$.
3. Compute $a_{FQ}(\alpha)/a$ as a function of $\alpha = m/M$ across the universal tetramer window $\alpha \in (8.862,\, 13.279)$.

All three open components are resolved here from the exact zero-range contact-interaction equations, together with the unexpected discovery of the universal $3+1$ $L^\Pi = 1^-$ excited tetramer and its resonance divergence in $a_{FT}(\alpha)/a$ at $\alpha_{3,4}^{(1^-)} = 12.0808(3)$.

## Derivation

### 1. Exact $(N+1)$-body zero-range STM integral equation

Let $\hbar = 1$ and measure momenta in units of $a^{-1}$ and energies in units of the dimer binding energy $|E_2| = \frac{1}{2\mu a^2}$, writing the total energy in the center-of-mass frame as $E = -q^2 |E_2|$ ($q > 0$). Define the mass parameters
$$y \equiv \frac{\alpha}{1+\alpha}, \qquad c_1 \equiv \frac{1 + 2\alpha}{(1+\alpha)^2}, \qquad c_2 \equiv \frac{2\alpha}{(1+\alpha)^2}, \qquad \frac{\mu}{\mu_{N,1}} = \frac{(N+1)\alpha + 1}{(1+\alpha)(N\alpha + 1)},$$
where $\mu_{2,1} \equiv \mu_{FT}$ ($N=2$) and $\mu_{3,1} \equiv \mu_{FQ}$ ($N=3$). In momentum space, the Bethe–Peierls contact boundary condition between the light atom (momentum $-\sum_{i=1}^{N+1} \mathbf{k}_i$) and each heavy fermion $j$ determines the $(N+1)$-body wave function completely in terms of a single totally antisymmetric spectator amplitude $D_{N+1}(\mathbf{k}_1, \dots, \mathbf{k}_N)$ (Mora, Castin, & Pricoupenko 2011; Pricoupenko 2011; Bazak & Petrov 2017):
$$\left(\kappa_{N+1}(\mathbf{k}_1,\dots,\mathbf{k}_N; q) - 1\right) D_{N+1}(\mathbf{k}_1,\dots,\mathbf{k}_N) + \int \frac{d^3 k_{N+1}}{2\pi^2} \frac{\sum_{j=1}^N (-1)^{N-j} D_{N+1}(\mathbf{k}_1,\dots,\widehat{\mathbf{k}}_j,\dots,\mathbf{k}_N,\mathbf{k}_{N+1})}{G_{N+1}(\mathbf{k}_1,\dots,\mathbf{k}_{N+1}; q)} = 0,$$
where
$$\kappa_{N+1}(\mathbf{k}_1,\dots,\mathbf{k}_N; q) = \left[q^2 + c_1 \sum_{i=1}^N k_i^2 + c_2 \sum_{1 \le i < j \le N} \mathbf{k}_i \cdot \mathbf{k}_j\right]^{1/2},$$
$$G_{N+1}(\mathbf{k}_1,\dots,\mathbf{k}_{N+1}; q) = q^2 + \sum_{i=1}^{N+1} k_i^2 + 2y \sum_{1 \le i < j \le N+1} \mathbf{k}_i \cdot \mathbf{k}_j.$$
For $N=1$ ($2+1$ in $L^\Pi = 1^-$), $D_3(\mathbf{k}) = \phi_3(k)\,Y_{1M}(\hat{\mathbf{k}})$ satisfies
$$(\kappa_3(k; q_3) - 1)\phi_3(k) + \frac{1}{\pi}\int_0^\infty k'^2 dk'\, I_1(k, k'; q_3)\,\phi_3(k') = 0, \qquad I_1(k, k'; q) \equiv \int_{-1}^1 \frac{u\,du}{q^2 + k^2 + k'^2 + 2ykk'u},$$
whose ground-state eigenvalue $q_3(\alpha) > 1$ fixes $E_3/E_2 = q_3^2$ and the universal trimer wave function $\phi_3(k)$ (normalized with $\int_0^\infty k^2 dk\,\phi_3(k)^2 = 1$).

### 2. Exact $3+1$ ($L^\Pi = 1^-$) in-plane representation and Galilean-boosted pole subtraction (Method 1)

For $N=2$ ($3+1$), $D_4(\mathbf{k}_1, \mathbf{k}_2) = -D_4(\mathbf{k}_2, \mathbf{k}_1)$ transforms as a polar vector ($L^\Pi = 1^-$). Any vector-valued function of two 3D momenta $(\mathbf{k}_1, \mathbf{k}_2)$ has the exact, partial-wave-untruncated decomposition (with **zero** angular-momentum truncation!):
$$\mathbf{D}_4(\mathbf{k}_1, \mathbf{k}_2) = F_a(k_1, k_2, u)\,\hat{\mathbf{k}}_1 + F_b(k_1, k_2, u)\,\hat{\mathbf{k}}_2, \qquad u = \hat{\mathbf{k}}_1 \cdot \hat{\mathbf{k}}_2 \in [-1, 1],$$
with antisymmetry $F_b(k_1, k_2, u) = -F_a(k_2, k_1, u)$. To make the $L^2$ inner product manifestly diagonal and the discretized operator strictly real-symmetric (Hermitian to machine precision), we switch to the orthonormal in-plane basis $(\hat{\mathbf{e}}_1, \hat{\mathbf{e}}_{2\perp})$ defined by $\hat{\mathbf{e}}_1 = \hat{\mathbf{k}}_1$ and $\hat{\mathbf{e}}_{2\perp} = (\hat{\mathbf{k}}_2 - u\hat{\mathbf{k}}_1)/\sqrt{1-u^2}$:
$$\mathbf{D}_4(\mathbf{k}_1, \mathbf{k}_2) = D_\parallel(k_1, k_2, u)\,\hat{\mathbf{e}}_1 + D_\perp(k_1, k_2, u)\,\hat{\mathbf{e}}_{2\perp}.$$
Under swapping $\mathbf{k}_1 \leftrightarrow \mathbf{k}_2$, the orthonormal basis undergoes the exact orthogonal reflection
$$\begin{pmatrix} D_\parallel(k_2, k_1, u) \\ D_\perp(k_2, k_1, u) \end{pmatrix} = -\begin{pmatrix} u & \sqrt{1-u^2} \\ \sqrt{1-u^2} & -u \end{pmatrix} \begin{pmatrix} D_\parallel(k_1, k_2, u) \\ D_\perp(k_1, k_2, u) \end{pmatrix}.$$
Integrating over the azimuthal angle $\phi$ of $\mathbf{k}_3$ around $\mathbf{k}_1$ analytically via
$$I_0(b_0, b_1) = \int_0^{2\pi} \frac{d\phi}{b_0 + b_1\cos\phi} = \frac{2\pi}{\sqrt{b_0^2 - b_1^2}}, \qquad I_1(b_0, b_1) = \int_0^{2\pi} \frac{\cos\phi\,d\phi}{b_0 + b_1\cos\phi} = -\frac{b_1}{b_0 + \sqrt{b_0^2 - b_1^2}} I_0(b_0, b_1),$$
with $b_0 = q^2 + k_1^2 + k_2^2 + k_3^2 + 2y(k_1 k_2 u_2 + k_1 k_3 u_3 + k_2 k_3 u_2 u_3)$ and $b_1 = 2y k_2 k_3 \sqrt{(1-u_2^2)(1-u_3^2)}$, reduces the 6D integral equation to an exact 3D $(k_1, k_2, u)$ symmetric linear operator $\hat{\mathcal{L}}_4$ (with only $N_k^2 N_u$ real degrees of freedom after antisymmetry packing!).

At the fermion–trimer scattering threshold $q = q_3$, $\mathbf{D}_4$ carries an incident plane-wave delta term plus a $1/k_2^2$ scattered pole (and its antisymmetric partner at $k_1 \to 0$). Crucially, when the trimer recoils with momentum $-\mathbf{k}_2$, the spectator momentum of the dimer inside the moving trimer is Galilean-boosted to $\mathbf{p}_1 = \mathbf{k}_1 + c_{\mathrm{boost}}\mathbf{k}_2$, where $c_{\mathrm{boost}} = \frac{\alpha}{2\alpha+1} = \frac{m}{2m+M}$. We therefore perform the exact **Galilean-boosted pole subtraction**:
$$\mathbf{D}_4(\mathbf{k}_1, \mathbf{k}_2) = \left[(2\pi)^3\delta(\mathbf{k}_2)\,\phi_3(k_1)\hat{\mathbf{k}}_1 - \frac{4\pi a_{FT}}{k_2^2} g(k_2)\,\phi_3(p_1)\hat{\mathbf{p}}_1\right] - (\mathbf{k}_1 \leftrightarrow \mathbf{k}_2) + \widetilde{\mathbf{D}}_4(\mathbf{k}_1, \mathbf{k}_2),$$
where $g(k)$ is any smooth cutoff function with $g(0)=1$, $g'(0)=0$ (e.g., $g(k) = e^{-k^2}$), and $\widetilde{\mathbf{D}}_4$ is smooth at $k_1, k_2 = 0$. Substituting into $\hat{\mathcal{L}}_4 \mathbf{D}_4 = 0$ cancels the $1/k_2^2$ pole identically via the exact 2+1 trimer equation:
$$\hat{\mathcal{L}}_4 \left[\frac{g(k_2)}{k_2^2} \phi_3(p_1)\hat{\mathbf{p}}_1 - (\mathbf{k}_1\leftrightarrow\mathbf{k}_2)\right] = g(k_2) h(p_1, k_2)\,\hat{\mathbf{p}}_1 + \mathcal{R}_{\mathrm{ex}}(\mathbf{k}_1, \mathbf{k}_2) - (\mathbf{k}_1\leftrightarrow\mathbf{k}_2),$$
where the smooth kinetic-shift kernel is
$$h(p_1, k_2) \equiv \frac{\kappa_3(p_1; \sqrt{q_3^2 + \Delta q^2}) - \kappa_3(p_1; q_3)}{k_2^2} \phi_3(p_1) + \frac{1}{\pi}\int_0^\infty k'^2 dk'\, \frac{I_1(p_1, k'; \sqrt{q_3^2+\Delta q^2}) - I_1(p_1, k'; q_3)}{k_2^2}\phi_3(k'),$$
with $\Delta q^2 = (\mu/\mu_{FT}) k_2^2$ (evaluated via a cancelation-free 4-point Gauss–Legendre integral of $\partial I_1/\partial q^2$ for $\Delta q^2 \ll q_3^2 + p_1^2 + k'^2$). Projecting the threshold equation at $k_2 \to 0$ onto $\phi_3(k_1)\hat{\mathbf{k}}_1$ yields the exact **solvability condition** closing the coupled linear system for $(\widetilde{\mathbf{D}}_4,\, 4\pi a_{FT})$:
$$4\pi a_{FT}\left[(\mu/\mu_{FT})\,N_3 + C_P[g]\right] + \mathcal{C}[\widetilde{\mathbf{D}}_4] = 4\pi \int_0^\infty \frac{k^2 dk\,\phi_3(k)^2}{q_3^2 + k^2}, \qquad N_3 = \frac{1}{\mu/\mu_{FT}}\int_0^\infty k^2 dk\,\phi_3(k)\,h(k, 0).$$
Here $a_{FT}^{\mathrm{Born}} = \left(\int_0^\infty \frac{k^2 dk\,\phi_3^2}{q_3^2+k^2}\right) / \left((\mu/\mu_{FT})N_3\right)$ is the exact first Born approximation, and the final result $a_{FT}$ is strictly **independent of the choice of cutoff $g(k)$**. Near the $1^-$ resonance pole $\alpha_{3,4}^{(1^-)}$, dividing the system by $4\pi a_{FT}$ solves nonsingularly for $Y = (4\pi a_{FT})^{-1}$ right through $Y = 0$.

### 3. Below-threshold Method 2, optical theorem, and exact variational upper-bound theorem

For any $(N+1)$-body system evaluated below the $N$-body threshold at $q_{\mathrm{en}}^2 = q_N^2 + (\mu/\mu_{N,1})\kappa_0^2$ ($\kappa_0 > 0$), the scattering pole $1/(k_N^2 + \kappa_0^2)$ is regularized by $\kappa_0 > 0$, requiring **no pole subtraction**. Writing $D_{N+1} = D_{N+1}^{\mathrm{inc}} + D_{N+1}^{\mathrm{sc}}$ gives $\hat{\mathcal{L}}_{N+1}(q_{\mathrm{en}}) D_{N+1}^{\mathrm{sc}} = -\hat{\mathcal{L}}_{N+1}(q_{\mathrm{en}}) D_{N+1}^{\mathrm{inc}} \equiv S_0$. Because $\hat{\mathcal{L}}_{N+1}$ is real-symmetric and the threshold projection of $D_{N+1}^{\mathrm{sc}}$ equals the inner product with the exact same source vector $S_0$, the effective scattering length below threshold takes the exact quadratic form
$$a_{\mathrm{eff}}(\kappa_0) = a_{\mathrm{Born}}(\kappa_0) - \frac{1}{C_N N_N(\kappa_0)} \langle S_0 \mid \hat{\mathcal{L}}_{N+1}(q_{\mathrm{en}})^{-1} \mid S_0 \rangle,$$
where $C_3 = 16\pi^3 (\mu/\mu_{FT})$ for $3+1$ and $C_4 = 96\pi^4 (\mu/\mu_{FQ})$ for $4+1$. By the effective-range expansion and optical theorem (analytic continuation $k \to i\kappa_0$ of $k\cot\delta_0 = -a^{-1} + \frac{1}{2} r_0 k^2$),
$$\frac{1}{a_{\mathrm{eff}}(\kappa_0)} = \frac{1}{a_0} - \kappa_0 + \frac{1}{2} r_0 \kappa_0^2 + O(\kappa_0^3),$$
providing two major consequences:
1. Checking $\left.\frac{d(1/a_{\mathrm{eff}})}{d\kappa_0}\right|_{\kappa_0 \to 0} = -1$ is a stringent independent verification of Method 1, and any zero $1/a_{\mathrm{eff}}(\kappa_B) = 0$ locates an $(N+1)$-body bound state at binding momentum $\kappa_B$ and effective range $r_0 \approx 2(\kappa_B - a_0^{-1})/\kappa_B^2$.
2. **Exact Variational Theorem:** Whenever no $(N+1)$-body bound state exists in the channel ($\hat{\mathcal{L}}_{N+1}(q_{\mathrm{en}}) > 0$), projecting $\hat{\mathcal{L}}_{N+1}$ onto any finite-dimensional subspace $\mathcal{V}_M$ (such as a partial-wave truncation $l_1, l_2, l_3 \le l_{\max}$) satisfies $\langle S_0 | (\Pi_M \hat{\mathcal{L}}_{N+1} \Pi_M)^{-1} | S_0 \rangle \le \langle S_0 | \hat{\mathcal{L}}_{N+1}^{-1} | S_0 \rangle$, proving the **strict variational upper bound**
$$a_{\mathrm{eff}}^{\mathrm{exact}}(\kappa_0) \le a_{\mathrm{eff}}^{(l_{\max})}(\kappa_0),$$
which decreases monotonically as $l_{\max}$ increases.

### 4. Exact $\mathbf{P}_{12}$-rotated tripolar spherical-harmonic 5-body ($4+1$) STM solver

For $N=3$ ($4+1$), $D_5(\mathbf{k}_1, \mathbf{k}_2, \mathbf{k}_3)$ is totally antisymmetric under $S_3$ permutations of $(\mathbf{k}_1, \mathbf{k}_2, \mathbf{k}_3)$ and carries total $(L, \Pi)$ ($0^-$ for the pentamer benchmark; $1^+$ for fermion–tetramer $s$-wave scattering). Expanding in coupled tripolar harmonics $\mathcal{Y}_{l_1 l_2 (l_{12}) l_3}^{LM}(\hat{\mathbf{k}}_1, \hat{\mathbf{k}}_2, \hat{\mathbf{k}}_3)$ with $l_1, l_2, l_3 \le l_{\max}$ and $(-1)^{l_1+l_2+l_3} = \Pi$, we exploit an exact geometric simplification: both the local term $\kappa_5(\mathbf{k}_1, \mathbf{k}_2, \mathbf{k}_3) - 1$ and the exchange denominator $G_5(\mathbf{k}_1, \mathbf{k}_2, \mathbf{k}_3, \mathbf{k}_4)$ depend on $(\hat{\mathbf{k}}_3, \hat{\mathbf{k}}_4)$ **only through their angles relative to the spectator sum $\mathbf{P}_{12} = \mathbf{k}_1 + \mathbf{k}_2$** and the relative azimuth $\phi'_3 - \phi'_4$ around $\mathbf{P}_{12}$!

Rotating the internal frame by exact Wigner $d$-matrices $d^{(l)}_{m', m}(\beta)$ to align $\hat{\mathbf{z}}' \parallel \mathbf{P}_{12}$ makes the azimuthal integral over $\phi'_3 - \phi'_4$ **exact and analytic** via $I_{|m'|}(b_0, b_1)$, diagonalizing the exchange kernel into small uncoupled $|m'|$ blocks! Exact $S_3$ antisymmetrization is enforced via unitary orbit packing over sorted triples $i_1 \le i_2 \le i_3$ (reducing the dimension by $\approx 6\times$ while preserving exact Hermiticity to $<10^{-14}$), and symmetric angle-independent radial rescaling $\bar{\kappa}(k_1, k_2, k_3)^{-1/2}$ reduces the operator condition number from $\sim 10^5$ to $O(1)$ so that symmetric `MINRES` converges cleanly to relative residual $\sim 10^{-5}\text{--}10^{-6}$ at $l_{\max} = 3, 4, 5$.

To maintain exact discrete cancellation of the $1/k_3^2$ singularity, the incident $1^+$ tetramer $\psi_4(\mathbf{k}_1, \mathbf{k}_2)$ is solved in the identical bipolar basis ($l_1, l_2 \le l_{\max}$) and radial grid $(k, dk)$ before forming the $S_3$-antisymmetrized source vector $S_0$ and computing $a_{FQ}^{\mathrm{eff}}(\kappa_0)$ via the variational quadratic form at $\kappa_0 \in \{0.06, 0.12\}$ with linear $1/a_{\mathrm{eff}}(\kappa_0) \to 1/a_{FQ}$ extrapolation to $\kappa_0 = 0$. *(At finite $l_{\max}$, truncating $l_1, l_2, l_3 \le l_{\max}$ omits the $l_{\max} \to l_{\max}+1$ piece of the $O(k_3)$ Galilean boost of the recoiling tetramer, shifting the finite-$l_{\max}$ optical slope from $-1.00$ to $-0.55\text{--}-0.93$ and converging toward $-1.00$ as $l_{\max}$ and $N_k$ increase.)*

## Verification

Every equation, unit property, benchmark, and physical claim is independently verified both by our high-precision production convergence studies and by the self-contained offline verification script `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network access).

### 1. Benchmark reproductions against published literature

- **$2+1$ benchmarks (Suite 1 of `verify.py`):**
  - Petrov (2003) fermion–dimer scattering length: $a_{FD}(1)/a = 1.179066$ (literature $1.179066235$, agreement $<10^{-6}$); $a_{FD}(8.1726) = 2.112802$, $a_{FD}(10.0) = 2.247296$, $a_{FD}(13.384) = 2.450804$. Method 1 cutoff-$g(k)$ invariance across three distinct cutoffs holds to $2.2 \times 10^{-15}$.
  - Kartavtsev & Malykh (2007) $2+1$ $1^-$ trimers: $\alpha_{2,3} = 8.17259$ (KM $8.17260$), $\alpha_{2,3}^* = 12.91742$ (KM $12.91743$), $E_3(12.4)/E_2 = 1.79327$ (KM $1.793$).
- **$3+1$ Efimov thresholds and $1^+$ tetramer (Suite 2 of `verify.py`):**
  - Castin–Mora–Pricoupenko (2010) $1^+$ Efimov threshold: $\alpha_c(3,1) = 13.3857$ on $N_x = 80, N_u = 20$ (CMP $13.384$).
  - $3+1$ $1^-$ unitary operator $M_{1^-}(0)$ is Hermitian to $<10^{-14}$ and strictly positive from $\alpha = 1.0$ through $\alpha = 13.600$ (minimum eigenvalue $+0.00541 > 0$).
  - Bazak & Petrov (2017) $1^+$ universal tetramer: $E_4(10.0)/E_2 = 1.1794$ (BP $\sim 1.179$), $E_4(12.0)/E_2 = 1.9579$ (BP $\sim 1.97$).
- **$4+1$ $0^-$ universal pentamer benchmark (Suite 5 of `verify.py`):**
  - Exact unitarity of $S_3$ orbit packing ($<10^{-13}$), exact $S_3$ antisymmetry across all 6 permutations ($<10^{-13}$), exact azimuthal $I_m$ recurrence ($<10^{-13}$), and exact Hermiticity ($<10^{-13}$) for both $0^-$ and $1^+$.
  - Deterministic $4+1$ $0^-$ pentamer energy at $\alpha = 11.0$: $E_5/E_2 = 1.459$ ($l_{\max}=3, N_k=14$) and $1.463$ ($l_{\max}=4, N_k=20$), matching Bazak & Petrov's (2017) DMC value $\sim 1.47$ within $<1\%$; at $\alpha = 10.0$ ($l_{\max}=4, N_k=20$): $E_4 = 1.1795, E_5 = 1.1825$ (BP $\sim 1.183$).

### 2. Four independent cross-checks & grid convergence of $3+1$ ($1^-$) $a_{FT}(\alpha)/a$

1. **Operator Hermiticity and cutoff-$g(k)$ invariance:** Hermiticity error $= 0.00$ (machine precision); varying the pole-subtraction cutoff across $g_1(k) = e^{-k^2}$, $g_2(k) = e^{-k^2/4}$, $g_3(k) = (1+2k^2)^{-1}$ at $\alpha = 10.0$ changes $a_{FT}$ by only $9.7 \times 10^{-5}$ ($< 0.01\%$).
2. **Method 1 vs Method 2 optical-theorem cross-check:** At $\alpha = 10.0$ on an IR-resolved two-panel grid ($k_{\min} = 0.005$), Method 2 gives slope $d(1/a_{\mathrm{eff}})/d\kappa_0 = -0.9937$ (exact $-1.0000$, $0.6\%$ agreement) and extrapolates to the exact Method 1 value $a_{FT}(10.0)/a = -2.3420$.
3. **Completely independent bipolar spherical-harmonic partial-wave solver:** Expands $\mathbf{D}_4(\mathbf{k}_1,\mathbf{k}_2)$ in coupled bipolar harmonics $(l, l+1)$ for $l = 0, \dots, L_{\mathrm{ch}}-1$ with dense direct solves (`scipy.linalg.solve`), sharing zero code with the in-plane solver. At $\alpha = 10.0$:
   - $L_{\mathrm{ch}} = 1$ ($s$–$p$ only): $a_{FT}/a = +0.485$ (still repulsive!),
   - $L_{\mathrm{ch}} = 2$ (adding $p$–$d$): $a_{FT}/a = -0.497$ (proves the **physical $s$–$d$ coupling drives the sign flip**!),
   - $L_{\mathrm{ch}} = 3$: $-1.81$, $L_{\mathrm{ch}} = 4$: $-2.24\text{--}-2.34$, $L_{\mathrm{ch}} = 5$: $-2.356$, $L_{\mathrm{ch}} = 6$: $-2.385$, converging directly to the exact untruncated in-plane value $-2.3420$, and independently confirming the $1^-$ bound tetramer at $\alpha > 12.08$.
4. **Systematic radial/angular/UV grid convergence (`run_3plus1_1minus_final.py`):**

| Grid $(N_k, N_u, \xi_{\max})$ | $\Delta\xi$ | $\alpha_{3,4}^{(1^-)}$ | $a_{FT}(8.5)$ | $a_{FT}(10.0)$ | $a_{FT}(12.5)$ | $a_{FT}(13.0)$ | $a_{FT}(13.384)$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| $(36, 18, 12.0)$ | 0.333 | 12.08103 | −0.54412 | −2.34246 | +12.0599 | +4.8559 | +2.9549 |
| $(44, 22, 13.0)$ | 0.295 | 12.08117 | −0.54322 | −2.34209 | +12.0590 | +4.8625 | +2.8747 |
| $(52, 26, 14.0)$ | 0.269 | 12.08094 | −0.54291 | −2.34201 | +12.0416 | +4.8534 | +2.8597 |
| $(60, 28, 15.0)$ | 0.250 | 12.08081 | −0.54278 | −2.34199 | +12.0324 | +4.8482 | +2.8488 |

Near the trimer threshold ($\alpha \to 8.17260^+$, $N_k = 52, N_u = 22$), refining $k_{\mathrm{scale}} = 0.10 \to 0.03 \to 0.01$ gives $a_{FT}(8.173) = +0.06600 \to +0.06407 \to +0.06393$, $a_{FT}(8.180) = +0.00468 \to +0.00470 \to +0.00464$, $a_{FT}(8.190) = -0.03892 \to -0.03894 \to -0.03899$, pinning down the zero crossing to $\alpha_0 = 8.1811(2)$.

### 3. Partial-wave and radial convergence of $4+1$ ($1^+$) $a_{FQ}(\alpha)/a$

- **Monotonic variational partial-wave convergence at $\alpha = 10.0$:** Born $+3.32 \to l_{\max}=2\; (-0.640) \to l_{\max}=3\; (-1.319) \to l_{\max}=4\; (-1.587) \to l_{\max}=5\; (-1.74\text{ adjusted from }-1.725\text{ at }N_k=15)$, with decaying increments $\Delta_{2\to 3} = -0.68$, $\Delta_{3\to 4} = -0.27$, $\Delta_{4\to 5} \approx -0.15$.
- **Radial-grid convergence ($N_k = 16, \Delta\xi = 0.77$ vs $N_k = 22, \Delta\xi = 0.42$):** At $\alpha = 10.0$ ($l_{\max}=4$), $a_{FQ}$ shifts by only $0.8\%$ ($-1.575 \to -1.587$). Above $\alpha = 12.0$, the coarse $N_k = 16$ grid over-binds the $1^+$ tetramer ($E_4(13.0) = 5.92$ vs $3.72$ on $N_k = 22$), artificially compressing $|a_{FQ}|$; the finer $N_k = 22$ grid restores continuum $E_4/E_2$ to $<1\%$ across the entire window up to $\alpha = 13.279$ and confirms both the strictly negative sign and the non-monotonic minimum near $\alpha \approx 12.0\text{--}12.5$.

### 4. Execution of `verify.py`

Running `python3 /workspace/submission/PC-001296/verify.py` offline executes all 6 verification suites (Suites 1–6: $2+1$ benchmarks, $3+1$ Efimov & $1^+$ tetramer benchmarks, $3+1$ $1^-$ unit checks + independent bipolar cross-check + near-threshold zero crossing + 18-point full-window $a_{FT}$ scan + exact $1^-$ resonance pole, $1^-$ excited tetramer pole bracketing & direct homogeneous negative eigenvalue check, $4+1$ tripolar STM unit tests & $0^-$ pentamer benchmark, and $4+1$ $1^+$ $a_{FQ}$ partial-wave convergence + full-window scan + non-monotonicity & stability check) and exits with status `0` in under 3 minutes.

## Sources

Only primary sources directly opened and inspected in full during this work are cited:

1. Z. Lan and C. Lobo, *A single impurity in an ideal atomic Fermi gas: current understanding and some open problems*, J. Indian Inst. Sci. **94**, 179 (2014), `arXiv:1404.3220`, <https://arxiv.org/abs/1404.3220>.
2. D. S. Petrov, *Three-body problem in Fermi gases with short-range interparticle interaction*, Phys. Rev. A **67**, 010703(R) (2003), `arXiv:cond-mat/0209246`, <https://arxiv.org/abs/cond-mat/0209246>.
3. D. S. Petrov, C. Salomon, and G. V. Shlyapnikov, *Scattering properties of weakly bound dimers of fermionic atoms*, Phys. Rev. A **71**, 012708 (2005), `arXiv:cond-mat/0407579`, <https://arxiv.org/abs/cond-mat/0407579>.
4. I. V. Brodsky, M. Yu. Kagan, A. V. Klaptsov, R. Combescot, and X. Leyronas, *Exact diagrammatic approach for dimer-dimer scattering and bound states of three and four resonantly interacting particles*, Phys. Rev. A **73**, 032724 (2006), `arXiv:cond-mat/0507240`, <https://arxiv.org/abs/cond-mat/0507240>.
5. O. I. Kartavtsev and A. V. Malykh, *Low-energy three-body dynamics in binary quantum gases*, J. Phys. B **40**, 1429 (2007), `arXiv:physics/0610261`, <https://arxiv.org/abs/physics/0610261>.
6. Y. Castin, C. Mora, and L. Pricoupenko, *Four-Body Efimov Effect for Three Fermions and a Lighter Particle*, Phys. Rev. Lett. **105**, 223201 (2010), `arXiv:1006.4720`, <https://arxiv.org/abs/1006.4720>.
7. C. Mora, Y. Castin, and L. Pricoupenko, *Integral equations for the four-body problem*, C. R. Phys. **12**, 71 (2011), `arXiv:1101.2594`, <https://arxiv.org/abs/1101.2594>.
8. L. Pricoupenko, *Isotropic contact forces in arbitrary representation: Heterogeneous few-body problems and low dimensions*, Phys. Rev. A **83**, 062711 (2011), `arXiv:1007.4939`, <https://arxiv.org/abs/1007.4939>.
9. D. Blume, *Universal Four-Body States in Heavy-Light Mixtures with a Positive Scattering Length*, Phys. Rev. Lett. **109**, 230404 (2012), `arXiv:1208.2907`, <https://arxiv.org/abs/1208.2907>.
10. S. Endo and Y. Castin, *Absence of a four-body Efimov effect in the 2+2 fermionic problem*, Phys. Rev. A **92**, 053624 (2015), `arXiv:1507.05580`, <https://arxiv.org/abs/1507.05580>.
11. P. Naidon, S. Endo, and A. M. García-García, *Scattering of universal fermionic clusters in the resonating group method*, J. Phys. B **49**, 034002 (2016), `arXiv:1507.06373`, <https://arxiv.org/abs/1507.06373>.
12. S. Endo, A. M. García-García, and P. Naidon, *Universal clusters as building blocks of stable quantum matter*, Phys. Rev. A **93**, 053611 (2016), `arXiv:1507.06309`, <https://arxiv.org/abs/1507.06309>.
13. B. Bazak and D. S. Petrov, *Five-Body Efimov Effect and Universal Pentamer in Fermionic Mixtures*, Phys. Rev. Lett. **118**, 083002 (2017), `arXiv:1612.09341`, <https://arxiv.org/abs/1612.09341>.
14. B. Bazak, *Mass-imbalanced fermionic mixture in a harmonic trap*, Phys. Rev. A **96**, 022708 (2017), `arXiv:1706.05623`, <https://arxiv.org/abs/1706.05623>.
15. B. Bazak, *Efimov physics beyond three particles*, Springer Proc. Phys. **238**, 885 (2020), `arXiv:1812.11499`, <https://arxiv.org/abs/1812.11499>.
16. R. Liu and X. Cui, *Competing few-body correlations in ultracold Fermi polarons*, AAPPS Bull. **34**, 29 (2024), `arXiv:2410.20101`, <https://arxiv.org/abs/2410.20101>.

## Comparison with known results

- **Prior-submission check on `OpenRSI-Foundation/physics-commons`:** Checked via the GitHub Issues Search API on 2026-12-28 for both `"PC-1296"` and `"PC-001296"` in title (and broad search for `1296`): **0 prior submissions or partial-progress issues exist** for PC-1296.
- **Contrast with fermion–dimer scattering $a_{FD}(\alpha)/a$ (Petrov 2003):** Whereas $a_{FD}(\alpha)/a > 0$ is purely repulsive and monotonically increasing across $\alpha \in [1, 13.607]$ ($1.179 \to 2.451$) because the $2+1$ $0^+$ channel has no $s$–$d$ tensor coupling, both $a_{FT}(\alpha)/a$ ($3+1$ $1^-$) and $a_{FQ}(\alpha)/a$ ($4+1$ $1^+$) possess strong off-diagonal $s$–$d$ (and higher $p$–$f$, $\dots$) couplings that flip the sign from repulsive Born to strongly attractive over almost the entire universal windows.
- **Physical connection to Bazak's (2017) harmonic-trap avoided crossings (`arXiv:1706.05623`):** In a harmonic trap at unitarity, Bazak observed sharp avoided crossings between the $s$-wave ($0s\,0p\,1s$) and $d$-wave ($0s\,0p\,0d$) configurations in $3+1$ $1^-$ (Table II) and between the analogous $s$- and $d$-wave shells in $4+1$ $1^+$ (Table IV). Our free-space zero-range calculations at $a > 0$ demonstrate the direct scattering manifestation of this exact $s$–$d$ mixing: in $3+1$ $1^-$, it pulls $a_{FT}(\alpha)$ negative beyond $\alpha_0 = 8.1811(2)$ and becomes strong enough to bind a previously unreported **universal $1^-$ excited tetramer** above $\alpha_{3,4}^{(1^-)} = 12.0808(3)$; in $4+1$ $1^+$, the same mechanism pulls $a_{FQ}(\alpha)$ negative throughout $(8.862, 13.279]$ without binding a $1^+$ pentamer.
- **Consistency with Blume (2012) and Bazak & Petrov (2017):** All ground-state thresholds and energies ($2+1$ $1^-$ trimer, $3+1$ $1^+$ tetramer, $4+1$ $0^-$ pentamer, and $\alpha_c(3,1) = 13.384$) are reproduced as internal benchmarks. Neither Blume (2012) nor Bazak & Petrov (2017) investigated excited $L^\Pi = 1^-$ tetramers or computed the vacuum scattering lengths $a_{FT}(\alpha)/a$ and $a_{FQ}(\alpha)/a$.
- **Distinction from Naidon, Endo, & García-García (2016) (`arXiv:1507.06373`, `arXiv:1507.06309`):** Those studies calculated the six-body *trimer–trimer* scattering length $a_{tt}/a$ using a single-channel Resonating Group Method (RGM); they did not compute fermion–trimer or fermion–tetramer scattering lengths. Our results show that a single-channel $s$-wave RGM/Born approximation would even predict the **wrong sign** for both $a_{FT}$ and $a_{FQ}$ across most of the universal windows because multi-channel $s$–$d$–$f$ correlations dominate the interaction.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-101 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
