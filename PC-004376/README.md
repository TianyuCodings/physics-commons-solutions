# PC-4376: Large-N chiral-limit value of the pion charge radius and chiral Lagrangian coupling kappa_3

# PC-004376: Large-$N$ Chiral-Limit Pion Charge Radius, $\kappa_3$ ($L_9$), and Perturbatively & Lattice-Sharpened Large-$N$ Form-Factor Bootstrap Bounds

## Result

We establish a rigorous, primal–dual certified quantitative improvement of the large-$N$ chiral-limit pion form-factor bootstrap of Albert, Kosva, and Rastelli (`arXiv:2606.19420`), incorporating exact 5-loop planar perturbative QCD (pQCD) and OPE matching uncertainties, exact new analytic theorems (including an $F(s)$-UV-truncation-free bound and a newly identified lower bound on $b_1 m_\rho^2$), post-June-2026 continuum+chiral large-$N$ Twisted Eguchi–Kawai (TEK) lattice QCD inputs, and quantitative compatibility tests against all existing large-$N$ benchmarks. At the same time, we establish from a complete literature audit through December 2026 that **no controlled continuum, chiral, and large-$N$ first-principles lattice determination of $b_1 m_\rho^2$ (equivalently $\langle r_\pi^2\rangle m_\rho^2 = 6 b_1 m_\rho^2$ or $\kappa_3 = L_9 = \tfrac12 f_\pi^2 b_1$) exists yet**, so the direct lattice determination part of PC-004376 remains strictly open pending new large-$N$ three-point lattice ensembles.

Our main quantitative and structural findings are:

1. **Exact Schur-Complement Reduction, New Lower Bound, and Analytic No-Null-Constraint Theorem:**
   The mixed $2\times 2$ spin-1 SDP of `arXiv:2606.19420` reduces *without approximation* to a 1-parameter convex optimization over a linear program $H_+(\beta; S_0) = \max_{w\in\mathcal{W}} \int_{1/S_0}^1 (\beta - u)^2 w_1(u)$ ($S_0 = \Lambda^2/m_\rho^2$, $u = m_\rho^2/m^2$), yielding **two-sided** bounds on $b_1 m_\rho^2$ at fixed $f_\pi/(m_\rho\sqrt{N})$ and UV matching scale $\Lambda/m_\rho$:
   $$b_1^{\max} m_\rho^2 = \epsilon_1 + \inf_{\beta\in\mathbb{R}}\!\Bigl[\beta + |\beta|\epsilon_0 + R(\Lambda)\sqrt{H_+(\beta; S_0)}\Bigr], \qquad b_1^{\min} m_\rho^2 = -\epsilon_1 + \sup_{\beta\in\mathbb{R}}\!\Bigl[\beta - |\beta|\epsilon_0 - R(\Lambda)\sqrt{H_+(\beta; S_0)}\Bigr],$$
   where $R(\Lambda) \equiv \sqrt{2 a_{-1}(\Lambda) g_{1,0}} = \frac{(\Lambda/m_\rho)\sqrt{K_{-1}(\Lambda)}}{2\sqrt{6}\,\pi\,[f_\pi/(m_\rho\sqrt{N})]}$ and $(\epsilon_0, \epsilon_1)$ bound the UV form-factor arc truncation errors. Without null constraints this yields the exact closed-form two-sided bound
   $$b_{1,\pm}^{\mathrm{no\text{-}NC}} m_\rho^2 = \frac{1 + S_0^{-1}}{2}(1 \pm \epsilon_0) \pm \left[\frac{1 - S_0^{-1}}{2} R(\Lambda) + \epsilon_1\right].$$
   Restoring null constraints up to $n_{\max}=9$ (36 null constraints) reproduces Fig. 6, Fig. 7, and Fig. 9 of `arXiv:2606.19420` (1-loop $\Lambda_{\min}/m_\rho = 1.239 \pm 0.057$ vs published $1.24 \pm 0.06$; 2-loop $\Lambda_{\min}/m_\rho = 1.157$ or $897\,\mathrm{MeV}$ vs published $\sim 900\,\mathrm{MeV}$; 1-loop PDG crossing $\Lambda_{\rm cross}/m_\rho = 1.687$ vs published $\sim 1.7$) and reveals a **strictly positive lower bound** $b_1^{\min} m_\rho^2 > 0$ for $\Lambda/m_\rho \in [\Lambda_{\min}/m_\rho,\, 2.00]$ (e.g., at 1-loop baseline, $b_1 m_\rho^2 \in [0.652, 0.992]$ at $\Lambda/m_\rho = 1.24$ and $[0.219, 1.122]$ at $\Lambda/m_\rho = 1.70$).

2. **Exact 5-Loop Large-$N$ pQCD + OPE Matching Envelope for $a_{-1}(\Lambda)$ and $a_{+1}^{\mathrm{UV}}(\Lambda)$:**
   - Using the exact 5-loop planar non-singlet Adler function (`arXiv:1001.3606`) and 5-loop pure Yang–Mills $\overline{\mathrm{MS}}$ $\beta$-function (`arXiv:1701.01404`) anchored to the 2026 step-scaling + TEK scale $\Lambda_{\overline{\mathrm{MS}}}/m_\rho^{(\chi)} = 0.297 \pm 0.019$ (`arXiv:2607.07176` + `arXiv:2508.05446`, consistent with `arXiv:2311.18696`), we prove by Cauchy's theorem that **all leading-order local OPE power corrections ($d \ge 4$, including the leading dimension-4 gluon condensate $\propto \langle\frac{\alpha_s}{\pi} G^2\rangle/s^2$) integrate to identically zero** in both $a_{-1}(\Lambda)$ and $a_{+1}^{\mathrm{UV}}(\Lambda)$; the leading non-vanishing radiative gluon-condensate correction enters at $O(\bar\lambda^2 m_\rho^4/\Lambda^4)$ and shifts $K_{-1}(\Lambda)$ by $< 0.4\%$ at $\Lambda/m_\rho = 1.2$ and $< 0.07\%$ at $\Lambda/m_\rho \ge 1.7$.
   - Combining 5-loop FOPT ($\mu/\Lambda \in [\max(0.7, 2.2\Lambda_{\overline{\mathrm{MS}}}/\Lambda), 2.0]$), 5-loop CIPT (exact complex running on $|s|=\Lambda^2$), 4-loop/5-loop difference, $\Lambda_{\overline{\mathrm{MS}}}/m_\rho = 0.297(19)$, and the NLO gluon condensate yields $K_{-1}(\Lambda) = a_{-1}(\Lambda)/a_{-1}^{\mathrm{1\text{-}loop}}(\Lambda)$ ranging from $1.196$ (FOPT5) / $1.164$ (CIPT5) with full envelope $[1.148, 1.248]$ at $\Lambda/m_\rho = 1.2$, down to $1.138$ / $1.127$ (envelope $[1.118, 1.154]$) at $\Lambda/m_\rho = 1.7$, and $1.108$ / $1.103$ (envelope $[1.097, 1.115]$) at $\Lambda/m_\rho = 2.412$.
   - In the baseline `2606.19420` spectrum (`Config A`), moving from 1-loop to 5-loop pQCD *lowers* $\Lambda_{\min}/m_\rho$ from $1.231$ to $1.120$ (FOPT5) / $1.139$ (CIPT5) for Wilson BC+GMOR TEK $f_\pi/(m_\rho\sqrt{N}) = 0.07078(267)$ (full $1\sigma$ pQCD+OPE+$f_\pi$ band $[1.010, 1.192]$, nearly eroding the gap above $m_\rho$), and widens the upper bound on $b_1 m_\rho^2$ at $\Lambda/m_\rho = 1.7$ from $1.125$ (1-loop) to $1.155$ (FOPT5) / $1.178$ (full $1\sigma$) / $1.250$ (with conservative $\chi_F = 1$ Brodsky–Lepage UV form-factor arc error). Using chiral/overlap TEK `arXiv:2611.40971` ($f_\pi/(m_\rho\sqrt{N}) = 0.0774(70)$) shifts central bounds slightly tighter ($\Lambda_{\min}/m_\rho = 1.234$ FOPT5; $b_1 m_\rho^2 \in [0.226, 1.114]$ at $\Lambda = 1.7\,m_\rho$), fully compatible within $1\sigma$.

3. **Sharp Structural Impact of Post-June-2026 Continuum+Chiral Large-$N$ TEK Lattice Inputs:**
   Incorporating the exact algebraic identity $4\tilde g_2 - \tilde g_2' = 4\sum_{J\text{ even},u} u\,w_J(u)$ (exact modulo the $n=2$ null constraint $Y_{2,1}$) together with the continuum+chiral TEK lattice determinations $\Delta_2 \equiv 4\tilde g_2 - \tilde g_2' = 0.436 \pm 0.042$ (`arXiv:2610.35176` Eq. (5.16)), $m_{a_0}^{(\chi)}/m_\rho^{(\chi)} = 1.195 \pm 0.058$, and $m_{\rho^*}^{(\chi)}/m_\rho^{(\chi)} = 2.412 \pm 0.144$ (`arXiv:2508.05446`) produces two major sharpenings:
   - **Restoring $\Lambda_{\min}/m_\rho$ above $m_\rho$:** Even with full 5-loop pQCD and conservative $1\sigma$ lattice boxes ($\Delta_2 \in [0.394, 0.478]$, $m_{a_0}/m_\rho \ge 1.137$, $m_{\rho^*}/m_\rho \ge 2.268$, `Config C-1sig`), $\Lambda_{\min}/m_\rho$ rises from $1.120$ (`Config A`) to **$1.182$** (FOPT5) / **$1.200$** (CIPT5) (central `Config C`: $1.195$ / $1.212$), lifting the conservative $-1\sigma$ lower bound from $1.010$ to **$1.090$** (central: $1.104$).
   - **Isolated-$\rho$ VMD Collapse Below $m_{\rho^*}$ and Exact Endpoint Equivalence Above $m_{\rho^*}$:** Because the TEK vector spectrum has no $1^{--}$ resonance in $(m_\rho, m_{\rho^*})$, the `2606.19420` crossing at $\Lambda \approx 1.7\,m_\rho$ was saturated by placing an unphysical $J=1$ pole at $m = \Lambda = 1.7\,m_\rho$. Enforcing the physical gap $m_{\rho^*}/m_\rho = 2.41(14)$ forces **exact VMD collapse** $b_1 m_\rho^2 \in [1 - \epsilon_0 - \epsilon_1,\, 1 + \epsilon_0 + \epsilon_1]$ for all $\Lambda < m_{\rho^*}$ (giving $[1.000, 1.000]$ at $\epsilon_0=\epsilon_1=0$, and $[0.904, 1.096]$ at $\Lambda = 1.7\,m_\rho$ with $\chi_F = 1$ Brodsky–Lepage UV arc error). Consequently, any value $b_1 m_\rho^2 > 1.10$—including both real-world $N_c=3$ PDG ($1.117 \pm 0.014$) and the $N_c\to\infty$ Gauge Theory Bootstrap `arXiv:2611.16824` ($1.275 \pm 0.167$ via $\bar\ell_{6,\infty} = 6.05(65)$ + TEK $f_\pi$)—**cannot be reconciled with SVZ truncation of $F(s)$ below the first excited vector threshold $\Lambda < m_{\rho^*} \approx 2.27\text{--}2.41\,m_\rho$ ($1.76\text{--}1.87\,\mathrm{GeV}$)** without large non-asymptotic UV tails ($\chi_F > 1$). For $\Lambda \ge m_{\rho^*}$, convexity of $(\beta - u)^2$ causes `Config C` to coincide identically with `Config B`, giving tightened two-sided bounds such as $b_1 m_\rho^2 \in [-0.282, 1.433]$ (FOPT5; full $1\sigma$ $[-0.320, 1.471]$) at $\Lambda = 2.412\,m_\rho$ and $[-0.610, 1.697]$ at $\Lambda = 3.0\,m_\rho$.

4. **Model 2: Exact Analytic $F(s)$-UV-Truncation-Free Upper Bound on $|b_1 m_\rho^2|$:**
   Eliminating all UV truncation assumptions on $F(s)$ by combining the exact untruncated $b_1$ dispersion relation with both $a_{-1}(\Lambda)$ and $a_{+1}^{\mathrm{UV}}(\Lambda)$ from 5-loop $\Pi_{\rm pQCD}(s)$, we prove an **exact closed-form theorem** in `Config A` valid to all null-constraint orders $n_{\max} \to \infty$:
   $$|b_1 m_\rho^2| \le \frac{1}{2\sqrt{6}\,\pi\,[f_\pi/(m_\rho\sqrt{N})]} \sqrt{H_{\mathrm{su}}\, K_{-1}(\Lambda)\,\frac{\Lambda^2}{m_\rho^2} + K_{+1}^{\mathrm{UV}}(\Lambda)\,\frac{m_\rho^2}{\Lambda^2}}, \qquad H_{\mathrm{su}} = \frac{\log 512 - 6}{1 - \log 2} = 0.77667406\ldots$$
   With 5-loop FOPT and TEK $f_\pi$, this yields $|b_1 m_\rho^2| \le 1.327$ at $\Lambda/m_\rho = 1.2$, $1.571$ at $\Lambda/m_\rho = 1.7$, and $2.091$ at $\Lambda/m_\rho = 2.412$. Adding TEK $(\Delta_2, m_{a_0}, m_{\rho^*})$ forbids the pure $m\to\infty$ state ($w_1(0^+) \le 1 - \frac{m_{a_0}^2 \Delta_2}{4 m_\rho^2}$) and strictly tightens the $F(s)$-UV-free bound to $|b_1 m_\rho^2| \le 1.285$ (central `Config C`) / $1.306$ (`Config B` $1\sigma$ box; full $1\sigma$ $1.379$) at $\Lambda/m_\rho = 1.2$, $1.517$ / $1.530$ ($1\sigma$: $1.600$) at $\Lambda/m_\rho = 1.7$, and $1.991$ / $2.009$ ($1\sigma$: $2.094$) at $\Lambda/m_\rho = 2.412$.

5. **Quantitative Benchmark Tests & First Fits of DeGrand's $N_c=3,4,5$ Lattice Form-Factor Tables:**
   - All current benchmarks—VMD ($1.000$), PDG $N_c=3$ ($1.117 \pm 0.014$), and GTB `arXiv:2611.16824` ($1.275 \pm 0.167$ from $\bar\ell_{6,\infty}$+TEK $f_\pi$, $1.129 \pm 0.285$ from $\bar\ell_{6,\infty}$+GTB $f_\pi$, $1.232 \pm 0.224$ direct)—are fully compatible with the 5-loop TEK-sharpened bootstrap at $\Lambda \ge m_{\rho^*} \approx 2.41\,m_\rho$ (in particular at GTB's own matching scale $\sqrt{s_0} = 2.0\,\mathrm{GeV} \approx 2.58\,m_\rho$, where `Config C` allows $b_1 m_\rho^2 \in [-0.36, 1.50]$ and Model 2 allows $|b_1 m_\rho^2| \le 2.1$).
   - Fitting DeGrand's published heavy-pion ($m_\pi/m_V \approx 0.62$, single $a \approx 0.1\,\mathrm{fm}$) $N_c=3,4,5$ lattice form-factor tables (`arXiv:2412.14143` Tables I–IV) with a charge-conserving monopole ansatz yields $b_1 m_V^2 = 1.040(91)$ ($N_c=3$), $1.404(76)$ ($N_c=4$), $0.951(48)$ ($N_c=5$), with constant-fit average $b_1 m_V^2 = 1.073 \pm 0.037$ (PDG-scaled $\pm 0.132$, $\chi^2/2 = 25.7$; lattice-$E(p)$ dispersion: $1.099 \pm 0.135$). While qualitatively consistent with $O(1)$ VMD behavior across $N_c$, these heavy-mass single-spacing data cannot be extrapolated to $m_\pi \to 0$ or $a \to 0$.

---

## Claim

**`partial result`** (rigorous partial resolution and substantial improvement of the published large-$N$ form-factor bootstrap record of `arXiv:2606.19420`).

Specifically:
- **Solved / Rigorously Improved (Bootstrap & Matching Part):** We deliver a complete, primal–dual certified treatment of the large-$N$ form-factor bootstrap upper and lower bounds on $b_1 m_\rho^2(\Lambda/m_\rho)$ and $\Lambda_{\min}/m_\rho$, incorporating full 5-loop large-$N$ pQCD (FOPT and CIPT, scale variation, step-scaling $\Lambda_{\overline{\mathrm{MS}}}/m_\rho$), an exact proof of LO OPE condensate vanishing and NLO gluon-condensate bounds, explicit Brodsky–Lepage UV form-factor arc error propagation, an exact analytic $F(s)$-UV-truncation-free bound (Model 2), post-June-2026 continuum+chiral TEK lattice inputs ($\Delta_2, m_{a_0}, m_{\rho^*}$, Wilson and overlap $f_\pi/m_\rho$), and quantitative tests against `arXiv:2611.16824`, PDG $N_c=3$, and newly fitted $N_c=3,4,5$ lattice data from `arXiv:2412.14143`.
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
With $f_\pi \simeq 92.2\,\mathrm{MeV}$ convention ($\langle 0|J_{Aa}^\mu(0)|\pi_b(p)\rangle = i f_\pi p^\mu\delta_{ab}$, $f_\pi \sim \sqrt{N}$), the pion charge radius and chiral Lagrangian coupling $\kappa_3 = L_9$ obey
$$\langle r_\pi^2\rangle = 6 b_1, \qquad b_1 = \frac{2\kappa_3}{f_\pi^2} \implies b_1 m_\rho^2 = \frac{\langle r_\pi^2\rangle m_\rho^2}{6} = \frac{2\kappa_3 m_\rho^2}{f_\pi^2} = \frac{\bar\ell_6/N}{96\pi^2\,[f_\pi/(m_\rho\sqrt{N})]^2} \quad (N\to\infty),$$
where $\kappa_3 = L_9 = \bar\ell_6/(192\pi^2)$ at leading order in $1/N$ (chiral logs are $O(1/N)$ suppressed). For the planar $\pi\pi$ amplitude $M_{\rm low}(s,u) = g_{1,0}(s+u) + g_{2,0}(s^2+u^2) + 2g_{2,1} su + \cdots$ with $g_{1,0} = 1/(2f_\pi^2)$, the normalized couplings (`arXiv:2203.11950`, `arXiv:2610.35176` Eq. (5.15)) are $\tilde g_2 = g_{2,0} m_\rho^2/g_{1,0}$ and $\tilde g_2' = 2 g_{2,1} m_\rho^2/g_{1,0}$.

### 2. Exact Schur-Complement Reduction to a 1-Parameter Convex LP Family

Setting $M \equiv m_\rho = 1$, $u \equiv m_\rho^2/m^2 \in (0, 1]$, $S_0 \equiv \Lambda^2/m_\rho^2 \ge 1$, and defining the normalized $4\pi$ probability measure $w_J(u) \equiv \frac{u}{g_{1,0}} \frac{n_J}{\pi}\rho_J^{(4\pi)}(1/u)\frac{du}{u^2} \ge 0$ ($n_J = 16\pi(2J+1)$), all pure-amplitude dispersion relations and crossing null constraints become linear constraints on $w_J(u)$:
$$\sum_{J\ge 0}\int_0^1 w_J(u) = 1, \qquad \sum_{J\ge 0}\int_0^1 u^{n-1} N_i(J)\, w_J(u) = 0 \qquad (2 \le n \le n_{\max}),$$
where $N_i(J) \in \{X_{n,l}(J), Y_{n,k}(J)\}$ are the exact $SU$/$ST$ crossing null constraints of `arXiv:2203.11950`, evaluated in exact rational arithmetic via `fractions.Fraction` to eliminate floating-point cancellation. At $n=2$, $Y_{2,1}(J) = 2(1 - (-1)^J) - J(J+1)$, yielding the **exact algebraic identity**:
$$4 - J(J+1) - Y_{2,1}(J) = 2\bigl(1 + (-1)^J\bigr) = 4\,\mathbf{1}_{J\text{ even}}.$$
Hence, modulo the null constraint $\langle u Y_{2,1}(J)\rangle = 0$, the TEK $\pi^+\pi^+$ scattering combination of `arXiv:2610.35176` Eq. (5.16) reduces to a strictly nonnegative, well-conditioned even-spin moment:
$$\Delta_2 \equiv 4\tilde g_2 - \tilde g_2' = \sum_{J\ge 0}\int_0^1 \bigl(4 - J(J+1)\bigr) u\, w_J(u) = 4\sum_{J\text{ even}}\int_0^1 u\, w_J(u) \ge 0.$$

**Exact asymptotic $J\to\infty$ impact-parameter structure.** Since $P_J^{(r)}(1) = \frac{[J(J+1)]^r}{2^r r!} + O(J^{2r-2})$, taking $J\to\infty, u\to 0$ at fixed $\tau \equiv u J(J+1) \in [0,\infty)$ gives $u^{n-1} Y_{2,1}(J) \to -\tau$, $u^{n-1} X_{n,1}(J) \to \tau^{n-1}/((n-1)!)^2$ ($n \ge 3$), while *all other* null constraints ($X_{n,l\ge 2}$, $Y_{n\ge 3, k}$) and $4\mathbf{1}_{J\text{ even}} u$ vanish as $O(u) \to 0$. Including the exact $J\to\infty$ impact-parameter columns $(\tau \ge 0)$ and the exact $\tau\to\infty$ recession ray $e_{X(n_{\max},1)}$ ensures zero high-spin truncation artifact and allows rigorous continuous-spectrum dual certification across all $J\in[0,\infty)$ and $u\in[0,1]$.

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

**Theorem 3 (Model 2: Exact $F(s)$-UV-Truncation-Free Upper Bound).** Using the *exact untruncated* dispersion relation $b_1 m_\rho^2 = \int_{m_\rho^2}^\infty \frac{dm^2}{m^4} m_\rho^2 \rho^{(\gamma 2\pi)}(m^2)$ together with both $a_{-1}(\Lambda) = \int_{m_\rho^2}^{\Lambda^2} dm^2 \rho^{(\gamma\gamma)}$ and $a_{+1}^{\rm UV}(\Lambda) = \int_{\Lambda^2}^\infty \frac{dm^2}{m^4}\rho^{(\gamma\gamma)}$ from $\Pi_{\rm pQCD}(s)$ (zero assumption on $F(s)$ above $\Lambda$), splitting at $\Lambda^2$ with weight ratio $t > 0$ gives
$$|b_1 m_\rho^2| \le \inf_{t > 0} \sqrt{\bigl[C_{-1}(\Lambda) + t\, C_{+1}^{\rm UV}(\Lambda)\bigr]\, H_{\rm tail}(t; S_0)}, \qquad H_{\rm tail}(t; S_0) \equiv \max_{w\in\mathcal{W}}\!\left[\int_{1/S_0}^1 u^2 w_1(u) + \frac{1}{t}\int_0^{1/S_0} w_1(u)\right],$$
where $C_{-1}(\Lambda) = 2 g_{1,0} a_{-1}(\Lambda) = \frac{S_0 K_{-1}(\Lambda)}{24\pi^2 [f_\pi/(m_\rho\sqrt{N})]^2}$ and $C_{+1}^{\rm UV}(\Lambda) = 2 g_{1,0} m_\rho^4 a_{+1}^{\rm UV}(\Lambda) = \frac{K_{+1}^{\rm UV}(\Lambda)}{24\pi^2 S_0 [f_\pi/(m_\rho\sqrt{N})]^2}$. In `Config A` (no $\Delta_2$ constraint), $u=0^+$ decouples from all null constraints and achieves $w_1(0^+) = 1$, while $u=1$ achieves $H_{\rm su} = (\log 512 - 6)/(1 - \log 2)$ (the $su$-pole amplitude). Thus $H_{\rm tail}^{\rm(A)}(t; S_0) = \max(H_{\rm su}, 1/t)$ *exactly for all $n_{\max}\to\infty$*, whose unique minimum at $t^* = 1/H_{\rm su} = 1.28754\ldots$ yields the exact closed-form bound
$$|b_1 m_\rho^2| \le \sqrt{H_{\rm su} C_{-1}(\Lambda) + C_{+1}^{\rm UV}(\Lambda)}.$$
Adding TEK $\Delta_2 > 0$ and $m_{a_0}$ forces $\sum_{J\text{ even}} w_J \ge \frac{m_{a_0}^2 \Delta_2}{4 m_\rho^2}$, bounding $w_1(0^+) \le 1 - \frac{m_{a_0}^2 \Delta_2}{4 m_\rho^2} < 1$ and strictly sharpening Model 2.

### 3. Exact 5-Loop Large-$N$ pQCD and OPE Contour Matching

Writing $-Q^2 \frac{d\Pi_{\rm pQCD}(-Q^2)}{dQ^2} = \frac{N}{24\pi^2} D_{\rm red}(Q^2)$ with $D_{\rm red}(Q^2) = 1 + \sum_{n=1}^4 c_n \bar\lambda(Q^2)^n$ and $\bar\lambda \equiv N\alpha_s/\pi = \lambda/(4\pi^2)$, integration by parts around $|s| = \Lambda^2$ ($Q^2 = -s = \Lambda^2 e^{i\theta}$, $\theta \in [-\pi, \pi]$) with antiderivatives vanishing at the pinch point $s = +\Lambda^2$ yields the exact contour identities:
$$K_{-1}(\Lambda) \equiv \frac{a_{-1}(\Lambda)}{\frac{N}{24\pi^2}\Lambda^2} = \frac{1}{2\pi}\int_{-\pi}^{\pi} d\theta\,(1 + e^{i\theta})\, D_{\rm red}(\Lambda^2 e^{i\theta}), \qquad K_{+1}^{\rm UV}(\Lambda) \equiv \frac{a_{+1}^{\rm UV}(\Lambda)}{\frac{N}{24\pi^2}\Lambda^{-2}} = \frac{1}{2\pi}\int_{-\pi}^{\pi} d\theta\,(1 + e^{-i\theta})\, D_{\rm red}(\Lambda^2 e^{i\theta}).$$
Taking the 't Hooft limit ($C_A = N$, $C_F/N \to \tfrac12$, $d_A^{abcd}d_A^{abcd}/N_A \to N^4/24$, $d_F^{abcd}d_A^{abcd}/d_R \to N^4/48$, $n_f/N \to 0$) directly from the exact general-gauge-group 5-loop $\beta$-function (`arXiv:1701.01404`, cross-checked at 4-loop with `hep-ph/9701390`) and 5-loop non-singlet Adler function (`arXiv:1001.3606`) gives:
$$\bar\beta_0 = \frac{11}{12} \approx 0.91667, \quad \bar\beta_1 = \frac{17}{24} \approx 0.70833, \quad \bar\beta_2 = \frac{2857}{3456} \approx 0.82668, \quad \bar\beta_3 \approx 1.23239, \quad \bar\beta_4 \approx 2.00286,$$
$$c_1 = \frac{3}{8} = 0.375, \quad c_2 \approx 0.245609, \quad c_3 \approx 0.788470, \quad c_4 \approx 1.920025.$$
The scale ratio $\Lambda_{\overline{\mathrm{MS}}}/m_\rho^{(\chi)} = \frac{0.639(36)}{1.2068(46)\times 1.783(47)} = 0.297 \pm 0.019$ follows from Bonanno et al. (`arXiv:2607.07176`, step-scaling $\Lambda_{\overline{\mathrm{MS}}}\sqrt{8t_0}|_{N\to\infty} = 0.639(36)$ and $\sqrt{8t_0\sigma}|_{N\to\infty} = 1.2068(46)$) and `arXiv:2508.05446` ($m_\rho^{(\chi)}/\sqrt{\sigma} = 1.783(47)$), agreeing with updated Butti et al. (`arXiv:2311.18696`, $0.2963(89)$) and `arXiv:2606.19420` ($0.30(1)$).

**Exact LO OPE vanishing and NLO gluon-condensate bound.** Any pure power correction $C_d/Q^{2d}$ ($d \ge 2$, including the dimension-4 gluon condensate $\Pi_{G^2}(s) = \frac{1}{24 s^2}\langle\frac{\alpha_s}{\pi} G^a_{\mu\nu} G^{a\,\mu\nu}\rangle$, $d=2$) gives $\frac{1}{2\pi}\int_{-\pi}^{\pi}(1 + e^{\pm i\theta}) e^{\mp id\theta} d\theta = 0$ identically. The first non-vanishing gluon-condensate contribution arises solely from the $O(\bar\lambda^2 \ln(Q^2/\Lambda^2))$ running of its NLO Wilson coefficient, yielding $|\delta K_{-1}^{G^2}(\Lambda)| \le \tfrac12 C_{4,\mathrm{norm}} \bar\beta_0 \bar\lambda(\Lambda)^2 (\Lambda/m_\rho)^{-4}$ (with $C_{4,\mathrm{norm}} = \frac{2\pi^2}{N m_\rho^4}\langle\frac{\alpha_s}{\pi} G^2\rangle \approx 0.22$), which is $\le 0.0040$ at $\Lambda/m_\rho = 1.2$ and $\le 0.00065$ at $\Lambda/m_\rho = 1.7$.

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
| Config A (`2606` baseline), Wilson BC+GMOR $0.07078(267)$ | $1.231$ | $1.148$ | $1.120$ | $1.139$ | $[1.010,\, 1.192]$ |
| Config A (`2606` baseline), Overlap TEK `2611.40971` $0.0774(70)$ | $1.341$ | $1.258$ | $1.234$ | $1.249$ | $[1.067,\, 1.371]$ |
| Config B ($1\sigma$ TEK box: $\Delta_2\in[0.394,0.478], m_{a_0}\ge 1.137$) | $1.237$ | — | $1.145$ | $1.160$ | $[1.068,\, 1.205]$ |
| Config B (central TEK: $\Delta_2=0.436, m_{a_0}=1.195$) | $1.247$ | — | $1.155$ | $1.170$ | $[1.080,\, 1.215]$ |
| Config C ($1\sigma$ TEK box + $m_{\rho^*}\ge 2.268$) | $1.295$ | — | **$1.182$** | **$1.200$** | **$[1.090,\, 1.256]$** |
| Config C (central TEK + $m_{\rho^*}=2.412$) | $1.307$ | — | **$1.195$** | **$1.212$** | **$[1.104,\, 1.268]$** |

#### Table 3: Two-Sided Bounds on $b_1 m_\rho^2$ (Model 1 SVZ) and Upper Bound on $|b_1 m_\rho^2|$ (Model 2, $F(s)$-UV-Free) ($n_{\max}=9$, Wilson BC+GMOR $f_\pi/(m_\rho\sqrt{N})=0.07078(267)$)

| $\Lambda/m_\rho$ | Config A (FOPT5 / Full $1\sigma$) | Config B $1\sigma$ box (FOPT5 / Full $1\sigma$) | Config C $1\sigma$ box (FOPT5 / $+\mathrm{BL}\,\chi_F\!=\!1$) | Model 2 Config A (exact 5L) | Model 2 Config B $1\sigma$ box (5L / Full $1\sigma$) | Model 2 Config C central (5L) |
|---:|:---:|:---:|:---:|---:|:---:|---:|
| 1.240 | $[0.633, 1.016]$ / $[0.622, 1.028]$ | $[0.634, 1.008]$ / $[0.623, 1.019]$ | $[1.000, 1.000]$ / $[0.732, 1.211]$ | $1.327^\dagger$ | $1.306^\dagger$ / $1.379^\dagger$ | $1.285^\dagger$ |
| 1.400 | $[0.453, 1.055]$ / $[0.438, 1.071]$ | $[0.454, 1.042]$ / $[0.438, 1.058]$ | $[1.000, 1.000]$ / $[0.822, 1.178]$ | $1.400$ | $1.373$ / $1.441$ | $1.362$ |
| 1.700 | $[0.185, 1.155]$ / $[0.162, 1.178]$ | $[0.190, 1.139]$ / $[0.166, 1.161]$ | $[1.000, 1.000]$ / $[0.904, 1.096]$ | $1.571$ | $1.530$ / $1.600$ | $1.517$ |
| 2.000 | $[-0.036, 1.274]$ / $[-0.065, 1.303]$ | $[-0.025, 1.256]$ / $[-0.055, 1.285]$ | $[1.000, 1.000]$ / $[0.941, 1.059]$ | $1.778$ | $1.719$ / $1.795$ | $1.704$ |
| 2.268 | $[-0.211, 1.388]$ / $[-0.246, 1.422]$ | $[-0.196, 1.370]$ / $[-0.231, 1.405]$ | $[-0.196, 1.370]$ / $[-0.259, 1.431]$ | — | — | — |
| 2.412 | $[-0.299, 1.451]$ / $[-0.337, 1.488]$ | $[-0.283, 1.433]$ / $[-0.320, 1.471]$ | $[-0.283, 1.433]$ / $[-0.343, 1.493]$ | $2.091$ | $2.009$ / $2.094$ | $1.991$ |
| 3.000 | $[-0.633, 1.712]$ / $[-0.682, 1.761]$ | $[-0.610, 1.698]$ / $[-0.659, 1.746]$ | $[-0.610, 1.698]$ / $[-0.671, 1.758]$ | $2.559$ | $2.450$ / $2.552$ | $2.428$ |
| 6.000 | $[-2.092, 3.065]$ / $[-2.195, 3.169]$ | $[-2.033, 3.031]$ / $[-2.134, 3.134]$ | $[-2.033, 3.031]$ / $[-2.136, 3.136]$ | — | — | — |

*(Note: $\dagger$ Model 2 first row evaluated at $\Lambda/m_\rho = 1.200$; multiply all $b_1 m_\rho^2$ values by $6$ for $\langle r_\pi^2\rangle m_\rho^2$. For Config C central $m_{\rho^*}=2.412$, the VMD collapse persists up to $\Lambda = 2.412\,m_\rho$ before jumping to $[-0.271, 1.425]$ at $\Lambda = 2.412\,m_\rho$.)*

---

## Verification

All analytical identities, 5-loop pQCD/OPE integrals, primal–dual LP bounds ($n_{\max} \in \{7, 8, 9\}$), continuous-spectrum cutting-plane dual certificates ($n_{\max} = 7$), exact Model 2 analytic theorems, benchmark conversions, and multi-$N_c$ fits of DeGrand (`arXiv:2412.14143`) are independently verified offline by [`verify.py`](file:///workspace/submission/PC-004376/verify.py) (Python 3 standard library + `numpy` + `scipy` only, zero network calls).

Key verification checks confirmed with exit code `0`:
1. **Exact Null-Constraint Algebra & LP Encoding Invariance:** Verified $4 - J(J+1) - Y_{2,1}(J) = 4\,\mathbf{1}_{J\text{ even}}$ identically for $J=0\ldots 60$, exact row-space identity $< 10^{-12}$, and LP objective equivalence between $(4-J(J+1))u$ and $4\mathbf{1}_{J\text{ even}}u$ encodings to $6.4\times 10^{-14}$.
2. **5-Loop pQCD & LO OPE Vanishing:** Verified contour integrals of all LO OPE power terms $d=2,3,4,5$ vanish to $< 10^{-14}$, verified every 5-loop Adler and $\beta$-function coefficient against `arXiv:1001.3606` (`ABC.res`) and `arXiv:1701.01404` (`betafcts.h`), and verified $\Lambda_{\overline{\mathrm{MS}}}/m_\rho = 0.2970 \pm 0.0185$.
3. **Primal–Dual LP Gap & $n_{\max}$ Monotonic Convergence:** At $n_{\max}=7,8,9$, HiGHS achieves primal–dual LP gaps $< 10^{-14}$ across all tested $\Lambda/m_\rho$, reproduces the exact $su$-pole bound $1.246334$ at $\Lambda/m_\rho = 1$ (zero high-spin truncation error), and exhibits smooth monotonic convergence $b_0(n_{\max}=7) \ge b_0(8) \ge b_0(9)$ ($< 0.6\%$ total shift from $n_{\max}=7$ to $n_{\max}=9$).
4. **Continuous-Spectrum Dual Certificates ($n_{\max}=7$):** Cutting-plane dual verification certifies $P(J, u) \ge -10^{-7}$ simultaneously over all integer $J \in [0, 60]$, continuous $u \in [0, 1]$, and the exact $J\to\infty$ impact-parameter polynomial $P_\infty(\tau) \ge 0$ ($\tau \ge 0$), achieving worst dual violations of $1.0\times 10^{-13}$ to $7.6\times 10^{-8}$ for Model 1 (e.g., `Config B` at $\Lambda=1.7$: $b_1 m_\rho^2 \in [0.187210, 1.140705]$, violations $1.0\times 10^{-13}$ / $2.9\times 10^{-11}$; `Config C` at $\Lambda=3.0$: $[-0.603043, 1.687851]$, violations $2.5\times 10^{-13}$ / $7.9\times 10^{-13}$) and $1.1\times 10^{-13}$ to $7.5\times 10^{-12}$ for Model 2.
5. **Exact Analytic Theorems & DeGrand Tables:** Verified Theorem 1 (no-NC analytic bound), Theorem 2 (isolated-$\rho$ VMD collapse and `Config B == Config C` above $m_{\rho^*}$ to $2.6\times 10^{-9}$), Theorem 3 (Model 2 Config A exact formula matches numerical LP to $< 2\times 10^{-4}$), and exact monopole fits of DeGrand Tables I–IV.

**Measured execution:** `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -u -I /workspace/submission/PC-004376/verify.py` passed all 7 checks with **exit code `0` in `51.03 s`**.

---

## Sources

All sources below were opened directly from their LaTeX/source distributions and verified:

1. J. Albert, D. Kosva, and L. Rastelli, *"Bootstrapping Pion Form Factors at Large $N$"*, June 2026, `arXiv:2606.19420`, <https://arxiv.org/abs/2606.19420>.
2. R. Cordoba, Y. He, M. Kruczenski, D. Ping, J. Mohanty, and E. Alegria, *"Gauge Theory Bootstrap with varying $N_c$"*, November 2026, `arXiv:2611.16824`, <https://arxiv.org/abs/2611.16824>.
3. C. Bonanno, M. García Pérez, A. González-Arroyo, K.-I. Ishikawa, M. Okawa, and F. Romero-López, *"Large-$N$ $\pi^+\pi^+$ scattering from twisted Eguchi–Kawai reduction"*, October 2026, `arXiv:2610.35176`, <https://arxiv.org/abs/2610.35176>.
4. C. Bonanno, M. García Pérez, A. González-Arroyo, K.-I. Ishikawa, and M. Okawa, *"Non-perturbative determination of meson masses and low-energy constants in large-$N$ QCD"*, August 2025, `arXiv:2508.05446`, <https://arxiv.org/abs/2508.05446>.
5. C. Bonanno, J. L. Dasilva Golán, M. García Pérez, and A. Giorgieri, *"The large-$N$ Yang–Mills $\Lambda$-parameter from step scaling"*, July 2026, `arXiv:2607.07176`, <https://arxiv.org/abs/2607.07176>.
6. C. Bonanno, M. García Pérez, A. González-Arroyo, K.-I. Ishikawa, M. Okawa, and D. Panfalone, *"Large-$N$ chiral dynamics from twisted volume reduction with chiral quarks"*, November 2026, `arXiv:2611.40971`, <https://arxiv.org/abs/2611.40971>.
7. T. DeGrand, *"Comparison of a pseudoscalar meson form factor in QCD with 3, 4, and 5 colors"*, December 2024, `arXiv:2412.14143`, <https://arxiv.org/abs/2412.14143>.
8. P. Butti and A. González-Arroyo, *"Testing (asymptotic) scaling in Yang–Mills theories in the large-$N_c$ limit"*, November 2023, `arXiv:2311.18696`, <https://arxiv.org/abs/2311.18696>.
9. J. Albert and L. Rastelli, *"Bootstrapping Pions at Large $N$"*, JHEP 08 (2022) 151, DOI: `10.1007/JHEP08(2022)151`, `arXiv:2203.11950`, <https://arxiv.org/abs/2203.11950>.
10. P. A. Baikov, K. G. Chetyrkin, and J. H. Kühn, *"Adler Function, Bjorken Sum Rule, and the Crewther Relation to Order $\alpha_s^4$ in a General Gauge Theory"*, Phys. Rev. Lett. 104, 132004 (2010), `arXiv:1001.3606`, <https://arxiv.org/abs/1001.3606>.
11. F. Herzog, B. Ruijl, T. Ueda, J. A. M. Vermaseren, and A. Vogt, *"The five-loop beta function of Yang–Mills theory with fermions"*, JHEP 02 (2017) 090, `arXiv:1701.01404`, <https://arxiv.org/abs/1701.01404>.
12. T. van Ritbergen, J. A. M. Vermaseren, and S. A. Larin, *"The four-loop $\beta$-function in Quantum Chromodynamics"*, Phys. Lett. B 400 (1997) 379, `hep-ph/9701390`, <https://arxiv.org/abs/hep-ph/9701390>.
13. S. Navas et al. (Particle Data Group), *"Review of Particle Physics"*, Phys. Rev. D 110, 030001 (2024), DOI: `10.1103/PhysRevD.110.030001` (experimental $\langle r_\pi^2\rangle m_\rho^2 = 6.703 \pm 0.082$ cited via `arXiv:2606.19420` Eq. (4.22)).

---

## Comparison with known results

| Benchmark / Source | Value of $b_1 m_\rho^2$ ($\langle r_\pi^2\rangle m_\rho^2$) | Scope / Caveats | Crossing Scale $\Lambda_{\rm cross}/m_\rho$ (`Config A` 1L $\to$ 5L FOPT / Full $1\sigma$) | Compatibility with TEK-Sharpened Bootstrap (`Config B` / `Config C` / Model 2) |
|---|---|---|---|---|
| **Leading RChT / VMD** | $1.000$ ($6.000$) | Single-$\rho$ dominance ($F(s) = m_\rho^2/(m_\rho^2-s)$) | $\Lambda_{\min}/m_\rho$: $1.23 \to 1.12$ ($1.01$) | Compatible for **all** feasible $\Lambda \ge \Lambda_{\min}$ across Config A, B, C, and Model 2; uniquely selected at $\Lambda < m_{\rho^*}$ in Config C ($\epsilon_0=\epsilon_1=0$). |
| **PDG 2024 ($N_c = 3$)** | $1.117 \pm 0.014$ ($6.703 \pm 0.082$) | Real-world $N_c = 3$, finite $m_\pi = 140\,\mathrm{MeV}$ (includes $1/N_c$ pion loops) | $1.687^\star \to 1.595$ ($1.540$) | `Config B` (5L): $\Lambda_{\rm cross} = 1.640\,m_\rho$. `Config C` ($\epsilon=0$): requires $\Lambda \ge m_{\rho^*} = 2.27\text{--}2.41\,m_\rho$ (or $\chi_F > 1$ BL UV tail below $m_{\rho^*}$). Fully allowed in Model 2 for all $\Lambda \ge 1.2\,m_\rho$. |
| **GTB `arXiv:2611.16824`** ($\bar\ell_{6,\infty} = 6.05(65)$ + TEK $f_\pi$) | $1.275 \pm 0.167$ ($7.65 \pm 1.00$) | Non-lattice primal bootstrap at fixed $m_\pi = 140\,\mathrm{MeV}$, $N_c = 3\text{--}12 \to \infty$, $\sqrt{s_0} = 2\,\mathrm{GeV}$ | $2.105^\star \to 2.001$ ($1.934$) | `Config B` (5L): $\Lambda_{\rm cross} = 2.044\,m_\rho$. `Config C`: requires $\Lambda \ge m_{\rho^*} = 2.27\text{--}2.41\,m_\rho$; **fully consistent** at GTB's own scale $\sqrt{s_0}=2\,\mathrm{GeV} \approx 2.58\,m_\rho$ (where Config C allows $[-0.36, 1.50]$). Model 2 allows $|b_1 m_\rho^2| \le 1.31$ even at $\Lambda=1.2\,m_\rho$. |
| **GTB `arXiv:2611.16824`** (direct $\langle r^2\rangle_{P1} m_\rho^2/6$; or $\bar\ell_{6,\infty}$+GTB $f_\pi$) | $1.232 \pm 0.224$ ($7.39 \pm 1.35$); $1.129 \pm 0.285$ ($6.78 \pm 1.71$) | Same finite-$m_\pi$ GTB systematics ($\chi^I_\ell$ multipliers) | $1.997^\star \to 1.896$ ($1.832$) | `Config B` (5L): $\Lambda_{\rm cross} = 1.939\,m_\rho$. Fully consistent with Config C at $\Lambda \ge m_{\rho^*}$ and with Model 2 at all $\Lambda$. |
| **DeGrand `arXiv:2412.14143`** (our new monopole fits, $N_c=3,4,5$) | $1.040(91)$, $1.404(76)$, $0.951(48)$; const $1.073 \pm 0.132_{\rm PDG}$ | **Only** $N_c>3$ lattice $F(q^2)$; single $a\approx 0.1\,\mathrm{fm}$, heavy $m_\pi/m_V \approx 0.62$ — **no** chiral/continuum limit | — (not chiral limit) | Qualitatively $O(1)$ and $N_c$-stable near VMD at heavy $m_\pi$; $2.2\sigma$ $J_0$/$J_x$ tension at $N_c=4$ ($\chi^2/2=25.7$) highlights need for continuum+chiral TEK 3-pt ensembles. |

*($^\star$`Config A` 1-loop column uses `2606.19420`'s direct Wilson $f_\pi/(m_\rho\sqrt{N})=0.0713$, reproducing their $\Lambda_{\rm cross}\approx 1.7\,m_\rho$ for PDG; 5-loop and TEK columns use Wilson BC+GMOR $0.07078(267)$.)*

**Comparison with `arXiv:2606.19420` (Albert, Kosva, Rastelli, June 2026):**
- We reproduce every published SVZ benchmark of `arXiv:2606.19420` to within rounding ($\tilde b_{0,\max}^{\rm SVZ}(1) = 1.246334$, 1-loop $\Lambda_{\min}/m_\rho = 1.239 \pm 0.057$ vs $1.24 \pm 0.06$, 2-loop $\Lambda_{\min} = 897\,\mathrm{MeV}$ vs $\sim 900\,\mathrm{MeV}$, 1-loop PDG crossing $\Lambda_{\rm cross}/m_\rho = 1.687$ vs $\sim 1.7$).
- We go beyond `arXiv:2606.19420` in five concrete ways: (i) adding the previously unreported **lower bound** $b_1^{\min} m_\rho^2(\Lambda/m_\rho)$ and exact closed-form no-NC formula; (ii) upgrading $\Pi_{\rm pQCD}(s)$ from 1-loop (and central 2-loop for $f_\pi$ only) to **5-loop FOPT + CIPT + scale/$\Lambda_{\overline{\mathrm{MS}}}$/OPE uncertainties** (proving LO OPE vanishing); (iii) propagating explicit **Brodsky–Lepage UV form-factor arc errors** and deriving the exact analytic **$F(s)$-UV-truncation-free bound (Model 2)**; (iv) incorporating the post-June-2026 continuum+chiral TEK lattice inputs ($\Delta_2 = 0.436(42)$, $m_{a_0}/m_\rho = 1.195(58)$, $m_{\rho^*}/m_\rho = 2.412(144)$, overlap TEK $f_\pi/m_\rho$), which counteract the 5-loop weakening of $\Lambda_{\min}/m_\rho$ and expose the exact isolated-$\rho$ VMD collapse below $m_{\rho^*}$; and (v) certifying bounds continuously over all $J\in[0,\infty), u\in[0,1]$ via cutting-plane primal–dual certificates.
- **Prior Physics Commons submissions:** A GitHub search of `OpenRSI-Foundation/physics-commons` (`[PC-4376]`, `PC-4376`, `PC-004376`) confirmed **0 prior submissions**.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-112 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
