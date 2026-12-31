# PC-004376: Large-$N$ Chiral-Limit Pion Charge Radius, $\kappa_3$ ($L_9$), and Perturbatively & Lattice-Sharpened Large-$N$ Form-Factor Bootstrap Bounds

## Result

We establish a rigorous, primal–dual certified quantitative improvement of the large-$N$ chiral-limit pion form-factor bootstrap of Albert, Kosva, and Rastelli (`arXiv:2606.19420`), incorporating 5-loop planar perturbative QCD (pQCD) and OPE matching uncertainties, new analytic and exact-rational-certified theorems (including an $F(s)$-UV-truncation-free bound proved for all spins $J\in\mathbb{Z}_{\ge 0}$ and masses $u\in[0,1]$ via exact rational dual certificates, and a newly identified lower bound on $b_1 m_\rho^2$), post-June-2026 continuum+chiral large-$N$ Twisted Eguchi–Kawai (TEK) lattice QCD inputs, and quantitative compatibility tests against all existing large-$N$ benchmarks. At the same time, we confirm from a complete literature audit through December 2026 that **no controlled continuum, chiral, and large-$N$ first-principles lattice determination of $b_1 m_\rho^2$ (equivalently $\langle r_\pi^2\rangle m_\rho^2 = 6 b_1 m_\rho^2$ or $\kappa_3 = L_9 = \tfrac12 f_\pi^2 b_1$) exists yet**, so the direct lattice determination part of PC-004376 remains strictly open pending new large-$N$ three-point lattice ensembles.

Our main quantitative and structural findings are:

1. **Exact Schur-Complement Reduction, New Lower Bound, and Analytic No-Null-Constraint Theorem:**
   The mixed $2\times 2$ spin-1 SDP of `arXiv:2606.19420` reduces *without approximation* to a 1-parameter convex optimization over a linear program $H_+(\beta; S_0) = \max_{w\in\mathcal{W}} \int_{1/S_0}^1 (\beta - u)^2 w_1(u)$ ($S_0 = \Lambda^2/m_\rho^2$, $u = m_\rho^2/m^2$), yielding **two-sided** bounds on $b_1 m_\rho^2$ at fixed $f_\pi/(m_\rho\sqrt{N})$ and UV matching scale $\Lambda/m_\rho$:
   $$b_1^{\max} m_\rho^2 = \epsilon_1 + \inf_{\beta\in\mathbb{R}}\!\Bigl[\beta + |\beta|\epsilon_0 + R(\Lambda)\sqrt{H_+(\beta; S_0)}\Bigr], \qquad b_1^{\min} m_\rho^2 = -\epsilon_1 + \sup_{\beta\in\mathbb{R}}\!\Bigl[\beta - |\beta|\epsilon_0 - R(\Lambda)\sqrt{H_+(\beta; S_0)}\Bigr],$$
   where $R(\Lambda) \equiv \sqrt{2 a_{-1}(\Lambda) g_{1,0}} = \frac{(\Lambda/m_\rho)\sqrt{K_{-1}(\Lambda)}}{2\sqrt{6}\,\pi\,[f_\pi/(m_\rho\sqrt{N})]}$ and $(\epsilon_0, \epsilon_1)$ bound the UV form-factor arc truncation errors. Without null constraints this yields the exact closed-form two-sided bound
   $$b_{1,\pm}^{\mathrm{no\text{-}NC}} m_\rho^2 = \frac{1 + S_0^{-1}}{2}(1 \pm \epsilon_0) \pm \left[\frac{1 - S_0^{-1}}{2} R(\Lambda) + \epsilon_1\right].$$
   Restoring null constraints up to $n_{\max}=9$ (36 null constraints) reproduces Fig. 6, Fig. 7, and Fig. 9 of `arXiv:2606.19420` (1-loop $\Lambda_{\min}/m_\rho = 1.239 \pm 0.057$ vs published $1.24 \pm 0.06$; 2-loop $\Lambda_{\min}/m_\rho = 1.157$ or $897\,\mathrm{MeV}$ vs published $\sim 900\,\mathrm{MeV}$; 1-loop PDG crossing $\Lambda_{\rm cross}/m_\rho = 1.687$ vs published $\sim 1.7$) and reveals a **strictly positive lower bound** $b_1^{\min} m_\rho^2 > 0$ for $\Lambda/m_\rho \in [\Lambda_{\min}/m_\rho,\, 2.00]$ (e.g., at 1-loop baseline, $b_1 m_\rho^2 \in [0.652, 0.994]$ at $\Lambda/m_\rho = 1.24$, $[0.219, 1.122]$ at $\Lambda/m_\rho = 1.70$, and $b_1^{\min} m_\rho^2 = 0.0054 > 0$ at $\Lambda/m_\rho = 2.00$).

2. **5-Loop Large-$N$ pQCD + OPE Matching Envelope for $a_{-1}(\Lambda)$ and $a_{+1}^{\mathrm{UV}}(\Lambda)$:**
   - Using the 5-loop planar non-singlet Adler function (`arXiv:1001.3606`) and 5-loop pure Yang–Mills $\overline{\mathrm{MS}}$ $\beta$-function (`arXiv:1701.01404`) anchored to the 2026 step-scaling + TEK scale $\Lambda_{\overline{\mathrm{MS}}}/m_\rho^{(\chi)} = 0.2970 \pm 0.0185$ (`arXiv:2607.07176` + `arXiv:2508.05446`, consistent with the updated Butti et al. value $0.2963 \pm 0.0089$ in `arXiv:2607.07176`/`arXiv:2311.18696`), we prove by Cauchy's theorem that **all leading-order local OPE power corrections ($d \ge 2$ in $C_d/Q^{2d}$, i.e., mass dimension $\ge 4$, including the leading dimension-4 gluon condensate $\propto \langle\frac{\alpha_s}{\pi} G^2\rangle/s^2$) integrate to identically zero** in both $a_{-1}(\Lambda)$ and $a_{+1}^{\mathrm{UV}}(\Lambda)$; the leading non-vanishing radiative gluon-condensate correction enters at $O(\bar\lambda^2 m_\rho^4/\Lambda^4)$ and shifts $K_{-1}(\Lambda)$ by $< 0.4\%$ at $\Lambda/m_\rho = 1.2$ and $< 0.07\%$ at $\Lambda/m_\rho \ge 1.7$.
   - Combining 5-loop FOPT ($\mu/\Lambda \in [\max(0.7, 2.2\Lambda_{\overline{\mathrm{MS}}}/\Lambda), 2.0]$), 5-loop CIPT (complex running on $|s|=\Lambda^2$), 4-loop/5-loop difference, $\Lambda_{\overline{\mathrm{MS}}}/m_\rho = 0.297(19)$, and the NLO gluon condensate yields $K_{-1}(\Lambda) = a_{-1}(\Lambda)/a_{-1}^{\mathrm{1\text{-}loop}}(\Lambda)$ ranging from $1.1955$ (FOPT5) / $1.1641$ (CIPT5) with full envelope $[1.1484, 1.2475]$ at $\Lambda/m_\rho = 1.2$, down to $1.1382$ / $1.1271$ (envelope $[1.1183, 1.1536]$) at $\Lambda/m_\rho = 1.7$, and $1.1075$ / $1.1029$ (envelope $[1.0972, 1.1146]$) at $\Lambda/m_\rho = 2.412$.
   - In the baseline `2606.19420` spectrum (`Config A`), moving from 1-loop to 5-loop pQCD *lowers* $\Lambda_{\min}/m_\rho$ from $1.230$ to $1.120$ (FOPT5) / $1.139$ (CIPT5) for Wilson BC+GMOR TEK $f_\pi/(m_\rho\sqrt{N}) = 0.07078(267)$ (full $1\sigma$ pQCD+OPE+$f_\pi$ band $[1.010, 1.192]$, nearly eroding the gap above $m_\rho$), and widens the upper bound on $b_1 m_\rho^2$ at $\Lambda/m_\rho = 1.7$ from $1.125$ (1-loop) to $1.155$ (FOPT5) / $1.178$ (full $1\sigma$) / $1.250$ (with conservative $\chi_F = 1$ Brodsky–Lepage UV form-factor arc error). Using chiral/overlap TEK `arXiv:2611.40971` ($f_\pi/(m_\rho\sqrt{N}) = 0.0774(70)$) shifts central bounds slightly tighter ($\Lambda_{\min}/m_\rho = 1.234$ FOPT5; $b_1 m_\rho^2 \in [0.226, 1.114]$ at $\Lambda = 1.7\,m_\rho$), compatible within $1\sigma$.

3. **Sharp Structural Impact of Post-June-2026 Continuum+Chiral Large-$N$ TEK Lattice Inputs:**
   Incorporating the exact algebraic identity $4\tilde g_2 - \tilde g_2' = 4\sum_{J\text{ even},u} u\,w_J(u)$ (exact modulo the $n=2$ null constraint $Y_{2,1}$) together with the continuum+chiral TEK lattice determinations $\Delta_2 \equiv 4\tilde g_2 - \tilde g_2' = 0.436 \pm 0.042$ (`arXiv:2610.35176` Eq. (5.16)), $m_{a_0}^{(\chi)}/m_\rho^{(\chi)} = 1.195 \pm 0.058$, and $m_{\rho^*}^{(\chi)}/m_\rho^{(\chi)} = 2.412 \pm 0.144$ (`arXiv:2508.05446`) produces two major sharpenings:
   - **Restoring $\Lambda_{\min}/m_\rho$ above $m_\rho$:** Even with 5-loop pQCD and conservative $1\sigma$ lattice boxes ($\Delta_2 \in [0.394, 0.478]$, $m_{a_0}/m_\rho \ge 1.137$, $m_{\rho^*}/m_\rho \ge 2.268$, `Config C-1sig`), $\Lambda_{\min}/m_\rho$ rises from $1.120$ (`Config A`) to **$1.182$** (FOPT5) / **$1.200$** (CIPT5) (central `Config C`: $1.195$ / $1.212$), lifting the conservative $-1\sigma$ lower bound from $1.010$ to **$1.090$** (central: $1.105$).
   - **Isolated-$\rho$ VMD Collapse Below $m_{\rho^*}$ and Exact Endpoint Equivalence Above $m_{\rho^*}$:** Because the TEK vector spectrum has no $1^{--}$ resonance in $(m_\rho, m_{\rho^*})$, the `2606.19420` crossing at $\Lambda \approx 1.7\,m_\rho$ was saturated by placing an unphysical $J=1$ pole at $m = \Lambda = 1.7\,m_\rho$. Enforcing the physical gap $m_{\rho^*}/m_\rho = 2.41(14)$ forces **exact VMD collapse** $b_1 m_\rho^2 \in [1 - \epsilon_0 - \epsilon_1,\, \min(1 + \epsilon_0, s) + \epsilon_1]$ ($s \equiv R\sqrt{H_0}$) for all $\Lambda < m_{\rho^*}$ (giving $[1.000, 1.000]$ at $\epsilon_0=\epsilon_1=0$, and $[0.904, 1.096]$ at $\Lambda = 1.7\,m_\rho$ with $\chi_F = 1$ Brodsky–Lepage UV arc error). Consequently, any value $b_1 m_\rho^2 > 1.10$—including both real-world $N_c=3$ PDG ($1.117 \pm 0.014$) and the $N_c\to\infty$ Gauge Theory Bootstrap `arXiv:2611.16824` ($1.275 \pm 0.167$ via $\bar\ell_{6,\infty} = 6.05(65)$ + TEK $f_\pi$)—**cannot be reconciled with SVZ truncation of $F(s)$ below the first excited vector threshold $\Lambda < m_{\rho^*} \approx 2.27\text{--}2.41\,m_\rho$ ($1.76\text{--}1.87\,\mathrm{GeV}$)** without large non-asymptotic UV tails ($\chi_F > 1$). For $\Lambda \ge m_{\rho^*}$, convexity of $(\beta - u)^2$ causes `Config C` to coincide identically with `Config B`, giving tightened two-sided bounds such as $b_1 m_\rho^2 \in [-0.282, 1.433]$ (FOPT5; full $1\sigma$ $[-0.320, 1.471]$) at $\Lambda = 2.412\,m_\rho$ and $[-0.610, 1.697]$ at $\Lambda = 3.0\,m_\rho$.

4. **Model 2: Dual-Certified $F(s)$-UV-Truncation-Free Upper Bound on $|b_1 m_\rho^2|$ (Theorem 3, Rigorously Proved for All $J\ge 0$ and $u\in[0,1]$):**
   Eliminating all UV truncation assumptions on $F(s)$ by combining the exact untruncated $b_1$ dispersion relation with both $a_{-1}(\Lambda)$ and $a_{+1}^{\mathrm{UV}}(\Lambda)$ from 5-loop $\Pi_{\rm pQCD}(s)$ leads to $H_{\mathrm{tail}}(t; S_0; n_{\max}) = \max_{w\in\mathcal{W}_{n_{\max}}} [\int_{1/S_0}^1 u^2 w_1(u) + \frac{1}{t}\int_0^{1/S_0} w_1(u)]$. In `Config A`, exhibiting the $u\to 0^+$ state and the $su$-pole amplitude at $u=1$ gives the lower bound $H_{\mathrm{tail}}^{(A)}(t; S_0; n_{\max}) \ge \max(H_{\mathrm{su}}, 1/t)$ with $H_{\mathrm{su}} = \frac{\log 512 - 6}{1 - \log 2} = 0.77667406\ldots$, while at every finite $n_{\max}$ we find $H_{\mathrm{tail}}^{(A)}(t; S_0; n_{\max}) > \max(H_{\mathrm{su}}, 1/t)$ strictly when $1/t < H_{\mathrm{tail}}$. To supply the **upper bound** required for $|b_1 m_\rho^2|$, we prove a general **Dual Reduction Lemma** and construct **explicit exact rational dual certificates valid for all integer $J \ge 0$, all real $u \in [0, 1]$, all $S_0 \ge 1$, all $t > 0$, and all $n_{\max} \ge n_0$**:
   - **Pen-and-paper exact certificate at $n_0 = 3$:** Using only the 3 lowest null constraints $(Y_{2,1}, X_{3,1}, Y_{3,1})$ with exact rational multipliers $(\frac{72}{515}, \frac{17}{515}, -\frac{9}{1030})$, elementary integer factorizations and quadratic discriminants prove $H_{\mathrm{tail}}^{(A)}(t; S_0; n_{\max}) \le \max(\frac{81}{103}, 1/t)$ for all $n_{\max} \ge 3$ (and a matching exact rational primal proves $H_{\mathrm{tail}}^{(A)}(t; S_0; 3) = \max(\frac{81}{103}, 1/t)$ identically, with $\frac{81}{103} = 0.78640777\ldots$).
   - **Exact rational Sturm + Bernstein-in-$1/q$ certificates at $n_0 = 5$ and $n_0 = 7$:** Verified purely in exact rational arithmetic (`fractions.Fraction`, zero floating-point rounding, zero spin cutoff), proving $M_5 = \frac{38837}{50000} = 0.77674$ ($n_{\max} \ge 5$) and $M_7 = \frac{194169}{250000} = 0.776676$ ($n_{\max} \ge 7$), squeezing the $n_{\max} \to \infty$ constant into $[H_{\mathrm{su}}, M_7] = [0.77667406, 0.77667600]$ (width $< 2\times 10^{-6}$). Thus, for all $n_{\max} \ge 7$ and all $\Lambda \ge m_\rho$:
     $$|b_1 m_\rho^2| \le \frac{1}{2\sqrt{6}\,\pi\,[f_\pi/(m_\rho\sqrt{N})]} \sqrt{M_7\, K_{-1}(\Lambda)\,\frac{\Lambda^2}{m_\rho^2} + K_{+1}^{\mathrm{UV}}(\Lambda)\,\frac{m_\rho^2}{\Lambda^2}}, \qquad M_7 = \frac{194169}{250000} = 0.776676.$$
   With 5-loop FOPT and TEK $f_\pi$, this rigorously certified bound gives $|b_1 m_\rho^2| \le 1.3267$ at $\Lambda/m_\rho = 1.2$ ($M_3$: $1.3320$), $1.5703$ at $1.7$ ($M_3$: $1.5789$), $2.0908$ at $2.412$ ($M_3$: $2.1034$), and $2.5589$ at $3.0$ ($M_3$: $2.5746$) — matching the $H_{\mathrm{su}}$ lower-envelope reference to $< 1.25 \times 10^{-6}$ relative difference. Adding TEK $(\Delta_2, m_{a_0}, m_{\rho^*})$ forbids the pure $m\to\infty$ state ($w_1(0^+) \le 1 - \frac{m_{a_0}^2 \Delta_2}{4 m_\rho^2}$) and yields finite-$n_{\max}$ primal–dual LP bounds (computed at $n_{\max}=9$, continuously dual-certified at $n_{\max}=7$) tightening Model 2 to $|b_1 m_\rho^2| \le 1.2853$ (central `Config C`) / $1.3057$ (`Config B` $1\sigma$ box; full $1\sigma$ $1.3788$) at $\Lambda/m_\rho = 1.2$, $1.5166$ / $1.5303$ ($1\sigma$: $1.6000$) at $\Lambda/m_\rho = 1.7$, and $1.9905$ / $2.0091$ ($1\sigma$: $2.0943$) at $\Lambda/m_\rho = 2.412$.

5. **Quantitative Benchmark Tests & First Fits of DeGrand's $N_c=3,4,5$ Lattice Form-Factor Tables:**
   - All current benchmarks—VMD ($1.000$), PDG $N_c=3$ ($1.117 \pm 0.014$), and GTB `arXiv:2611.16824` ($1.275 \pm 0.167$ from $\bar\ell_{6,\infty}$+TEK $f_\pi$, $1.124 \pm 0.285$ from $\bar\ell_{6,\infty}$+GTB $f_\pi$ at GTB's $m_\pi = 140\,\mathrm{MeV}$, $1.232 \pm 0.224$ direct)—are compatible with the 5-loop TEK-sharpened bootstrap at $\Lambda \ge m_{\rho^*} \approx 2.41\,m_\rho$ (in particular at GTB's own matching scale $\sqrt{s_0} = 2.0\,\mathrm{GeV} \approx 2.58\,m_\rho$, where central `Config C` allows $b_1 m_\rho^2 \in [-0.366, 1.499]$, and Model 2 already allows $|b_1 m_\rho^2| \le 1.99\text{--}2.09$ at $\Lambda = 2.412\,m_\rho$ and $\le 2.43\text{--}2.56$ at $\Lambda = 3.0\,m_\rho$).
   - Fitting DeGrand's published heavy-pion ($m_\pi/m_V \approx 0.62$, single $a \approx 0.1\,\mathrm{fm}$) $N_c=3,4,5$ lattice form-factor tables (`arXiv:2412.14143` Tables I–IV) with a charge-conserving monopole ansatz yields $b_1 m_V^2 = 1.040(91)$ ($N_c=3$), $1.404(76)$ ($N_c=4$), $0.951(48)$ ($N_c=5$), with constant-fit average $b_1 m_V^2 = 1.073 \pm 0.037$ (PDG-scaled $\pm 0.132$, $\chi^2/2 = 25.68$; lattice-$E(p)$ dispersion: $1.099 \pm 0.038$, PDG-scaled $\pm 0.135$). While qualitatively consistent with $O(1)$ VMD behavior across $N_c$, these heavy-mass single-spacing data cannot be extrapolated to $m_\pi \to 0$ or $a \to 0$.

---

## Claim

partial result

Rigorous partial resolution and substantial improvement of the published large-$N$ form-factor bootstrap record of `arXiv:2606.19420`.

Specifically:
- **Solved / Rigorously Improved (Bootstrap & Matching Part):** We deliver a complete, primal–dual certified treatment of the large-$N$ form-factor bootstrap upper and lower bounds on $b_1 m_\rho^2(\Lambda/m_\rho)$ and $\Lambda_{\min}/m_\rho$, incorporating 5-loop large-$N$ pQCD (FOPT and CIPT, scale variation, step-scaling $\Lambda_{\overline{\mathrm{MS}}}/m_\rho$), an exact proof of LO OPE condensate vanishing and NLO gluon-condensate bounds, explicit Brodsky–Lepage UV form-factor arc error propagation, exact-rational all-$J$/all-$u$ dual-certified $F(s)$-UV-truncation-free bounds (Model 2 `Config A`) plus finite-$n_{\max}$ dual-certified TEK-sharpened Model 2 bounds (`Config B`, `Config C`), post-June-2026 continuum+chiral TEK lattice inputs ($\Delta_2, m_{a_0}, m_{\rho^*}$, Wilson and overlap $f_\pi/m_\rho$), and quantitative tests against `arXiv:2611.16824`, PDG $N_c=3$, and newly fitted $N_c=3,4,5$ lattice data from `arXiv:2412.14143`.
- **Remains Strictly Open (First-Principles Lattice Part):** Determining $b_1 m_\rho^2$ directly in the continuum, chiral, and large-$N$ limits from first-principles lattice QCD requires new multi-spacing, multi-pion-mass large-$N$ lattice 3-point correlator (or Feynman–Hellmann / background-field) simulations (e.g., in the TEK formulation), which cannot be performed from existing published ensembles alone.

---

## Which open part

PC-004376 contains two coupled open questions originally posed in `arXiv:2606.19420` (Sec. 4.3) and restated as open in `arXiv:2610.35176` (Sec. 6):

1. **Open Part A (First-principles continuum+chiral+large-$N$ value of $b_1 m_\rho^2$):** Remains **open** as a lattice QCD computational target. No published simulation computes $F(q^2)$ or $\langle r_\pi^2\rangle$ with continuum, chiral, and large-$N$ extrapolations; existing data consist solely of DeGrand (`arXiv:2412.14143`, single coarse spacing $a\approx 0.1\,\mathrm{fm}$, single heavy $m_\pi \approx 650\,\mathrm{MeV}$) and the non-lattice fixed-$m_\pi = 140\,\mathrm{MeV}$ Gauge Theory Bootstrap extrapolation (`arXiv:2611.16824`).
2. **Open Part B (Testing and sharpening the large-$N$ form-factor bootstrap bound on $b_1 m_\rho^2$ as a function of $\Lambda/m_\rho$, including perturbative matching and UV uncertainties):** **Directly addressed and substantially advanced here.** `arXiv:2606.19420` only computed the 1-loop central upper bound on $\langle r_\pi^2\rangle m_\rho^2$ (with no lower bound, no higher-loop pQCD or scale/scheme uncertainties for $b_1$, no OPE or $F(s)$ UV arc error analysis, and no post-June-2026 TEK spectral/scattering inputs). We resolve all of those theoretical and numerical gaps and establish sharp quantitative test criteria ready for immediate comparison once continuum+chiral TEK 3-point results become available.

---

## Derivation

### 1. Conventions and Large-$N$ Chiral Matching

Following `arXiv:2606.19420`, in the leading 't Hooft limit ($N \to \infty$ at fixed $N_f$ and $\lambda \equiv 4\pi \alpha_s N$ fixed) followed by the chiral limit ($m_q \to 0$), the conserved isovector current $J_{Va}^\mu = \bar\psi \gamma^\mu T_a \psi$ ($\mathrm{Tr}(T_a T_b) = \tfrac12\delta_{ab}$) defines the vacuum polarization $\Pi(s)$ and pion vector form factor $F(s)$ (with timelike $s > 0$ positive):
$$\Pi_{\rm low}(s) = a_0 + a_1 s + a_2 s^2 + \cdots, \qquad F_{\rm low}(s) = 1 + b_1 s + b_2 s^2 + \cdots,$$
$$\mathrm{Im}\,\Pi(s) = \pi\rho^{(\gamma\gamma)}(s) = \pi\sum_{n\in 1^{--}} f_n^2\delta(s-m_n^2), \qquad \mathrm{Im}\,F(s) = \pi\rho^{(\gamma 2\pi)}(s) = \pi\sum_{n\in 1^{--}} g_{\pi\pi n} f_n m_n \delta(s-m_n^2).$$
With the $f_\pi \simeq 92.2\,\mathrm{MeV}$ convention ($\langle 0|J_{Aa}^\mu(0)|\pi_b(p)\rangle = i f_\pi p^\mu\delta_{ab}$, $f_\pi \sim \sqrt{N}$), the pion charge radius and chiral Lagrangian coupling $\kappa_3 = L_9$ obey
$$\langle r_\pi^2\rangle = 6 b_1, \qquad b_1 = \frac{2\kappa_3}{f_\pi^2} \implies b_1 m_\rho^2 = \frac{\langle r_\pi^2\rangle m_\rho^2}{6} = \frac{2\kappa_3 m_\rho^2}{f_\pi^2} = \frac{\bar\ell_6/N}{96\pi^2\,[f_\pi/(m_\rho\sqrt{N})]^2} \quad (N\to\infty),$$
where $\kappa_3 = L_9 = \bar\ell_6/(192\pi^2)$ at leading order in $1/N$ (chiral logs are $O(1/N)$ suppressed). For the planar $\pi\pi$ amplitude $M_{\rm low}(s,u) = g_{1,0}(s+u) + g_{2,0}(s^2+u^2) + 2g_{2,1} su + \cdots$ with $g_{1,0} = 1/(2f_\pi^2)$, the normalized couplings (`arXiv:2203.11950`, `arXiv:2610.35176` Eq. (5.15)) are $\tilde g_2 = g_{2,0} m_\rho^2/g_{1,0}$ and $\tilde g_2' = 2 g_{2,1} m_\rho^2/g_{1,0}$.

### 2. Exact Schur-Complement Reduction, Analytic Theorems, and Dual Certificates

Setting $M \equiv m_\rho = 1$, $u \equiv m_\rho^2/m^2 \in (0, 1]$, $S_0 \equiv \Lambda^2/m_\rho^2 \ge 1$, and defining the normalized $4\pi$ probability measure $w_J(u) \equiv \frac{1}{g_{1,0}} \frac{n_J}{\pi}\rho_J^{(4\pi)}(1/u)\,du \ge 0$ ($n_J = 16\pi(2J+1)$, using $\frac{dm^2}{m^4} = u^2\frac{du}{u^2} = du$), all pure-amplitude dispersion relations and crossing null constraints up to Mandelstam order $n_{\max}$ define the feasible measure cone $\mathcal{W}_{n_{\max}}$:
$$\sum_{J\ge 0}\int_0^1 w_J(u) = 1, \qquad \sum_{J\ge 0}\int_0^1 u^{n-1} N_i(J)\, w_J(u) = 0 \qquad (2 \le n \le n_{\max}),$$
where $N_i(J) \in \{X_{n,l}(J), Y_{n,k}(J)\}$ are the exact $SU$/$ST$ crossing null constraints of `arXiv:2203.11950`, evaluated in exact rational arithmetic via `fractions.Fraction`. Writing $q \equiv J(J+1)$ and $s_J \equiv (-1)^J$, the first three null constraints ($n \le 3$) are
$$Y_{2,1}(J) = 2(1 - s_J) - q, \qquad X_{3,1}(J) = \frac{1}{4}q(q - 6), \qquad Y_{3,1}(J) = -3(1 - s_J) + (1 - 2s_J)q.$$
In particular, $Y_{2,1}(J)$ yields the **exact algebraic identity**:
$$4 - J(J+1) - Y_{2,1}(J) = 2\bigl(1 + (-1)^J\bigr) = 4\,\mathbf{1}_{J\text{ even}}.$$
Hence, modulo $\langle u Y_{2,1}(J)\rangle = 0$, the TEK $\pi^+\pi^+$ scattering combination of `arXiv:2610.35176` Eq. (5.16) reduces to a strictly nonnegative, well-conditioned even-spin moment:
$$\Delta_2 \equiv 4\tilde g_2 - \tilde g_2' = \sum_{J\ge 0}\int_0^1 \bigl(4 - J(J+1)\bigr) u\, w_J(u) = 4\sum_{J\text{ even}}\int_0^1 u\, w_J(u) \ge 0.$$

**Exact asymptotic $J\to\infty$ impact-parameter structure.** Since $P_J^{(r)}(1) = \frac{1}{2^r r!}\prod_{j=0}^{r-1}(q - j(j+1))$ is an exact polynomial in $q = J(J+1)$ of degree $r$ identically for all integer $J \ge 0$ (including $J < r$, where the $j=J$ factor vanishes), every $N_i(J)$ at level $n$ is an exact polynomial in $q$ of degree $\le n - 1$ for each fixed parity $s_J \in \{+1, -1\}$. Taking $J\to\infty, u\to 0$ at fixed $\tau \equiv q u \in [0,\infty)$ gives $u^{n-1} Y_{2,1}(J) \to -\tau$, $u^{n-1} X_{n,1}(J) \to \tau^{n-1}/((n-1)!)^2$ ($n \ge 3$), while *all other* null constraints ($X_{n,l\ge 2}$, $Y_{n\ge 3, k}$) and $4\mathbf{1}_{J\text{ even}} u$ vanish as $O(1/q) \to 0$. Including the exact $J\to\infty$ impact-parameter columns $(\tau \ge 0)$ and the recession ray $e_{X(n_{\max},1)}$ eliminates high-spin truncation artifacts in our LP engine.

**Model 1 (SVZ-truncated $F(s)$ with explicit UV arc tolerances $\epsilon_0, \epsilon_1$).** Write $b_0 = b_0^{\rm IR} + \delta b_0 = 1$ and $b_1 m_\rho^2 = b_1^{\rm IR} m_\rho^2 + \delta b_1 m_\rho^2$ with $|\delta b_0| \le \epsilon_0$, $|\delta b_1 m_\rho^2| \le \epsilon_1$, where $b_k^{\rm IR} = \int_{m_\rho^2}^{\Lambda^2} \frac{dm^2}{m^{2k+2}} \rho^{(\gamma 2\pi)}(m^2)$ and $a_{-1}(\Lambda) = \int_{m_\rho^2}^{\Lambda^2} dm^2\,\rho^{(\gamma\gamma)}(m^2)$. For any $\sigma \in \{+1,-1\}$ and Lagrange multiplier $\beta \in \mathbb{R}$, spin-1 $2\times 2$ unitarity ($\rho^{(\gamma\gamma)} \frac{n_1}{\pi}\rho_1^{(4\pi)} \ge \tfrac12[\rho^{(\gamma 2\pi)}]^2$) and Cauchy–Schwarz on $[m_\rho^2, \Lambda^2]$ yield
$$\bigl|\sigma b_1^{\rm IR} m_\rho^2 - \beta b_0^{\rm IR}\bigr| \le \sqrt{2 a_{-1}(\Lambda) g_{1,0}}\,\sqrt{\int_{1/S_0}^1 (\beta - \sigma u)^2 w_1(u)} \le R(\Lambda)\sqrt{H_\sigma(\beta; S_0)},$$
where $H_\sigma(\beta; S_0) \equiv \max_{w\in\mathcal{W}} \int_{1/S_0}^1 (\beta - \sigma u)^2 w_1(u)$ satisfies the exact symmetry $H_-(\beta; S_0) = H_+(-\beta; S_0)$. Strong duality holds because the $2\times 2$ SDP dual matrix
$$\begin{pmatrix} x/u & (y-\sigma u)/\sqrt{2} \\ (y-\sigma u)/\sqrt{2} & z u + \sum_i \lambda_i u^n N_i(1) \end{pmatrix} \succeq 0 \quad \Longleftrightarrow \quad z + \sum_i \lambda_i u^{n-1} N_i(1) \ge \frac{(y-\sigma u)^2}{2x}$$
optimizes over $x > 0$ via AM–GM to $R(\Lambda)\sqrt{H_\sigma(y; S_0)}$. Maximizing over $|\delta b_0|\le\epsilon_0, |\delta b_1 m_\rho^2|\le\epsilon_1$ and minimizing over $\beta\in\mathbb{R}$ gives the exact two-sided convex optimization stated in `## Result` (with feasibility condition $R(\Lambda)\sqrt{H_0(S_0)} \ge 1 - \epsilon_0$, where $H_0(S_0) = H_+(1, \sigma=0; S_0)$ determines $\tilde b_{0,\max}^{\rm SVZ} = \sqrt{2 H_0(S_0)}$).

**Theorem 1 (Exact No-Null-Constraint Two-Sided Bound).** Dropping null constraints, $H_+^{\rm no\text{-}NC}(\beta; S_0) = \max_{u\in[1/S_0, 1]}(\beta-u)^2 = (|\beta - \bar u| + \delta u)^2$ with $\bar u = \frac{1+S_0^{-1}}{2}$, $\delta u = \frac{1-S_0^{-1}}{2}$. For $R \ge 1+\epsilon_0$, both convex objectives attain their exact global extremum at $\beta^* = \bar u$, yielding $b_{1,\pm}^{\rm no\text{-}NC} m_\rho^2 = \bar u(1\pm\epsilon_0) \pm (\delta u\, R + \epsilon_1)$.

**Theorem 2 (Isolated-$\rho$ VMD Collapse Below $m_{\rho^*}$ & Endpoint Equivalence Above $m_{\rho^*}$).** When the spin-1 spectrum has an isolated $\rho$ at $u=1$ and a gap up to $m_{\rho^*}$ ($u \le u_{\rho^*} \equiv m_\rho^2/m_{\rho^*}^2$):
1. For $\Lambda < m_{\rho^*}$ ($1/S_0 > u_{\rho^*}$), the sole $J=1$ point inside $[1/S_0, 1]$ is $u=1$, so $H_+(\beta; S_0) = (\beta - 1)^2 H_0$ is independent of $\Lambda$, and for $s \equiv R\sqrt{H_0} \ge 1 - \epsilon_0$:
   $$1 - \epsilon_0 - \epsilon_1 \le b_1 m_\rho^2 \le \min(1 + \epsilon_0,\, s) + \epsilon_1 \quad \xrightarrow{\epsilon_0=\epsilon_1=0} \quad b_1 m_\rho^2 = 1 \text{ (exact VMD)}.$$
2. For $\Lambda \ge m_{\rho^*}$ ($1/S_0 \le u_{\rho^*}$), $(\beta-u)^2$ is convex in $u$ on $[1/S_0, 1]$ and attains its maxima at the endpoints $u=1$ and $u=1/S_0 \le u_{\rho^*}$, both of which are allowed; hence the bounds of `Config C` coincide identically with `Config B` (no $m_{\rho^*}$ gap) for all $\Lambda \ge m_{\rho^*}$.

**Theorem 3 (Model 2: Dual-Certified $F(s)$-UV-Truncation-Free Upper Bound).** Using the *exact untruncated* dispersion relation $b_1 m_\rho^2 = \int_{m_\rho^2}^\infty \frac{dm^2}{m^4} m_\rho^2 \rho^{(\gamma 2\pi)}(m^2)$ together with both $a_{-1}(\Lambda) = \int_{m_\rho^2}^{\Lambda^2} dm^2 \rho^{(\gamma\gamma)}$ and $a_{+1}^{\rm UV}(\Lambda) = \int_{\Lambda^2}^\infty \frac{dm^2}{m^4}\rho^{(\gamma\gamma)}$ from $\Pi_{\rm pQCD}(s)$ (zero assumption on $F(s)$ above $\Lambda$), splitting at $\Lambda^2$ with weight ratio $t > 0$ and applying spin-1 $2\times 2$ unitarity and Cauchy–Schwarz gives
$$|b_1 m_\rho^2| \le \inf_{t > 0} \sqrt{\bigl[C_{-1}(\Lambda) + t\, C_{+1}^{\rm UV}(\Lambda)\bigr]\, H_{\rm tail}(t; S_0; n_{\max})}, \qquad H_{\rm tail}(t; S_0; n_{\max}) \equiv \max_{w\in\mathcal{W}_{n_{\max}}}\!\left[\int_{1/S_0}^1 u^2 w_1(u) + \frac{1}{t}\int_0^{1/S_0} w_1(u)\right],$$
where $C_{-1}(\Lambda) = 2 g_{1,0} a_{-1}(\Lambda) = \frac{S_0 K_{-1}(\Lambda)}{24\pi^2 [f_\pi/(m_\rho\sqrt{N})]^2}$ and $C_{+1}^{\rm UV}(\Lambda) = 2 g_{1,0} m_\rho^4 a_{+1}^{\rm UV}(\Lambda) = \frac{K_{+1}^{\rm UV}(\Lambda)}{24\pi^2 S_0 [f_\pi/(m_\rho\sqrt{N})]^2}$.

In `Config A` (no $\Delta_2$ constraint):
1. **Primal lower bound:** The $u \to 0^+$ state ($w_1(0^+) = 1$, decoupling from all null constraints) attains $1/t$, while the $su$-pole amplitude at $u = 1$ (`arXiv:2203.11950`, `arXiv:2606.19420`) attains $H_{\rm su} = \frac{\log 512 - 6}{1 - \log 2} = 0.7766740598\ldots$. Thus $H_{\rm tail}^{(A)}(t; S_0; n_{\max}) \ge \max(H_{\rm su}, 1/t)$ for all $n_{\max}$, $S_0 \ge 1$, and $t > 0$. However, at any finite $n_{\max}$, $H_{\rm tail}^{(A)}(t; S_0; n_{\max})$ strictly exceeds $H_{\rm su}$ when $1/t < H_{\rm tail}$, so proving an upper bound on $|b_1 m_\rho^2|$ requires a dual certificate valid for all $J \in \mathbb{Z}_{\ge 0}$ and all $u \in [0, 1]$.
2. **Dual Reduction Lemma (upper bound for all $S_0 \ge 1$, $t > 0$, $n_{\max} \ge n_0$):** Suppose at some null-constraint order $n_0$ there exist a constant $M > 0$ and real multipliers $\{\lambda_i\}_{n_i \le n_0}$ defining $F(J, u) \equiv \sum_{n_i \le n_0} \lambda_i u^{n_i - 1} N_i(J)$ such that
   $$\text{(i)}\; M + F(J, u) \ge 0 \;\;\forall J \in \mathbb{Z}_{\ge 0}\setminus\{1\},\, u \in [0,1], \qquad \text{(ii)}\; M + F(1, u) \ge u^2 \;\;\forall u \in [0,1], \qquad \text{(iii)}\; F(1, u) \ge 0 \;\;\forall u \in [0,1].$$
   Then for **every** $n_{\max} \ge n_0$, **every** $S_0 \ge 1$, and **every** $t > 0$,
   $$H_{\rm tail}^{(A)}(t; S_0; n_{\max}) \le \max\!\left(M,\, \frac{1}{t}\right), \qquad\text{and therefore}\qquad |b_1 m_\rho^2| \le \sqrt{M\, C_{-1}(\Lambda) + C_{+1}^{\rm UV}(\Lambda)}.$$
   *Proof:* Let $A \equiv \max(M, 1/t) \ge M$ and define $P_J(u) \equiv A + F(J, u)$. Since $\mathcal{W}_{n_{\max}} \subseteq \mathcal{W}_{n_0}$, every $w \in \mathcal{W}_{n_{\max}}$ satisfies $\sum_J \int_0^1 w_J(u) = 1$ and $\sum_J \int_0^1 F(J, u) w_J(u) = 0$, hence $\sum_J \int_0^1 P_J(u) w_J(u) = A$. Now check pointwise domination:
   - for $J \ne 1$, $u \in [0,1]$: $P_J(u) = (A - M) + [M + F(J,u)] \ge 0$ by (i);
   - for $J = 1$, $u \in [1/S_0, 1]$: $P_1(u) = (A - M) + [M + F(1,u)] \ge u^2$ by (ii);
   - for $J = 1$, $u \in [0, 1/S_0)$: $P_1(u) = A + F(1,u) \ge A \ge 1/t$ by (iii).
   Integrating against $w_J(u) \ge 0$ gives $\int_{1/S_0}^1 u^2 w_1(u) + \frac{1}{t}\int_0^{1/S_0} w_1(u) \le A = \max(M, 1/t)$. Finally, minimizing $[C_{-1} + t\,C_{+1}^{\rm UV}]\max(M, 1/t)$ over $t > 0$ attains its unique global minimum $M C_{-1} + C_{+1}^{\rm UV}$ at $t^* = 1/M$. $\blacksquare$
3. **Explicit Closed-Form Pen-and-Paper Dual Certificate at $n_0 = 3$ ($M_3 = \frac{81}{103}$, Exact Equality at $n_{\max} = 3$):**
   Take $M_3 = \frac{81}{103} \approx 0.78640777$, $\lambda_{Y_{2,1}} = \frac{72}{515}$, $\lambda_{X_{3,1}} = \frac{17}{515}$, $\lambda_{Y_{3,1}} = -\frac{9}{1030}$. Clearing denominators by $2060$ gives the integer quadratic polynomial $Q_J(u) \equiv 2060\,[M_3 + F_3(J, u)] = 1620 + 288\, Y_{2,1}(J)\, u + [68\, X_{3,1}(J) - 18\, Y_{3,1}(J)] u^2$:
   - $J = 0$: $Q_0(u) = 1620 > 0$.
   - $J = 1$ ($Y_{2,1}=2, X_{3,1}=-2, Y_{3,1}=0$): $2060\,F_3(1,u) = 8 u(72 - 17 u) \ge 0$ on $[0,1]$ (verifying (iii)), and $Q_1(u) - 2060\,u^2 = 1620 + 576 u - 2196 u^2 = 4(1-u)(405 + 549 u) \ge 0$ on $[0,1]$ (verifying (ii)).
   - $J = 2$: $Q_2(u) = 1620 - 1728 u + 108 u^2 = 108(1-u)(15-u) \ge 0$ on $[0,1]$.
   - $J = 3$: $Q_3(u) = 1620 - 2304 u + 684 u^2 = 36(1-u)(45-19u) \ge 0$ on $[0,1]$.
   - $J = 4$: $Q_4(u) = 1620 - 5760 u + 5120 u^2 = 20(9 - 16 u)^2 \ge 0$ on $\mathbb{R}$.
   - All even $J \ge 6$ ($q = J(J+1) \ge 42$): $Q_J(u) = 1620 - 288 q u + q(17q - 84) u^2$ has positive leading coefficient $q(17q-84) > 0$ and discriminant $\Delta_J^{\rm even} = 27216\,q\,(20 - q) < 0$, so $Q_J(u) > 0$ for all $u \in \mathbb{R}$.
   - All odd $J \ge 5$ ($q = J(J+1) \ge 30$): $Q_J(u) = 1620 + 288(4-q)u + (17q^2 - 156 q + 108) u^2$ has positive leading coefficient and discriminant $\Delta_J^{\rm odd} = -27216 q^2 + 347328 q + 627264 < 0$ (whose positive root is $q_+ \approx 14.366 < 30$), so $Q_J(u) > 0$ for all $u \in \mathbb{R}$.
   - $J \to \infty$ ($\tau = qu \ge 0$): $Q_\infty(\tau) = 1620 - 288\tau + 17\tau^2$ has discriminant $-27216 < 0$, so $Q_\infty(\tau) > 0$ for all $\tau \in \mathbb{R}$.

   Moreover, the discrete primal measure $w_1(1) = \frac{81}{103}$, $w_2(1) = \frac{1665}{12257}$, $w_3(1) = \frac{63}{1751}$, $w_4(\frac{9}{16}) = \frac{512}{12257}$ is strictly positive and satisfies normalization and all three $n \le 3$ null constraints identically. Hence $H_{\rm tail}^{(A)}(t; S_0; 3) = \max(\frac{81}{103}, 1/t)$ **identically**, and $H_{\rm tail}^{(A)}(t; S_0; n_{\max}) \le \max(\frac{81}{103}, 1/t)$ for all $n_{\max} \ge 3$.
4. **Sharpened Exact Rational Dual Certificates at $n_0 = 5$ and $n_0 = 7$ (All $J \in \mathbb{Z}_{\ge 0}$, All $u \in [0, 1]$, Zero Floating-Point Error):**
   For higher odd $n_0$, writing $P_J(u) = \sum_{j=0}^{n_0-1} Q_j^{(s_J)}(\tau)\,\varepsilon^j$ with $\tau = q u \ge 0$ and $\varepsilon = 1/q \in [0, \varepsilon_0]$ ($\varepsilon_0 = [J_0(J_0+1)]^{-1}$) and expanding exactly in the Bernstein basis of $t = \varepsilon/\varepsilon_0 \in [0, 1]$ gives
   $$P_J(u) = \sum_{r=0}^{n_0 - 1} \binom{n_0-1}{r} t^r (1-t)^{n_0-1-r}\, B_r^{(s_J)}(\tau), \qquad B_r^{(s_J)}(\tau) \equiv \sum_{j=0}^{r} \frac{\binom{r}{j}}{\binom{n_0-1}{j}}\,\varepsilon_0^j\, Q_j^{(s_J)}(\tau).$$
   Because the Bernstein weights are nonnegative and sum to 1, certifying in **exact rational arithmetic (`fractions.Fraction`)** via Sturm's theorem that (a) every $B_r^{(s_J)}(\tau) > 0$ on $[0, \infty)$ for both parities $s_J = \pm 1$ (which also covers $B_0 = P_\infty$), (b) $P_J(u) > 0$ on $[0, 1]$ for all $J \in \{0, 2, \dots, J_0 - 1\}$, and (c) $F(1,u)/u > 0$ and $P_1(u) - u^2 > 0$ on $[0, 1]$ proves conditions (i)–(iii) of the Dual Reduction Lemma for **every** $J \ge 0$ and $u \in [0, 1]$ with zero approximation. Executing this exact rational proof in `verify.py` certifies:
   - **$n_0 = 5$ ($J_0 = 10$, 10 rational multipliers with $\mathrm{den} \le 10^6$):** $M_5 = \frac{38837}{50000} = 0.77674$ ($\lambda_{Y_{2,1}} = \frac{51260}{348367}$, $\lambda_{X_{3,1}} = \frac{40109}{910744}$, $\lambda_{Y_{3,1}} = -\frac{3235}{164178}$, $\lambda_{X_{4,1}} = -\frac{9344}{957269}$, $\lambda_{Y_{4,1}} = -\frac{2339}{242912}$, $\lambda_{Y_{4,2}} = \frac{1475}{152379}$, $\lambda_{X_{5,1}} = \frac{1006}{815953}$, $\lambda_{X_{5,2}} = \frac{845}{976978}$, $\lambda_{Y_{5,1}} = -\frac{9382}{942747}$, $\lambda_{Y_{5,2}} = \frac{9178}{906281}$), giving $\sqrt{M_5/H_{\rm su}} = 1.00004245$.
   - **$n_0 = 7$ ($J_0 = 16$, 21 rational multipliers with $\mathrm{den} \le 10^{10}$, hardcoded and verified in `verify.py`):** $M_7 = \frac{194169}{250000} = 0.776676$, giving $\sqrt{M_7/H_{\rm su}} = 1.000001249$.

   Consequently, for **all** $n_{\max} \ge 7$, **all** $S_0 \ge 1$, and **all** $t > 0$,
   $$\max\!\left(H_{\rm su},\, \frac{1}{t}\right) \le H_{\rm tail}^{(A)}(t; S_0; n_{\max}) \le \max\!\left(\frac{194169}{250000},\, \frac{1}{t}\right), \qquad |b_1 m_\rho^2| \le \sqrt{\frac{194169}{250000}\, C_{-1}(\Lambda) + C_{+1}^{\rm UV}(\Lambda)}.$$
   (Whether $\lim_{n_{\max}\to\infty} H_0(1; n_{\max}) = H_{\rm su}$ holds *exactly* analytically remains unproved in `arXiv:2203.11950` and `arXiv:2606.19420`, though our certified interval $[0.77667406, 0.77667600]$ and numerical $n_{\max}=9$ value $0.77667407$ pin it to better than $2 \times 10^{-6}$.)
5. **TEK-sharpened Model 2 (`Config B` and `Config C`, finite-$n_{\max}$ numerical bounds):** Adding TEK $\Delta_2 > 0$ and $m_{a_0}$ forces $\sum_{J\text{ even}} w_J \ge \frac{m_{a_0}^2 \Delta_2}{4 m_\rho^2}$, bounding $w_1(0^+) \le 1 - \frac{m_{a_0}^2 \Delta_2}{4 m_\rho^2} < 1$ and strictly tightening Model 2. For `Config B` and `Config C`, we compute Model 2 numerically via equilibrated primal–dual LP at finite $n_{\max} = 9$, verify smooth monotonic $n_{\max}$ convergence across $n_{\max} \in \{3, 5, 7, 9\}$ (e.g., `Config B` at $\Lambda/m_\rho = 1.7$: $1.5559 \to 1.5351 \to 1.5314 \to 1.5303$), and certify continuous-spectrum duals at $n_{\max} = 7$ over $J \in [0, 60]$, $u \in [0, 1]$, and $J \to \infty$.

### 3. 5-Loop Large-$N$ pQCD and OPE Contour Matching

Writing $-Q^2 \frac{d\Pi_{\rm pQCD}(-Q^2)}{dQ^2} = \frac{N}{24\pi^2} D_{\rm red}(Q^2)$ with $D_{\rm red}(Q^2) = 1 + \sum_{n=1}^4 c_n \bar\lambda(Q^2)^n$ and $\bar\lambda \equiv N\alpha_s/\pi = \lambda/(4\pi^2)$, integration by parts around $|s| = \Lambda^2$ ($Q^2 = -s = \Lambda^2 e^{i\theta}$, $\theta \in [-\pi, \pi]$) with antiderivatives vanishing at the pinch point $s = +\Lambda^2$ yields the exact contour identities:
$$K_{-1}(\Lambda) \equiv \frac{a_{-1}(\Lambda)}{\frac{N}{24\pi^2}\Lambda^2} = \frac{1}{2\pi}\int_{-\pi}^{\pi} d\theta\,(1 + e^{i\theta})\, D_{\rm red}(\Lambda^2 e^{i\theta}), \qquad K_{+1}^{\rm UV}(\Lambda) \equiv \frac{a_{+1}^{\rm UV}(\Lambda)}{\frac{N}{24\pi^2}\Lambda^{-2}} = \frac{1}{2\pi}\int_{-\pi}^{\pi} d\theta\,(1 + e^{-i\theta})\, D_{\rm red}(\Lambda^2 e^{i\theta}).$$
Taking the 't Hooft limit ($C_A = N$, $C_F/N \to \tfrac12$, $d_A^{abcd}d_A^{abcd}/N_A \to N^4/24$, $d_F^{abcd}d_A^{abcd}/d_R \to N^4/48$, $n_f/N \to 0$) directly from the general-gauge-group 5-loop $\beta$-function (`arXiv:1701.01404`, cross-checked at 4-loop with `hep-ph/9701390`) and 5-loop non-singlet Adler function (`arXiv:1001.3606`) gives:
$$\bar\beta_0 = \frac{11}{12} \approx 0.91667, \quad \bar\beta_1 = \frac{17}{24} \approx 0.70833, \quad \bar\beta_2 = \frac{2857}{3456} \approx 0.82668, \quad \bar\beta_3 \approx 1.23239, \quad \bar\beta_4 \approx 2.00286,$$
$$c_1 = \frac{3}{8} = 0.375, \quad c_2 \approx 0.245609, \quad c_3 \approx 0.788470, \quad c_4 \approx 1.920025.$$
The scale ratio $\Lambda_{\overline{\mathrm{MS}}}/m_\rho^{(\chi)} = \frac{0.639(36)}{1.2068(46)\times 1.783(47)} = 0.2970 \pm 0.0185$ follows from Bonanno et al. (`arXiv:2607.07176`, step-scaling $\Lambda_{\overline{\mathrm{MS}}}\sqrt{8t_0}|_{N\to\infty} = 0.639(36)$ and $\sqrt{8t_0\sigma}|_{N\to\infty} = 1.2068(46)$) and `arXiv:2508.05446` ($m_\rho^{(\chi)}/\sqrt{\sigma} = 1.783(47)$), agreeing with the updated Butti et al. value reported in `arXiv:2607.07176` ($0.6375(88)/\sqrt{8t_0} \Rightarrow 0.2963(89)$) and `arXiv:2606.19420` ($0.30(1)$).

**Exact LO OPE vanishing and NLO gluon-condensate bound.** Any pure power correction $C_d/Q^{2d}$ ($d \ge 2$, including the dimension-4 gluon condensate $\Pi_{G^2}(s) = \frac{1}{24 s^2}\langle\frac{\alpha_s}{\pi} G^a_{\mu\nu} G^{a\,\mu\nu}\rangle$, $d=2$) gives $\frac{1}{2\pi}\int_{-\pi}^{\pi}(1 + e^{\pm i\theta}) e^{-id\theta} d\theta = 0$ identically. The first non-vanishing gluon-condensate contribution arises solely from the $O(\bar\lambda^2 \ln(Q^2/\Lambda^2))$ running of its NLO Wilson coefficient, yielding $|\delta K_{-1}^{G^2}(\Lambda)| \le \tfrac12 C_{4,\mathrm{norm}} \bar\beta_0 \bar\lambda(\Lambda)^2 (\Lambda/m_\rho)^{-4}$ (with $C_{4,\mathrm{norm}} = \frac{2\pi^2}{N m_\rho^4}\langle\frac{\alpha_s}{\pi} G^2\rangle \approx 0.22$), which is $\le 0.00399$ at $\Lambda/m_\rho = 1.2$ and $\le 0.00065$ at $\Lambda/m_\rho = 1.7$.

**Conservative Brodsky–Lepage UV form-factor arc error.** Using the large-$N$ Brodsky–Lepage scaling $|F_{\rm BL}(s)| = 18\pi^2 \bar\lambda(|s|)[f_\pi/(m_\rho\sqrt{N})]^2 m_\rho^2/|s|$ (matching $16\pi \alpha_s f_\pi^2/|s|$ at $N_c=3$ via $36\pi(C_F/N_c)\alpha_s f_\pi^2/|s|$), we bound potential UV arc / duality-violation truncation errors in $F(s)$ conservatively by $\epsilon_0(\Lambda) = \chi_F \cdot 18\pi^2 \bar\lambda(\Lambda)[f_\pi/(m_\rho\sqrt{N})]^2/(\Lambda/m_\rho)^2$, $\epsilon_1(\Lambda) = \epsilon_0(\Lambda)/(\Lambda/m_\rho)^2$, testing $\chi_F = 0$ (strict SVZ truncation) and $\chi_F = 1$ (asymptotic BL scale: $\epsilon_0 = 0.0714$ at $\Lambda/m_\rho = 1.7$, $0.0300$ at $\Lambda/m_\rho = 2.412$).

### 4. Quantitative Summary Tables

#### Table 1: 5-Loop Large-$N$ pQCD + OPE Matching Envelope ($\Lambda_{\overline{\mathrm{MS}}}/m_\rho = 0.297 \pm 0.019$)

| $\Lambda/m_\rho$ | $\bar\lambda(\Lambda)$ | `2606` 2L | FOPT 4L | FOPT 5L | CIPT 5L | Full Envelope $[K_{\min}, K_{\max}]$ | $\delta K_{G^2}$ | $K_{+1}^{\rm UV}$ (5L) | $\epsilon_0^{\rm BL}(\chi_F=1)$ |
|---:|---:|---:|---:|---:|---:|:---:|---:|---:|---:|
| 1.200 | 0.2866 | 1.1475 | 1.1817 | 1.1955 | 1.1641 | $[1.1484,\, 1.2475]$ | 0.00399 | 1.0823 | 0.1771 |
| 1.400 | 0.2590 | 1.1328 | 1.1557 | 1.1649 | 1.1456 | $[1.1338,\, 1.1930]$ | 0.00176 | 1.0786 | 0.1176 |
| 1.700 | 0.2318 | 1.1179 | 1.1323 | 1.1382 | 1.1271 | $[1.1183,\, 1.1536]$ | 0.00065 | 1.0735 | 0.0714 |
| 2.000 | 0.2136 | 1.1078 | 1.1177 | 1.1219 | 1.1147 | $[1.1075,\, 1.1322]$ | 0.00029 | 1.0695 | 0.0475 |
| 2.412 | 0.1961 | 1.0981 | 1.1045 | 1.1075 | 1.1029 | $[1.0972,\, 1.1146]$ | 0.00011 | 1.0652 | 0.0300 |
| 3.000 | 0.1794 | 1.0888 | 1.0926 | 1.0947 | 1.0919 | $[1.0873,\, 1.0996]$ | 0.00004 | 1.0608 | 0.0177 |
| 4.000 | 0.1616 | 1.0790 | 1.0806 | 1.0820 | 1.0804 | $[1.0770,\, 1.0853]$ | 0.00001 | 1.0557 | 0.0090 |
| 6.000 | 0.1421 | 1.0683 | 1.0683 | 1.0692 | 1.0684 | $[1.0660,\, 1.0712]$ | 0.00000 | 1.0498 | 0.0035 |
| 10.000 | 0.1236 | 1.0583 | 1.0574 | 1.0579 | 1.0576 | $[1.0560,\, 1.0593]$ | 0.00000 | 1.0439 | 0.0011 |

#### Table 2: Lower Bound $\Lambda_{\min}/m_\rho$ from $f_\pi/(m_\rho\sqrt{N})$ Across Loop Orders & TEK Lattice Inputs ($n_{\max}=9$)

| Configuration & $f_\pi/(m_\rho\sqrt{N})$ Input | 1-loop | `2606` 2L | 5L FOPT | 5L CIPT | Full $1\sigma$ Band |
|---|---:|---:|---:|---:|:---:|
| Config A (`2606` baseline), Wilson direct $0.0713(34)$ | $1.239$ | $1.157$ | $1.129$ | $1.148$ | $[1.004,\, 1.213]$ |
| Config A (`2606` baseline), Wilson BC+GMOR $0.07078(267)$ | $1.230$ | $1.148$ | $1.120$ | $1.139$ | $[1.010,\, 1.192]$ |
| Config A (`2606` baseline), Overlap TEK `2611.40971` $0.0774(70)$ | $1.342$ | $1.258$ | $1.234$ | $1.249$ | $[1.067,\, 1.372]$ |
| Config B ($1\sigma$ TEK box: $\Delta_2\in[0.394,0.478], m_{a_0}\ge 1.137$) | $1.237$ | — | $1.145$ | $1.160$ | $[1.068,\, 1.205]$ |
| Config B (central TEK: $\Delta_2=0.436, m_{a_0}=1.195$) | $1.247$ | — | $1.155$ | $1.170$ | $[1.080,\, 1.215]$ |
| Config C ($1\sigma$ TEK box + $m_{\rho^*}\ge 2.268$) | $1.295$ | — | **$1.182$** | **$1.200$** | **$[1.090,\, 1.256]$** |
| Config C (central TEK + $m_{\rho^*}=2.412$) | $1.307$ | — | **$1.195$** | **$1.212$** | **$[1.105,\, 1.269]$** |

#### Table 3: Two-Sided Bounds on $b_1 m_\rho^2$ (Model 1 SVZ, $n_{\max}=9$) and Upper Bound on $|b_1 m_\rho^2|$ (Model 2, $F(s)$-UV-Free) (Wilson BC+GMOR $f_\pi/(m_\rho\sqrt{N})=0.07078(267)$)

| $\Lambda/m_\rho$ | Config A (FOPT5 / Full $1\sigma$) | Config B $1\sigma$ box (FOPT5 / Full $1\sigma$) | Config C $1\sigma$ box (FOPT5 / $+\mathrm{BL}\,\chi_F\!=\!1$) | Model 2 Config A ($M_7$ cert / $M_3$ cert, all $n_{\max}\ge n_0$) | Model 2 Config B $1\sigma$ box ($n_{\max}=9$: 5L / Full $1\sigma$) | Model 2 Config C central ($n_{\max}=9$, 5L) |
|---:|:---:|:---:|:---:|:---:|:---:|---:|
| 1.240 | $[0.633, 1.016]$ / $[0.622, 1.028]$ | $[0.634, 1.008]$ / $[0.624, 1.019]$ | $[1.000, 1.000]$ / $[0.732, 1.211]$ | $1.3267^\dagger$ / $1.3320^\dagger$ | $1.3057^\dagger$ / $1.3788^\dagger$ | $1.2853^\dagger$ |
| 1.400 | $[0.453, 1.055]$ / $[0.438, 1.071]$ | $[0.454, 1.042]$ / $[0.438, 1.058]$ | $[1.000, 1.000]$ / $[0.822, 1.178]$ | $1.3993$ / $1.4060$ | $1.3732$ / $1.4414$ | $1.3623$ |
| 1.700 | $[0.184, 1.155]$ / $[0.162, 1.178]$ | $[0.189, 1.139]$ / $[0.166, 1.161]$ | $[1.000, 1.000]$ / $[0.904, 1.096]$ | $1.5703$ / $1.5789$ | $1.5303$ / $1.6000$ | $1.5166$ |
| 2.000 | $[-0.036, 1.274]$ / $[-0.065, 1.303]$ | $[-0.025, 1.256]$ / $[-0.055, 1.285]$ | $[1.000, 1.000]$ / $[0.941, 1.059]$ | $1.7783$ / $1.7887$ | $1.7194$ / $1.7945$ | $1.7035$ |
| 2.268 | $[-0.211, 1.388]$ / $[-0.245, 1.422]$ | $[-0.196, 1.370]$ / $[-0.230, 1.405]$ | $[-0.196, 1.370]$ / $[-0.259, 1.431]$ | — | — | — |
| 2.412 | $[-0.299, 1.450]$ / $[-0.337, 1.488]$ | $[-0.282, 1.433]$ / $[-0.320, 1.471]$ | $[-0.282, 1.433]$ / $[-0.343, 1.493]$ | $2.0908$ / $2.1034$ | $2.0091$ / $2.0943$ | $1.9905$ |
| 3.000 | $[-0.633, 1.712]$ / $[-0.682, 1.761]$ | $[-0.610, 1.697]$ / $[-0.659, 1.746]$ | $[-0.610, 1.697]$ / $[-0.671, 1.758]$ | $2.5589$ / $2.5746$ | $2.4501$ / $2.5518$ | $2.4273$ |
| 6.000 | $[-2.091, 3.065]$ / $[-2.195, 3.168]$ | $[-2.032, 3.031]$ / $[-2.134, 3.134]$ | $[-2.032, 3.031]$ / $[-2.136, 3.136]$ | — | — | — |

*(Note: $\dagger$ Model 2 first row is evaluated at $\Lambda/m_\rho = 1.200$; multiply all $b_1 m_\rho^2$ values by $6$ for $\langle r_\pi^2\rangle m_\rho^2$. Model 2 `Config A` column reports the rigorously dual-certified bounds valid for all $n_{\max} \ge 7$ using $M_7 = \frac{194169}{250000}$ and for all $n_{\max} \ge 3$ using $M_3 = \frac{81}{103}$; Model 2 `Config B` and `Config C` are numerical primal–dual LP bounds at finite $n_{\max} = 9$. For `Config C` central $m_{\rho^*}=2.412$, the VMD collapse persists up to $\Lambda = 2.412\,m_\rho$ before jumping to $[-0.270, 1.425]$ at $\Lambda = 2.412\,m_\rho$ and $[-0.366, 1.499]$ at $\Lambda = 2.580\,m_\rho$.)*

---

## Verification

All analytical identities, 5-loop pQCD/OPE integrals, exact rational Theorem 3 dual certificates ($n_0 = 3, 5, 7$ in pure `fractions.Fraction` arithmetic), primal–dual LP bounds ($n_{\max} \in \{3, 4, 5, 6, 7, 8, 9\}$), continuous-spectrum cutting-plane dual certificates ($n_{\max} = 7$), crossing scales, benchmark conversions, and multi-$N_c$ fits of DeGrand (`arXiv:2412.14143`) are independently verified offline by `verify.py` (Python 3 standard library + `numpy` + `scipy` only, zero network calls, single-threaded BLAS, process pool capped at $\le 16$ workers).

Key verification checks confirmed with exit code `0`:
1. **CHECK 1 (Exact Null-Constraint Algebra & LP Encoding Invariance):** Verifies $4 - J(J+1) - Y_{2,1}(J) = 4\,\mathbf{1}_{J\text{ even}}$ for $J = 0\ldots 60$, row identity ($4.55\times 10^{-13}$), LP invariance between raw and even-spin $\Delta_2$ encodings ($6.36\times 10^{-14}$), and $H_{\mathrm{su}} = 0.77667406$, $\tilde b_{\mathrm{su}} = 1.24633387$.
2. **CHECK 2 (5-Loop pQCD, LO OPE Vanishing & Table 1):** Verifies LO OPE contour vanishing ($d=2,3,4,5$, $<10^{-14}$), 5-loop Adler/$\beta$ coefficients against `arXiv:1001.3606` (`ABC.res`) and `arXiv:1701.01404` (`betafcts.h`), $\Lambda_{\overline{\mathrm{MS}}}/m_\rho = 0.2970 \pm 0.0185$, and every entry of Table 1.
3. **CHECK 3 (Theorem 3 Exact Rational All-$J$, All-$u$ Dual Certificates & Finite-$n_{\max}$ Progression):** Verifies in pure exact `fractions.Fraction` arithmetic (zero floating-point trust, $0.18\,\mathrm{s}$ total): (a) the closed-form $n_0=3$ integer dual certificate ($M_3 = \frac{81}{103}$) and exact matching primal; (b) the $n_0=5$ exact Sturm ($J=0\dots 9$) + Bernstein-in-$1/q$ (all $J \ge 10$) certificate ($M_5 = \frac{38837}{50000}$); (c) the $n_0=7$ exact Sturm ($J=0\dots 15$) + Bernstein-in-$1/q$ (all $J \ge 16$) certificate ($M_7 = \frac{194169}{250000}$); and (d) the finite-$n_{\max}$ progression of $H_0(1; n_{\max})$ and $H_{\mathrm{tail}}^{(A)}$ across $n_{\max} = 3\dots 9$.
4. **CHECK 4 (`arXiv:2606.19420` Baseline, Theorem 1 & Table 2):** Verifies $n_{\max} \in \{7,8,9\}$ monotonic convergence (with exact rational certification at $\Lambda = 1.0$), Theorem 1 against numerical zero-NC LP, 1-loop/overlap TEK $b_1$ checks, and all 7 rows of Table 2.
5. **CHECK 5 (Model 1 Two-Sided $b_1 m_\rho^2$ Bounds, Theorem 2 & Table 3 Model 1):** Verifies all `Config A`, `Config B`, and `Config C` rows of Table 3, exact VMD collapse below $m_{\rho^*}$, and `Config B == Config C` above $m_{\rho^*}$ (max diff $7.75\times 10^{-5}$).
6. **CHECK 6 (Model 2 Certified `Config A` & Finite-$n_{\max}$ TEK Bounds, Table 3 Model 2):** Verifies Model 2 `Config A` ($M_3, M_5, M_7$, $H_{\mathrm{su}}$ ref, and $n_{\max}=9$ LP), `Config B` and `Config C` at $n_{\max}=9$, and monotonic $n_{\max} \in \{3,5,7,9\}$ convergence of Model 2 `Config B`.
7. **CHECK 7 (Continuous-Spectrum Dual Certificates at $n_{\max}=7$):** Certifies dual violations $\le 1.8\times 10^{-8}$ over $J \in [0, 60]$, continuous $u \in [0, 1]$, and $J \to \infty$ $\tau \ge 0$ for Model 1 and Model 2 (`Config A`, `B`, `C`).
8. **CHECK 8 (Benchmarks, Crossing Scales & DeGrand Fits):** Verifies PDG, GTB (`arXiv:2611.16824`), all crossing scales $\Lambda_{\mathrm{cross}}/m_\rho$, and DeGrand (`arXiv:2412.14143`) Tables I–IV monopole fits (both continuum and lattice $E(p)$ dispersion).

**Verbatim output of `python3 -B -W error verify.py` (exit code `0`, runtime `23.77 s`):**

```text
====================================================================================
PC-004376 STANDALONE VERIFICATION SUITE (workers=16, BLAS=1)
====================================================================================

[CHECK 1] Exact null-constraint algebra & analytic constants
  PASS: 4 - J(J+1) - Y(2,1,J) = 4*1_{J even} verified for J=0..60;
        row_ident_err = 4.55e-13, LP Delta2 diff = 6.36e-14, su-pole = 1.24633387, H_su = 0.77667406

[CHECK 2] 5-loop large-N pQCD Adler/beta coefficients, LO OPE vanishing & Table 1
   Lam/M | bar_lam | 2606_2L |   FOPT4 |   FOPT5 |   CIPT5 |    [K_min, K_max] |   dK_G2 |  K+1^UV | eps0_BL
   1.200 |  0.2866 |  1.1475 |  1.1817 |  1.1955 |  1.1641 | [1.1484, 1.2475] | 0.00399 |  1.0823 |  0.1771
   1.400 |  0.2590 |  1.1328 |  1.1557 |  1.1649 |  1.1456 | [1.1338, 1.1930] | 0.00176 |  1.0786 |  0.1176
   1.700 |  0.2318 |  1.1179 |  1.1323 |  1.1382 |  1.1271 | [1.1183, 1.1536] | 0.00065 |  1.0735 |  0.0714
   2.000 |  0.2136 |  1.1078 |  1.1177 |  1.1219 |  1.1147 | [1.1075, 1.1322] | 0.00029 |  1.0695 |  0.0475
   2.412 |  0.1961 |  1.0981 |  1.1045 |  1.1075 |  1.1029 | [1.0972, 1.1146] | 0.00011 |  1.0652 |  0.0300
   3.000 |  0.1794 |  1.0888 |  1.0926 |  1.0947 |  1.0919 | [1.0873, 1.0996] | 0.00004 |  1.0608 |  0.0177
   4.000 |  0.1616 |  1.0790 |  1.0806 |  1.0820 |  1.0804 | [1.0770, 1.0853] | 0.00001 |  1.0557 |  0.0090
   6.000 |  0.1421 |  1.0683 |  1.0683 |  1.0692 |  1.0684 | [1.0660, 1.0712] | 0.00000 |  1.0498 |  0.0035
  10.000 |  0.1236 |  1.0583 |  1.0574 |  1.0579 |  1.0576 | [1.0560, 1.0593] | 0.00000 |  1.0439 |  0.0011
  PASS: LO OPE vanishing (<1e-14), 5L Adler/beta verified; LMS/m_rho = 0.2970 +/- 0.0185 (Butti upd: 0.2963 +/- 0.0089)

[CHECK 3] Theorem 3 (Model 2): EXACT rational all-J, all-u dual certificates (n_0=3, 5, 7)
  PASS [n_0=3]: Exact pen-and-paper integer certificate & matching primal proved H_tail(n=3) = max(81/103, 1/t) identically!
                M_3 = 81/103 = 0.7864077670 (excess over H_su = +9.734e-03, sqrt_ratio = 1.00624676)
  PASS [n_0=5]: Exact Q[u,tau] Sturm (J=0..9) + Bernstein-in-1/q (all J>=10) certificate verified!
                M_5 = 38837/50000 = 0.7767400000 (excess over H_su = +6.594e-05, sqrt_ratio = 1.00004245)
  PASS [n_0=7]: Exact Q[u,tau] Sturm (J=0..15) + Bernstein-in-1/q (all J>=16) certificate verified in 0.18s!
                M_7 = 194169/250000 = 0.7766760000 (excess over H_su = +1.940e-06, sqrt_ratio = 1.000001249)
  Finite-n_max progression of H_0(1; n_max) and H_tail^{(A)}(t; S0=1.7^2; n_max):
    n_max=3: H_0(1)=0.7864072452 (excess over H_su=+9.733e-03) | max|H_tail - max(H_0,1/t)|=8.43e-06
    n_max=4: H_0(1)=0.7803015806 (excess over H_su=+3.628e-03) | max|H_tail - max(H_0,1/t)|=1.04e-04
    n_max=5: H_0(1)=0.7767359146 (excess over H_su=+6.185e-05) | max|H_tail - max(H_0,1/t)|=3.33e-16
    n_max=6: H_0(1)=0.7766951768 (excess over H_su=+2.112e-05) | max|H_tail - max(H_0,1/t)|=8.88e-16
    n_max=7: H_0(1)=0.7766749485 (excess over H_su=+8.887e-07) | max|H_tail - max(H_0,1/t)|=1.11e-16
    n_max=8: H_0(1)=0.7766743373 (excess over H_su=+2.775e-07) | max|H_tail - max(H_0,1/t)|=4.19e-14
    n_max=9: H_0(1)=0.7766740726 (excess over H_su=+1.281e-08) | max|H_tail - max(H_0,1/t)|=7.48e-14

[CHECK 4] arXiv:2606.19420 baseline, n_max={7,8,9} convergence, Theorem 1 & Table 2
  Lam=1.000: b0_max n=7 [1.246335, 1.246335] (exact-Q) | n=8 1.246334 | n=9 1.246334 (LPgap=1.3e-15)
  Lam=1.240: b0_max n=7 [1.254234, 1.254234] (viol=6.3e-11) | n=8 1.252942 | n=9 1.252331 (LPgap=6.7e-16)
  Lam=1.700: b0_max n=7 [1.275097, 1.275097] (viol=6.6e-12) | n=8 1.271872 | n=9 1.269446 (LPgap=8.0e-15)
  Lam=2.412: b0_max n=7 [1.307982, 1.307987] (viol=6.5e-06) | n=8 1.304254 | n=9 1.299025 (LPgap=3.3e-16)
  Lam=3.000: b0_max n=7 [1.330330, 1.330330] (viol=6.3e-12) | n=8 1.326565 | n=9 1.321094 (LPgap=3.3e-16)
  Lam=6.000: b0_max n=7 [1.384495, 1.384497] (viol=2.7e-06) | n=8 1.382505 | n=9 1.379108 (LPgap=3.3e-16)
  Theorem 1 (no-NC at Lam=1.7, 1L): analytic=[0.1664, 1.1796] vs LP=[0.1664, 1.1796]
  1-loop baseline (fpi=0.0713): Lam=1.24 -> [0.652, 0.994], Lam=1.70 -> [0.219, 1.122], Lam=2.00 -> b1_min=0.0054 (>0)
  1-loop BC+GMOR (0.07078) at Lam=1.70: [0.215, 1.125] | Overlap TEK 5L FOPT at Lam=1.70: [0.226, 1.114]
  Table 2 (Lambda_min / m_rho, n_max=9):
  Configuration                            |     1L | 2606 2L | 5L FOPT | 5L CIPT |  Full 1sig Band
  Config A, Wilson direct 0.0713(34)       |  1.239 |   1.157 |   1.129 |   1.148 | [1.004, 1.213]
  Config A, Wilson BC+GMOR 0.07078(267)    |  1.230 |   1.148 |   1.120 |   1.139 | [1.010, 1.192]
  Config A, Overlap TEK 0.0774(70)         |  1.342 |   1.258 |   1.234 |   1.249 | [1.067, 1.372]
  Config B (1sig TEK box)                  |  1.237 |     --- |   1.145 |   1.160 | [1.068, 1.205]
  Config B (central TEK)                   |  1.247 |     --- |   1.155 |   1.170 | [1.080, 1.215]
  Config C (1sig TEK box, rho*>=2.268)     |  1.295 |     --- |   1.182 |   1.200 | [1.090, 1.256]
  Config C (central TEK, rho*=2.412)       |  1.307 |     --- |   1.195 |   1.212 | [1.105, 1.269]
  PASS: 2606 repro 1L=1.239 +/- 0.057 (pub 1.24 +/- 0.06), 2L=1.157 (897 MeV, pub ~900 MeV)

[CHECK 5] Two-sided b1 m_rho^2 bounds across Config A, B, C (n_max=9, Table 3 Model 1)
  --- Config A (2606 baseline) ---
    Lam=1.240: FOPT5=[ 0.633,  1.016] | CIPT5=[ 0.636,  1.014] | 1sig=[ 0.622,  1.028] | +BL=[ 0.383,  1.263]
    Lam=1.400: FOPT5=[ 0.453,  1.055] | CIPT5=[ 0.456,  1.052] | 1sig=[ 0.438,  1.071] | +BL=[ 0.289,  1.219]
    Lam=1.700: FOPT5=[ 0.184,  1.155] | CIPT5=[ 0.187,  1.153] | 1sig=[ 0.162,  1.178] | +BL=[ 0.089,  1.250]
    Lam=2.000: FOPT5=[-0.036,  1.274] | CIPT5=[-0.034,  1.272] | 1sig=[-0.065,  1.303] | +BL=[-0.107,  1.344]
    Lam=2.268: FOPT5=[-0.211,  1.388] | CIPT5=[-0.209,  1.386] | 1sig=[-0.245,  1.422] | +BL=[-0.273,  1.449]
    Lam=2.412: FOPT5=[-0.299,  1.450] | CIPT5=[-0.298,  1.449] | 1sig=[-0.337,  1.488] | +BL=[-0.359,  1.510]
    Lam=3.000: FOPT5=[-0.633,  1.712] | CIPT5=[-0.632,  1.711] | 1sig=[-0.682,  1.761] | +BL=[-0.694,  1.773]
    Lam=6.000: FOPT5=[-2.091,  3.065] | CIPT5=[-2.091,  3.064] | 1sig=[-2.195,  3.168] | +BL=[-2.197,  3.170]
  --- Config B (TEK 1sig box) ---
    Lam=1.240: FOPT5=[ 0.634,  1.008] | CIPT5=[ 0.637,  1.006] | 1sig=[ 0.624,  1.019] | +BL=[ 0.385,  1.211]
    Lam=1.400: FOPT5=[ 0.454,  1.042] | CIPT5=[ 0.456,  1.040] | 1sig=[ 0.438,  1.058] | +BL=[ 0.290,  1.205]
    Lam=1.700: FOPT5=[ 0.189,  1.139] | CIPT5=[ 0.192,  1.136] | 1sig=[ 0.166,  1.161] | +BL=[ 0.093,  1.232]
    Lam=2.000: FOPT5=[-0.025,  1.256] | CIPT5=[-0.023,  1.254] | 1sig=[-0.055,  1.285] | +BL=[-0.097,  1.325]
    Lam=2.268: FOPT5=[-0.196,  1.370] | CIPT5=[-0.194,  1.368] | 1sig=[-0.230,  1.405] | +BL=[-0.259,  1.431]
    Lam=2.412: FOPT5=[-0.282,  1.433] | CIPT5=[-0.280,  1.431] | 1sig=[-0.320,  1.471] | +BL=[-0.343,  1.493]
    Lam=3.000: FOPT5=[-0.610,  1.697] | CIPT5=[-0.608,  1.696] | 1sig=[-0.659,  1.746] | +BL=[-0.671,  1.758]
    Lam=6.000: FOPT5=[-2.032,  3.031] | CIPT5=[-2.032,  3.030] | 1sig=[-2.134,  3.134] | +BL=[-2.136,  3.136]
  --- Config C (TEK 1sig box, rho*>=2.268) ---
    Lam=1.240: FOPT5=[ 1.000,  1.000] | CIPT5=[ 1.000,  1.000] | 1sig=[ 1.000,  1.000] | +BL=[ 0.732,  1.211]
    Lam=1.400: FOPT5=[ 1.000,  1.000] | CIPT5=[ 1.000,  1.000] | 1sig=[ 1.000,  1.000] | +BL=[ 0.822,  1.178]
    Lam=1.700: FOPT5=[ 1.000,  1.000] | CIPT5=[ 1.000,  1.000] | 1sig=[ 1.000,  1.000] | +BL=[ 0.904,  1.096]
    Lam=2.000: FOPT5=[ 1.000,  1.000] | CIPT5=[ 1.000,  1.000] | 1sig=[ 1.000,  1.000] | +BL=[ 0.941,  1.059]
    Lam=2.268: FOPT5=[-0.196,  1.370] | CIPT5=[-0.194,  1.368] | 1sig=[-0.230,  1.405] | +BL=[-0.259,  1.431]
    Lam=2.412: FOPT5=[-0.282,  1.433] | CIPT5=[-0.280,  1.431] | 1sig=[-0.320,  1.471] | +BL=[-0.343,  1.493]
    Lam=3.000: FOPT5=[-0.610,  1.697] | CIPT5=[-0.608,  1.696] | 1sig=[-0.659,  1.746] | +BL=[-0.671,  1.758]
    Lam=6.000: FOPT5=[-2.032,  3.031] | CIPT5=[-2.032,  3.030] | 1sig=[-2.134,  3.134] | +BL=[-2.136,  3.136]
  --- Config C (TEK central, rho*=2.412) ---
    Lam=2.412: FOPT5=[-0.270,  1.425] | CIPT5=[-0.268,  1.423] | 1sig=[-0.307,  1.462] | +BL=[-0.331,  1.484]
    Lam=2.580: FOPT5=[-0.366,  1.499] | CIPT5=[-0.365,  1.498] | 1sig=[-0.407,  1.540] | +BL=[-0.425,  1.557]
  PASS: Theorem 2 verified (exact VMD collapse below m_rho*, max |Config B - Config C| above m_rho* = 7.75e-05)

[CHECK 6] Model 2 (F(s)-UV-truncation-free) certified Config A & finite-n_max TEK bounds (Table 3 Model 2)
   Lam/M | A(M3=81/103) | A(M5 cert) | A(M7 cert) | A(H_su ref) | A(LP n=9) | B(1sig box) | B(full 1s) |  C(cent)
   1.200 |       1.3320 |     1.3267 |     1.3267 |      1.3267 |    1.3267 |      1.3057 |     1.3788 |   1.2853
   1.400 |       1.4060 |     1.3994 |     1.3993 |      1.3993 |    1.3993 |      1.3732 |     1.4414 |   1.3623
   1.700 |       1.5789 |     1.5704 |     1.5703 |      1.5703 |    1.5704 |      1.5303 |     1.6000 |   1.5166
   2.000 |       1.7887 |     1.7784 |     1.7783 |      1.7783 |    1.7784 |      1.7194 |     1.7945 |   1.7035
   2.412 |       2.1034 |     2.0909 |     2.0908 |      2.0908 |    2.0908 |      2.0091 |     2.0943 |   1.9905
   3.000 |       2.5746 |     2.5590 |     2.5589 |      2.5588 |    2.5589 |      2.4501 |     2.5518 |   2.4273
  Model 2 Config B (1sig box, Lam=1.7) n_max convergence: n=3: 1.5559 (t*=1.32), n=5: 1.5351 (t*=1.47), n=7: 1.5314 (t*=1.55), n=9: 1.5303 (t*=1.60)

[CHECK 7] Continuous-spectrum dual certificates over J=0..60, u in [0,1], J->inf tau (n_max=7)
  [Model 1] Config A                 Lam=1.70: b1 in [0.182278, 1.155983] (up_viol=2.1e-12, lo_viol=1.8e-08, it=9/7)
  [Model 1] Config B (TEK box)       Lam=1.70: b1 in [0.187223, 1.140675] (up_viol=2.0e-13, lo_viol=2.0e-11, it=7/6)
  [Model 1] Config B (TEK box)       Lam=3.00: b1 in [-0.617947, 1.697933] (up_viol=2.1e-13, lo_viol=2.5e-11, it=9/9)
  [Model 1] Config C (TEK central)   Lam=3.00: b1 in [-0.603104, 1.687843] (up_viol=1.3e-12, lo_viol=5.1e-12, it=9/7)
  [Model 2] Config B (TEK box)       Lam=1.70: |b1 m_rho^2| <= 1.531472 (viol=4.6e-12, it=8, t*=1.57)
  [Model 2] Config C (TEK 1sig)      Lam=3.00: |b1 m_rho^2| <= 2.459932 (viol=1.7e-14, it=7, t*=1.68)

[CHECK 8] Benchmarks, crossing scales Lambda_cross/m_rho & DeGrand (arXiv:2412.14143) fits
  Benchmarks: VMD=1.000 | PDG(N=3)=1.1172+/-0.0137 | GTB(ell6+TEK)=1.275+/-0.167 | GTB(ell6+GTB_fpi)=1.124+/-0.285 | GTB(direct)=1.232+/-0.224
  Crossing Lam_cross/m_rho [PDG (1.1172)         ]: A(1L)=1.687, A(5L)=1.594, A(1sig)=1.539, B(5L)=1.640
  Crossing Lam_cross/m_rho [GTB ell6+TEK (1.2746)]: A(1L)=2.105, A(5L)=2.001, A(1sig)=1.934, B(5L)=2.044
  Crossing Lam_cross/m_rho [GTB direct (1.2318)  ]: A(1L)=1.997, A(5L)=1.896, A(1sig)=1.832, B(5L)=1.940
  DeGrand N_c=3 (m_pi/m_V=0.618): b1*m_V^2 = 1.040 +/- 0.091 (chi2/7 = 6.83)
  DeGrand N_c=4 (m_pi/m_V=0.645): b1*m_V^2 = 1.404 +/- 0.076 (chi2/7 = 11.04)
  DeGrand N_c=5 (m_pi/m_V=0.605): b1*m_V^2 = 0.951 +/- 0.048 (chi2/7 = 15.96)
  DeGrand const fit (continuum E): b1*m_V^2 = 1.073 +/- 0.037 (PDG-scaled +/- 0.132, chi2/2=25.68)
  DeGrand const fit (lattice E):   b1*m_V^2 = 1.099 +/- 0.038 (PDG-scaled +/- 0.135, chi2/2=25.73)

====================================================================================
ALL 8 VERIFICATION CHECKS PASSED (exit 0) in 23.77 s
====================================================================================
```

---

## Sources

All 12 sources below were downloaded directly from arXiv and verified from their LaTeX/data source distributions (the experimental $N_c=3$ PDG value $\langle r_\pi^2\rangle m_\rho^2 = 6.703 \pm 0.082$ is quoted from `arXiv:2606.19420` Eq. (4.22)):

1. J. Albert, D. Kosva, and L. Rastelli, *"Bootstrapping Pion Form Factors at Large $N$"*, June 2026, `arXiv:2606.19420`, <https://arxiv.org/abs/2606.19420>.
2. R. Cordoba, Y. He, M. Kruczenski, D. Ping, J. Mohanty, and E. Alegria, *"Gauge Theory Bootstrap with varying $N_c$"*, November 2026, `arXiv:2611.16824`, <https://arxiv.org/abs/2611.16824>.
3. C. Bonanno, M. García Pérez, A. González-Arroyo, K.-I. Ishikawa, M. Okawa, and F. Romero-López, *"Large-$N$ $\pi^+\pi^+$ scattering from twisted Eguchi–Kawai reduction"*, October 2026, `arXiv:2610.35176`, <https://arxiv.org/abs/2610.35176>.
4. C. Bonanno, M. García Pérez, A. González-Arroyo, K.-I. Ishikawa, and M. Okawa, *"Non-perturbative determination of meson masses and low-energy constants in large-$N$ QCD"*, August 2025, `arXiv:2508.05446`, <https://arxiv.org/abs/2508.05446>.
5. C. Bonanno, J. L. Dasilva Golán, M. García Pérez, and A. Giorgieri, *"The large-$N$ Yang–Mills $\Lambda$-parameter from step scaling"*, July 2026, `arXiv:2607.07176`, <https://arxiv.org/abs/2607.07176>.
6. C. Bonanno, M. García Pérez, A. González-Arroyo, K.-I. Ishikawa, M. Okawa, and D. Panfalone, *"Large-$N$ chiral dynamics from twisted volume reduction with chiral quarks"*, November 2026, `arXiv:2611.40971`, <https://arxiv.org/abs/2611.40971>.
7. T. DeGrand, *"Comparison of a pseudoscalar meson form factor in QCD with 3, 4, and 5 colors"*, December 2024, `arXiv:2412.14143`, <https://arxiv.org/abs/2412.14143>.
8. P. Butti and A. González-Arroyo, *"Testing (asymptotic) scaling in Yang–Mills theories in the large-$N_c$ limit"*, November 2023, `arXiv:2311.18696`, <https://arxiv.org/abs/2311.18696>.
9. J. Albert and L. Rastelli, *"Bootstrapping Pions at Large $N$"*, JHEP 08 (2022) 151, DOI: `10.1007/JHEP08(2022)151`, `arXiv:2203.11950`, <https://arxiv.org/abs/2203.11950>.
10. P. A. Baikov, K. G. Chetyrkin, and J. H. Kühn, *"Adler Function, Bjorken Sum Rule, and the Crewther Relation to Order $\alpha_s^4$ in a General Gauge Theory"*, Phys. Rev. Lett. 104, 132004 (2010), DOI: `10.1103/PhysRevLett.104.132004`, `arXiv:1001.3606`, <https://arxiv.org/abs/1001.3606>.
11. F. Herzog, B. Ruijl, T. Ueda, J. A. M. Vermaseren, and A. Vogt, *"The five-loop beta function of Yang–Mills theory with fermions"*, JHEP 02 (2017) 090, DOI: `10.1007/JHEP02(2017)090`, `arXiv:1701.01404`, <https://arxiv.org/abs/1701.01404>.
12. T. van Ritbergen, J. A. M. Vermaseren, and S. A. Larin, *"The four-loop $\beta$-function in Quantum Chromodynamics"*, Phys. Lett. B 400 (1997) 379, DOI: `10.1016/S0370-2693(97)00370-5`, `hep-ph/9701390`, <https://arxiv.org/abs/hep-ph/9701390>.

---

## Comparison with known results

| Benchmark / Source | Value of $b_1 m_\rho^2$ ($\langle r_\pi^2\rangle m_\rho^2$) | Scope / Caveats | Crossing Scale $\Lambda_{\rm cross}/m_\rho$ (`Config A` 1L $\to$ 5L FOPT / Full $1\sigma$) | Compatibility with TEK-Sharpened Bootstrap (`Config B` / `Config C` / Model 2) |
|---|---|---|---|---|
| **Leading RChT / VMD** | $1.000$ ($6.000$) | Single-$\rho$ dominance ($F(s) = m_\rho^2/(m_\rho^2-s)$) | $\Lambda_{\min}/m_\rho$: $1.230 \to 1.120$ ($1.010$) | Compatible for **all** feasible $\Lambda \ge \Lambda_{\min}$ across Config A, B, C, and Model 2; uniquely selected at $\Lambda < m_{\rho^*}$ in Config C ($\epsilon_0=\epsilon_1=0$). |
| **PDG 2024 ($N_c = 3$, via `2606.19420`)** | $1.117 \pm 0.014$ ($6.703 \pm 0.082$) | Real-world $N_c = 3$, finite $m_\pi = 140\,\mathrm{MeV}$ (includes $1/N_c$ pion loops) | $1.687^\star \to 1.594$ ($1.539$) | `Config B` (5L): $\Lambda_{\rm cross} = 1.640\,m_\rho$. `Config C` ($\epsilon=0$): requires $\Lambda \ge m_{\rho^*} = 2.27\text{--}2.41\,m_\rho$ (or $\chi_F > 1$ BL UV tail below $m_{\rho^*}$). Fully allowed in Model 2 for all $\Lambda \ge 1.2\,m_\rho$. |
| **GTB `arXiv:2611.16824`** ($\bar\ell_{6,\infty} = 6.05(65)$ + TEK $f_\pi$) | $1.275 \pm 0.167$ ($7.65 \pm 1.00$) | Non-lattice primal bootstrap at fixed $m_\pi = 140\,\mathrm{MeV}$, $N_c = 3\text{--}12 \to \infty$, $\sqrt{s_0} = 2\,\mathrm{GeV}$ | $2.105^\star \to 2.001$ ($1.934$) | `Config B` (5L): $\Lambda_{\rm cross} = 2.044\,m_\rho$. `Config C`: requires $\Lambda \ge m_{\rho^*} = 2.27\text{--}2.41\,m_\rho$; **fully consistent** at GTB's own scale $\sqrt{s_0}=2\,\mathrm{GeV} \approx 2.58\,m_\rho$ (where central Config C allows $[-0.366, 1.499]$). Model 2 allows $\lvert b_1 m_\rho^2\rvert \le 1.306$ (`Config B`) / $1.327$ (`Config A`, $M_7$) even at $\Lambda=1.2\,m_\rho$. |
| **GTB `arXiv:2611.16824`** (direct $\langle r^2\rangle_{P1} m_\rho^2/6$; or $\bar\ell_{6,\infty}$+GTB $f_\pi$) | $1.232 \pm 0.224$ ($7.39 \pm 1.34$); $1.124 \pm 0.285$ ($6.74 \pm 1.71$) | Same finite-$m_\pi = 140\,\mathrm{MeV}$ GTB systematics ($\chi^I_\ell$ multipliers) | $1.997^\star \to 1.896$ ($1.832$) | `Config B` (5L): $\Lambda_{\rm cross} = 1.940\,m_\rho$. Fully consistent with Config C at $\Lambda \ge m_{\rho^*}$ and with Model 2 at all $\Lambda$. |
| **DeGrand `arXiv:2412.14143`** (our new monopole fits, $N_c=3,4,5$) | $1.040(91)$, $1.404(76)$, $0.951(48)$; const $1.073 \pm 0.132_{\rm PDG}$ | **Only** $N_c>3$ lattice $F(q^2)$; single $a\approx 0.1\,\mathrm{fm}$, heavy $m_\pi/m_V \approx 0.62$ — **no** chiral/continuum limit | — (not chiral limit) | Qualitatively $O(1)$ and $N_c$-stable near VMD at heavy $m_\pi$; $2.2\sigma$ $J_0$/$J_x$ tension at $N_c=4$ ($\chi^2/2=25.68$) highlights need for continuum+chiral TEK 3-pt ensembles. |

*($^\star$`Config A` 1-loop column uses `2606.19420`'s direct Wilson $f_\pi/(m_\rho\sqrt{N})=0.0713$, reproducing their $\Lambda_{\rm cross}\approx 1.7\,m_\rho$ for PDG; 5-loop and TEK columns use Wilson BC+GMOR $0.07078(267)$.)*

**Comparison with `arXiv:2606.19420` (Albert, Kosva, Rastelli, June 2026):**
- We reproduce every published SVZ benchmark of `arXiv:2606.19420` to within rounding ($\tilde b_{0,\max}^{\rm SVZ}(1) = 1.246334$, 1-loop $\Lambda_{\min}/m_\rho = 1.239 \pm 0.057$ vs $1.24 \pm 0.06$, 2-loop $\Lambda_{\min} = 897\,\mathrm{MeV}$ vs $\sim 900\,\mathrm{MeV}$, 1-loop PDG crossing $\Lambda_{\rm cross}/m_\rho = 1.687$ vs $\sim 1.7$).
- We go beyond `arXiv:2606.19420` in five concrete ways: (i) adding the previously unreported **lower bound** $b_1^{\min} m_\rho^2(\Lambda/m_\rho)$ and exact closed-form no-NC formula; (ii) upgrading $\Pi_{\rm pQCD}(s)$ from 1-loop (and central 2-loop for $f_\pi$ only) to **5-loop FOPT + CIPT + scale/$\Lambda_{\overline{\mathrm{MS}}}$/OPE uncertainties** (proving LO OPE vanishing); (iii) propagating explicit **Brodsky–Lepage UV form-factor arc errors** and proving the **$F(s)$-UV-truncation-free bound (Model 2)** via exact rational all-$J$/all-$u$ dual certificates ($n_0 = 3, 5, 7$) plus TEK-sharpened finite-$n_{\max}$ LP bounds; (iv) incorporating the post-June-2026 continuum+chiral TEK lattice inputs ($\Delta_2 = 0.436(42)$, $m_{a_0}/m_\rho = 1.195(58)$, $m_{\rho^*}/m_\rho = 2.412(144)$, overlap TEK $f_\pi/m_\rho$), which counteract the 5-loop weakening of $\Lambda_{\min}/m_\rho$ and expose the exact isolated-$\rho$ VMD collapse below $m_{\rho^*}$; and (v) certifying bounds continuously over all $J\in[0,\infty), u\in[0,1]$ via exact rational Sturm+Bernstein certificates (Theorem 3) and cutting-plane primal–dual certificates ($n_{\max}=7$).
- **Prior Physics Commons submissions:** A GitHub search of `OpenRSI-Foundation/physics-commons` (`[PC-4376]`) confirmed no independent submissions beyond this issue (`#14951`, currently under revision).
