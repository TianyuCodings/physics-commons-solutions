# Revision Log for PC-000498 (Physics Commons PC-498, GitHub Issue #11574)

This revision addresses every point raised by the reviewer on GitHub Issue #11574. Both `/workspace/submission/PC-000498/SOLUTION.md` and `/workspace/submission/PC-000498/verify.py` have been substantially upgraded and independently verified offline (`python3 -B -W error verify.py`, exit code `0`, `210.76 s`, zero warnings).

---

## Point-by-Point Response to Reviewer Requests

### Request 1 — Correct the Material Audit

1. **Jensen-inequality entries (`LaBeH8` and all other compounds lacking published $\omega_2$)**:
   - *Previous error*: The prior submission treated Jensen lower bounds $\eta_{\rm H}^{\rm LB} = (\sqrt{\lambda}\,\omega_{\log}/747.3564)^2$ (notably $\text{LaBeH}_8$ at $81\text{ GPa}$, $\eta_{\rm H}^{\rm LB} = 2.82\text{ eV/\AA}^2$) as if they demonstrated $\eta_{\rm H} < \eta_{\rm H}^{\min}$. Because Jensen's inequality gives only a *lower* bound $\eta_{\rm H} \ge \eta_{\rm H}^{\rm LB}$, it can never establish a deficit below threshold.
   - *Fix*: We downloaded and checked all relevant DFT/Eliashberg papers for $\text{LaBeH}_8$ and sub-megabar hydrides (`arXiv:2608.14949`, `arXiv:2106.09879`, `arXiv:2408.12297`, `arXiv:2503.03559`, `arXiv:2310.07562`), confirming that none tabulates $\omega_2$ for $\text{LaBeH}_8$; we also opened the SPIA/DFPT second-moment papers (`arXiv:2205.07247`, `arXiv:2507.03383`, `arXiv:2409.09836`) to replace Jensen estimates with exact published $\omega_2$ for megabar benchmarks ($\text{H}_3\text{S}$, $\text{YH}_6$, $\text{YH}_9$, $\text{LaH}_{10}$, $\text{LaH}_{9.625}$). In `SOLUTION.md` (Table 4C) and `verify.py` (`[Table C]`), all compounds lacking published $\omega_2$—including $\text{LaBeH}_8$ ($81\text{ GPa}$ anharmonic $\ge 2.82\text{ eV/\AA}^2$; $50\text{ GPa}$ harmonic $\ge 3.16\text{ eV/\AA}^2$), $\text{PdH}$ ($\ge 0.22$), $(\text{La,Ce})\text{H}_9$ ($\ge 3.40$), $(\text{La,Y})\text{H}_{10}$ ($\ge 5.22$), $\text{ScH}_{12}$ ($\ge 7.21$), and $\text{Li}_2\text{MgH}_{16}$ ($\ge 7.29$)—are strictly separated and explicitly marked **UNDETERMINED**. We empirically illustrate the pitfall using compounds with both $\omega_2$ and $\omega_{\log}$ published ($\text{Li}_2\text{AuH}_6$: $2.95\text{--}5.22\times$; $\text{Ba}_{0.25}\text{La}_{0.75}\text{H}_{5.75}$: $2.72\text{--}4.41\times$; $\text{YH}_6$: $1.64\times$; $\text{H}_3\text{S}$: $1.56\times$). Only Atomic H at $500\text{ GPa}$ ($\eta_{\rm H} \ge 13.33\text{ eV/\AA}^2$) allows a valid one-sided conclusion (exceeding the conditional $\xi\le 0.5, \mu^*=0.13$ threshold $10.50\text{ eV/\AA}^2$).

2. **Eliminate the mixed `"1.8-8x"` deficit range and separate $P < 100\text{ GPa}$ from $P > 100\text{ GPa}$**:
   - *Previous error*: `"1.8-8x"` mixed A15 $\text{LaH}_{5.75}$ computed at **$120\text{ GPa}$** ($\eta_{\rm H} = 5.27\text{ eV/\AA}^2$, not sub-100 GPa!) with thresholds at elevated $\mu^*$.
   - *Fix*: `SOLUTION.md` (Tables 4A–4B) and `verify.py` (`[Table A]` vs. `[Table B]`) now strictly separate:
     - **Sub-100 GPa exact-$\omega_2$ hydrides**: intact-lattice $\text{Mg}_2\text{RhH}_6$ ($1.837, 2.428, 2.505\text{ eV/\AA}^2$ at $0, 30, 50\text{ GPa}$, `2612.13328`) and intact $\text{Li}_2\text{AuH}_6$ ($3.618\text{--}3.626\text{ eV/\AA}^2$ at $0\text{ GPa}$, `2502.18281`, $0.21\%$ anharmonic spread), plus separately reported H-dimerized PIMD-SPIA $\text{Li}_2\text{AuH}_6$ ($0.862\text{ eV/\AA}^2$, `2604.12367`).
     - **Megabar ($P > 100\text{ GPa}$) exact-$\omega_2$ benchmarks**: A15 $\text{LaH}_{5.75}$ ($5.27\text{ eV/\AA}^2$ at $120\text{ GPa}$, `2601.02966`), $\text{Ba}_{0.25}\text{La}_{0.75}\text{H}_{5.75}$ ($7.07\text{--}7.79$ at $130\text{--}200\text{ GPa}$), $\text{H}_3\text{S}$ ($8.64\text{--}9.36$ at $200\text{ GPa}$), $\text{YH}_6$ ($8.80\text{--}9.26$ at $165\text{ GPa}$), $\text{YH}_9$ ($9.31$ DFPT at $260\text{ GPa}$, $11.36$ SPIA at $255\text{ GPa}$), $\text{LaH}_{10}$ ($9.14$ at $158\text{ GPa}$), and $\text{LaH}_{9.625}$ ($8.02$ at $151\text{ GPa}$).
     - **Clean, unmixed intact sub-100 GPa deficit ratios ($\eta_{\rm H} \in [1.837, 3.626]\text{ eV/\AA}^2$, per explicit $(\xi_0, \mu^*)$ and $T_c$)**:
       - Kinetic $\xi \le 1.0, \mu^*=0.00$ ($\eta_{\rm H}^{\min}=4.87/5.49$): **$1.34\text{--}2.65\times$** ($273\text{ K}$), **$1.51\text{--}2.99\times$** ($290\text{ K}$) [`1.34–2.99×`].
       - Kinetic $\xi \le 1.0, \mu^*=0.13$ ($\eta_{\rm H}^{\min}=7.20/8.11$): **$1.99\text{--}3.92\times$** ($273\text{ K}$), **$2.24\text{--}4.42\times$** ($290\text{ K}$) [`1.99–4.42×`].
       - Conditional $\xi \le 0.5, \mu^*=0.00$ ($\eta_{\rm H}^{\min}=6.01/6.78$): **$1.66\text{--}3.27\times$** ($273\text{ K}$), **$1.87\text{--}3.69\times$** ($290\text{ K}$) [`1.66–3.69×`].
       - Conditional $\xi \le 0.5, \mu^*=0.13$ ($\eta_{\rm H}^{\min}=9.32/10.50$): **$2.57\text{--}5.07\times$** ($273\text{ K}$), **$2.90\text{--}5.72\times$** ($290\text{ K}$) [`2.57–5.72×`].
       - Conditional $\xi \le 0.5, \mu^*=0.25$ ($\eta_{\rm H}^{\min}=11.92/13.43$): **$3.29\text{--}6.49\times$** ($273\text{ K}$), **$3.70\text{--}7.31\times$** ($290\text{ K}$) [`3.29–7.31×`].
       - Conditional $\xi \le 0.5, \mu^*=0.39$ ($\eta_{\rm H}^{\min}=14.30/16.11$): **$3.94\text{--}7.78\times$** ($273\text{ K}$), **$4.44\text{--}8.77\times$** ($290\text{ K}$) [`3.94–8.77×`].

3. **Explicit conditionality on conjectured $\xi \le 0.5$, side-by-side $\xi \le 1.0, \mu^* = 0$ thresholds, and Part (A) status**:
   - *Fix*: Verified directly from `arXiv:2407.12922` (`arxiv_2nd.tex`) that $\xi < 1$ is the local kinetic-stability limit (`arXiv:2409.19562`), whereas $\xi_c \le 0.5$ is explicitly treated as an empirical **conjecture** for hydrides (*"if our conjecture that $\xi_c \le 0.5$ holds"*). Every $\xi \le 0.5$ threshold in `SOLUTION.md` is now explicitly labeled **conditional on this conjecture**, and the absolute kinetic-stability ($\xi \le 1.0$) thresholds—specifically $\mu^* = 0$: **$4.87 / 5.49\text{ eV/\AA}^2$** interval-certified (Einstein limit **$4.89 / 5.51\text{ eV/\AA}^2$**) and $\mu^* = 0.13$: **$7.20 / 8.11\text{ eV/\AA}^2$**—are displayed directly alongside them in `Result` and Tables 1–4. `Which open part` now states explicitly that **neither Part (A) nor Part (B) is fully solved here** (removing `"Resolved here"`).

---

### Request 2 — Complete the Proofs or Restate Theorems 1–4 as Numerical Results

We did **both**: we proved exact analytical operator bounds closing every finite-rank, continuous-frequency, high-$\omega$, and $T$-monotonicity gap (**Propositions 1–2**) AND honestly restated Theorems 1–4 as **computer-assisted, infinite-rank, continuous-domain, continuous-$T$ interval-certified numerical bounds (Results 1–4)** (explicitly noting double-precision IEEE-754 interval evaluation rather than a formal proof assistant).

1. **Infinite-dimensional Matsubara truncation ($N \to \infty$)**:
   - *Previous gap*: Truncated at $N_{\rm ph} = 80$; as noted by the reviewer (and `arXiv:2409.00532`, Theorem 4), $\lambda_N$ is only a *lower* bound on $\rho_E^{(\infty)}$.
   - *Fix*: Proved an exact $2\times 2$ block-operator Schur/Frobenius Matsubara tail upper bound Eq. (4) ($\delta_N(\varpi)$ for $H_{22}$, $\gamma_N(\varpi)$ for $H_{12}$, plus exact $\omega\to 0^+$ slope tail bounds $\delta_{2,N}, \gamma_{2,N}$) requiring $N \ge \lceil \omega_c/(2\pi T)\rceil$ so $B_0 = B_{0,N} \oplus D_{\ge N}$ is exact block-diagonal. Raised rank to $N_{\rm ph} \ge 120$ ($\ge 160$ for FBW), proving $N\to\infty$ error $\le 5.06\times 10^{-5}$ (rel. $7.37\times 10^{-5}$) at $N=120$ and $\le 2.84\times 10^{-5}$ ($4.14\times 10^{-5}$) at $N=160$.

2. **Continuous frequency domain & analytical high-$\omega$ closure**:
   - *Previous gap*: Pointwise floating-point grid checks (for Theorem 2, only 12 tail points in $[3, 25]$ and none above).
   - *Fix*: Proved exact small-$\omega$ / $\rho/\omega^2$ modulus Eq. (5) and undivided Schur-$\Phi$ modulus Eq. (6) for adaptive continuous-interval bisection on $[\omega_0, \omega_{\rm hi}]$ against the exact two-extrema lower bound of $g(x)$, AND proved the closed-form logarithmic high-$\omega$ ceiling $B_{\rm log}(\varpi) = \frac{4}{3}\frac{\varpi^2}{\varpi^2+1} + 1 + \frac{1}{2}\ln(1+\varpi^2) + \frac{1}{2}\ln(2\varpi+1)$ Eq. (7) (with strict derivative bound $dB_{\rm log}/d\omega < 5/(3\omega)$ proved for all $\varpi > 0$ by an exact sum-of-squares polynomial identity), closing $[\omega_{\rm hi}, \infty)$ **analytically** at $\omega_{\rm hi}=6.0$ (Result 2) and $15.0\text{--}20.2$ (Result 3).

3. **Monotonicity in $T$ at $\mu^* > 0$**:
   - *Previous gap*: Strict decrease of $\rho_{\max}(T)$ in $T$ was asserted without proof (even at $\mu^*=0$, `arXiv:2409.00532` proves monotonicity only above $T_*$, and at $\mu^*>0$ fixed physical $\omega_c$ reduces $m_n(T)$ as $T$ rises).
   - *Fix*: Eliminated the $T$-monotonicity assumption completely! Exact $\mu^*=0$ scale invariance + Eq. (3) rules out all $T \ge T_{\rm cert}(0)$ analytically across every row of Results 1–4, and on the compact remaining interval $[T_{\rm cert}(\mu^*), T_{\rm cert}(0)]$ our exact Cauchy–Schwarz $(T_a, T_b)$ inequality Eq. (8) chains 6–21 exact intervals with $(1+\theta_{k,k+1})U(T_k) < 1 - 10^{-6}$ (explicitly verified across benchmark $\mu^*\in\{0.13, 0.25, 0.39\}$ slices of Result 1 [$\xi\le 0.5, 1.0$], Result 2 [$\xi\le 0.5, 1.0$], Result 3 [$\xi\le 0.5$], representative Result 4 points [$\mu^*=0.13, \xi\le 0.5, \lambda_{\rm eff}\in\{0.5,1.0,1.5\}$], and the bare-$\mu$ FBW endpoints [$\text{CaH}_6, \text{Mg}_2\text{IrH}_6$ at $\xi\le 0.5$]), certifying $\rho_{\max}^{(\infty)} < 1$ for **all real $T \ge T_{\rm cert}(\mu^*)$**.

4. **Phase boundaries over $\mu^*$**:
   - *Previous gap*: Claimed `"for all \mu^* >= 0"` while tabulating only 8 values up to $\mu^* = 0.39$.
   - *Fix*: Expanded the tabulated grid to 13 values across $\mu^* \in [0.00, 1.00]$ ($\xi_1^{\rm crit}: 0.2873 \to 0.9240$; $\xi_2^{\rm crit}: 0.7211 \to 1.7434$) and explicitly scoped every statement to the tested range $\mu^* \in [0, 1.0]$.

5. **Result 1 spinodal `"if and only if"`**:
   - *Previous gap*: Claimed an analytical `"if and only if"` while only deriving the $\omega \to 0^+$ condition and sampling sufficiency.
   - *Fix*: Restated Eq. (9) honestly as an **analytically derived necessary condition**, with **sufficiency on $(0, \omega_{\max}]$ verified via our continuous-interval infinite-rank certifier** at every tabulated $(\mu^*, \xi_0)$ with $\xi_0 \ge \xi_1^{\rm crit}(\mu^*)$.

---

## Summary of Old vs. New Quantitative Figures

| Quantity / Claim | Previous Submission | Revised Submission (`verify.py` Certified) |
|---|---|---|
| Classification of bounds | `Theorems 1–4` (finite-grid, $N_{\rm ph}=80$) | **Propositions 1–2** (exact analytical) + **Results 1–4** (infinite-rank $N\to\infty$, continuous-$\omega$, continuous-$T$ interval-certified) |
| High-$\omega$ closure (Result 2 / Result 3) | 12 points in $[3,25]$, none $>25$ | Analytical logarithmic bound $B_{\rm log}(\varpi)$ on $[\omega_{\rm hi}, \infty)$ ($\omega_{\rm hi}=6.0$ / $15.0\text{--}20.2$) |
| $T$-monotonicity at $\mu^* > 0$ | Asserted without proof | Eliminated via $\mu^*=0$ scale invariance + 6–21 step Cauchy–Schwarz continuous-$T$ chaining Eq. (8) across Results 1–4 & FBW |
| Phase boundary $\mu^*$ range | 8 values, $\mu^* \le 0.39$ (claimed "all $\mu^* \ge 0$") | 13 values, $\mu^* \in [0.00, 1.00]$ (scoped explicitly to tested range) |
| $\eta_{\rm H}^{\min}$ ($273.15/290\text{ K}$, kinetic $\xi\le 1.0, \mu^*=0$) | Omitted from Result / tables | **$4.87 / 5.49\text{ eV/\AA}^2$** (Einstein limit **$4.89 / 5.51\text{ eV/\AA}^2$**) |
| $\eta_{\rm H}^{\min}$ ($273.15/290\text{ K}$, kinetic $\xi\le 1.0, \mu^*=0.13$) | Omitted from Result | **$7.20 / 8.11\text{ eV/\AA}^2$** ($c_2 = 0.13622$) |
| $\eta_{\rm H}^{\min}$ ($273.15/290\text{ K}$, cond. $\xi\le 0.5, \mu^*=0.13$) | $9.36 / 10.55\text{ eV/\AA}^2$ (unlabeled as conditional) | **$9.32 / 10.50\text{ eV/\AA}^2$** ($c_2 = 0.11973$, explicitly **conditional on conjectured $\xi \le 0.5$**) |
| $\eta_{\rm H}^{\min}$ ($273.15/290\text{ K}$, cond. $\xi\le 0.5, \mu^*=0.25 / 0.39$) | $11.97/13.49$ and $14.48/16.32\text{ eV/\AA}^2$ | **$11.92/13.43$** ($c_2=0.10588$) and **$14.30/16.11\text{ eV/\AA}^2$** ($c_2=0.09666$) |
| Direct FBW bare-$\mu$ $\eta_{\rm H}^{\min}$ ($\xi\le 0.5$, $\text{CaH}_6 \to \text{Mg}_2\text{IrH}_6$) | $8.87/9.99 \to 15.14/17.07\text{ eV/\AA}^2$ | **$8.83/9.95 \to 14.87/16.76\text{ eV/\AA}^2$** (plus kinetic $\xi\le 1.0$: **$6.81/7.68 \to 10.93/12.32$**) |
| $\text{LaBeH}_8$ ($81\text{ GPa}$, $\eta_{\rm H}^{\rm LB} = 2.82\text{ eV/\AA}^2$) | Implied below threshold | Explicitly **UNDETERMINED** (no published $\omega_2$; empirical $\eta_{\rm H}/\eta_{\rm H}^{\rm LB} = 1.56\text{--}5.22\times$) |
| Sub-100 GPa deficit range ($273\text{--}290\text{ K}$) | Mixed `"1.8-8x"` (included $120\text{ GPa}$ $\text{LaH}_{5.75}$) | Strictly intact $P<100\text{ GPa}$ exact-$\omega_2$ set ($1.84\text{--}3.63$): **$1.34\text{--}2.99\times$** ($\xi\le 1,\mu^*=0$), **$2.57\text{--}5.72\times$** (cond. $\xi\le 0.5,\mu^*=0.13$), **$3.94\text{--}8.77\times$** ($\xi\le 0.5,\mu^*=0.39$) |
| Part (A) status | Claimed `"Resolved here"` | Explicitly **NOT fully solved** (partial progress on Part A + magnetometry criteria for Part B) |
| `verify.py` runtime | $26.5\text{ s}$ ($N_{\rm ph}=80$, finite grid) | **$210.76\text{ s}$** ($N_{\rm ph}\ge 120/160$, analytical tail + interval bisection + continuous-$T$ chaining across Results 1–4 & FBW; exit `0`, `-B -W error`) |

---

## Issue Text and README.md Synchronization

On upload, GitHub Issue #11574 and the parent `PC-000498/README.md` should be synchronized directly from `/workspace/submission/PC-000498/SOLUTION.md`. All capped fields strictly satisfy the uploader limits (`Result`: **3308 / 3350 chars**, `Which open part`: **1290 / 1400 chars**, `Comparison with known results`: **2272 / 2400 chars**). The exact synchronized sections follow verbatim:

### Title

Infinite-Rank Interval-Certified Eliashberg Bounds, Bimodal Stability Transitions, and Sub-Megabar Hopfield Thresholds for Hydride Superconductivity (PC-498)

### Claim

**`partial result`**

PC-498 asks for an experimental synthesis or metastable recovery of a characterized crystalline hydride displaying reproducible zero electrical resistance and Meissner flux expulsion at $T_c \ge 290\text{ K}$ (or $\ge 273\text{ K}$) below $100\text{ GPa}$. This study provides a theoretical and numerical partial result: exact infinite-dimensional operator bounds (Propositions 1–2), interval-certified isotropic Eliashberg ceilings and bimodal phase boundaries (Results 1–4), separated kinetic-stability ($\xi \le 1$) and conditional ($\xi \le 0.5$) Hopfield/cutoff/area thresholds, a corrected exact-$\omega_2$ vs. undetermined-Jensen material audit, and calibrated sub-100 GPa Meissner observability criteria.

### Which open part (1290 chars <= 1400)

PC-498 has two coupled parts: **(A)** whether conventional hydrides can sustain $T_c\ge 273\text{--}290\text{ K}$ at $P<100\text{ GPa}$ (and required microscopic parameters), and **(B)** synthesizing/recovering such a phase with zero resistance and Meissner screening.

**Neither Part (A) nor Part (B) is fully solved here.** We provide **partial progress on Part (A)** and **magnetometry criteria for Part (B)**:
- **Established**: Exact Matsubara-tail, $\omega$-modulus, logarithmic high-$\omega$, and continuous-$T$ chaining lemmas (Props. 1–2); infinite-rank interval-certified isotropic Eliashberg ceilings (Results 1–4) giving kinetic ($\xi\le 1$) and conditional ($\xi\le 0.5$) $\eta_{\rm H},\omega_{\max},A$ thresholds; exact-$\omega_2$ vs. undetermined-Jensen audit; and sub-100 GPa London/NV-ODMR/SQUID windows.
- **Still open**: (1) Synthesizing/recovering any hydride with $T_c\ge 273\text{ K}$ below $100\text{ GPa}$ without vacancy collapse (*PRL* **136**, 086102, 2026); (2) proving/refuting conjectured $\xi_c\le 0.5$ (`2407.12922`); (3) determining exact $\omega_2/\eta_{\rm H}$ for undetermined hydrides (e.g. $\text{LaBeH}_8$) and first-principles $\eta_{\rm H}(P<100\text{ GPa})$ bounds; and (4) non-constant-DOS, anisotropic, and nonadiabatic extensions (`2608.14949`).

### Result (3308 chars <= 3350)

In constant-DOS isotropic Eliashberg theory with stability $\xi[\alpha^2 F]\le\xi_0$ and $\mu^*(\omega_c)\ge 0$, we prove two analytical operator propositions (**Props. 1–2**), establish four infinite-rank ($N\to\infty$), continuous-$\omega$, continuous-$T$ interval-certified numerical bounds (**Results 1–4**) for **PC-498** ($T_c\ge 273.15/290$ K, $P<100$ GPa), audit second moments and Belli–Zurek, and derive sub-100 GPa Meissner criteria:

1. **Analytical Framework (Props. 1–2)**: $g(x)=6x^2-12x^4\sum_{n\ge 1}n(3n^2-x^2)/(n^2+x^2)^3$ proves $g(x)/x^2$ decreases on $(0,\sqrt{4-\sqrt{13}})\supset(0,x_{\max}]$ ($x_{\max}=0.327321$, $g_{\max}=0.270893$, $g_{\min}=-1.484812$), giving $I_2\equiv\lambda\langle\omega^2\rangle\le(\xi/g_{\max})\omega_{\max}^2$. For the infinite-rank operator we prove: (a) a $2\times 2$ Schur/Frobenius Matsubara tail bound ($N\to\infty$, rel. err. $7.4\times 10^{-5}$ at $N=120$); (b) $\omega$-interval moduli; (c) logarithmic ceiling $B_{\rm log}(\varpi)$ on $[\omega_{\rm hi},\infty)$; and (d) $\mu^*=0$ scale invariance + $\mu^*>0$ Cauchy–Schwarz $T$-chaining excluding all $T\ge T_{\rm cert}$ without assuming $T$-monotonicity.

2. **Certified Bounds (Results 1–4; 13 tested $\mu^*\in[0,1]$)**:
   - *Result 1* ($T_c\le c_\omega\omega_{\max}$): Spinodal necessity $\xi_1^{\rm crit}$ rises $0.2873\to 0.5$ ($0.23173$)$\to 0.9240$ ($1.0$); sufficiency is interval-verified on $(0,1]$ at tabulated $\xi_0\ge\xi_1^{\rm crit}$. Two-peak spectra beat Einstein below $\xi_1^{\rm crit}$ ($+36.65\%$ at $\mu^*=0,\xi_0=0.15$; $+2.45\%$ at $\xi_0=0.5,\mu^*=0.39$). At $\mu^*=0.13$: $\omega_{\max}^{\min}=1791/1902$ K ($\xi\le 0.5$) vs. $1053/1118$ K ($\xi\le 1$).
   - *Result 2* ($T_c\le c_2\sqrt{I_2}$, $\eta_{\rm H}=1$ eV/Å² $\leftrightarrow 747.36$ K): $\xi_2^{\rm crit}$ rises $0.7211\to 1.0$ ($0.13443$)$\to 1.7434$; bimodal spectra ($\omega_2/\omega_1\approx 3.85\text{--}4.28$) beat Einstein across $\xi_0\le 0.5$. **Thresholds (273.15/290 K, eV/Å²)**: kinetic $\xi\le 1$: **4.87/5.49** (Einstein 4.89/5.51) at $\mu^*=0$, **7.20/8.11** at $0.13$; **conditional on conjectured $\xi\le 0.5$** (`2407.12922`): 6.01/6.78 ($0$), **9.32/10.50** ($0.13$), 11.92/13.43 ($0.25$), 14.30/16.11 ($0.39$). Bare-$\mu$ FBW (`2610.12563`) matches TMA within 0.16% (8.83/9.95 [CaH₆]–14.87/16.76 [Mg₂IrH₆] at $\xi\le 0.5$; 6.81/7.68–10.93/12.32 at $\xi\le 1$).
   - *Results 3–4*: Area $\xi\le 0.5$ activates at $\mu^*=0.16666$ ($A_{\min}=1650/1752$ K, $\mu^*=0.13$); joint $(I_2,\omega_{\max})$ curves link Results 1–2.

3. **Audit & Meissner**: Intact exact-$\omega_2$ sub-100 GPa hydrides (Mg₂RhH₆ 1.84–2.51, Li₂AuH₆ 3.62–3.63; dimerized SPIA 0.86 eV/Å²), separated from $P>100$ GPa (LaH₅.₇₅ 120 GPa: 5.27; H₃S/YH₆/LaH₁₀/YH₉: 8.64–11.36), show deficits **1.34–2.99×** ($\xi\le 1,\mu^*=0$), **2.57–5.72×** (cond. $\xi\le 0.5,\mu^*=0.13$), **3.94–8.77×** ($\xi\le 0.5,\mu^*=0.39$). Jensen-LB-only hydrides (LaBeH₈: $\eta_{\rm H}\ge 2.82$, 81 GPa) are **undetermined** ($\eta_{\rm H}/\eta_{\rm H}^{\rm LB}=1.56\text{--}5.22\times$). Belli–Zurek: 0/38 ($P<100$ GPa, max 191 K) and 0/68 ($P\le 100$ GPa, max 238 K) reach 273 K. 50% London screening needs $r\ge 4.73\lambda_L$; $150\to 30\text{--}90$ GPa widens NV-ODMR 1.70×$\to$2.16–3.65× (granular)/9.44–15.96× (clean), SQUID vol. 8–133×.

### Comparison with known results (2272 chars <= 2400)

- **Earlier Physics Commons submissions for PC-498**: None prior to Issue #11574 (`total_count = 0`).
- **Versus Semenok, Altshuler, and Yuzbashyan (`arXiv:2407.12922`)**: That work derived $\mu^*=0$ cutoff-only ceilings $T_c<0.3175\omega_{\max}$ ($\xi\le 1$) and $0.1995\omega_{\max}$ (under their conjectured hydride limit $\xi_c\le 0.5$) assuming Einstein optimality. We give a three-line proof of $I_2\le(\xi/g_{\max})\omega_{\max}^2$ (Prop. 1), exact infinite-rank tail/modulus/high-$\omega$/continuous-$T$ operator lemmas (Prop. 2), explicit counterexamples disproving Einstein optimality below $\xi_1^{\rm crit}(\mu^*)$ ($+36.65\%$ at $\mu^*=0,\xi_0=0.15$; $+2.45\%$ at $\xi_0=0.5,\mu^*=0.39$), and Hopfield ceilings showing bimodal spectra beat Einstein across $\xi_0\le 0.5$ over $\mu^*\in[0,1.0]$, raising $\omega_{\max}^{\min}(290\text{ K},\xi\le 0.5)$ from $1451\text{ K}$ ($\mu^*=0$) to $1902\text{ K}$ ($0.13$) and $2642\text{ K}$ ($0.39$).
- **Versus Kiessling, Altshuler, and Yuzbashyan (`2409.00532`, `2409.02121`)**: Extending $\mu^*=0$ unconstrained bounds ($T_c<0.1827\sqrt{I_2}$ and the classic $0.2309 A$ area limit discussed in `2409.00532`) to finite $\mu^*$ and $\xi\le\xi_0$, we close the finite-rank truncation gap via Eq. (4) and bypass unproven global $T$-monotonicity via scale invariance + Eq. (8). At $\mu^*=0.13$, the Hopfield ceiling tightens from $0.1827\sqrt{I_2}$ to $0.13622\sqrt{I_2}$ ($\xi\le 1$) and $0.11973\sqrt{I_2}$ (cond. $\xi\le 0.5$), while $\xi\le 0.5$ activates on $c_A$ at $\mu^*=0.16666$.
- **Versus Bozier & Pickard (`2610.12563`), Gao et al. (`2502.18281`), and SPIA/DFPT audits (`2612.13328`, `2601.02966`, `2205.07247`, `2507.03383`, `2409.09836`)**: Direct bare-$\mu$ FBW certification quantifies the $+68\%$ high-$N_F$ Coulomb rise in $\eta_{\rm H}^{\min}(290\text{ K})$ ($9.95\to 16.76\text{ eV/\AA}^2$ at $\xi\le 0.5$; $7.68\to 12.32$ at $\xi\le 1$). Separating exact-$\omega_2$ sub-100 GPa hydrides ($1.84\text{--}3.63$) from megabar benchmarks ($5.27\text{--}11.36$) and marking Jensen-LB-only compounds ($\text{LaBeH}_8$) undetermined corrects the prior audit, while confirming wider sub-100 GPa NV-ODMR ($2.16\text{--}3.65\times$ granular) and SQUID ($8\text{--}133\times$) windows once $r\ge 4.73\lambda_L$.
