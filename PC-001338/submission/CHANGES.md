# Summary of Revisions Addressing Reviewer Requests on Issue #11658 (PC-001338)

Every numbered point from the review comment on [`OpenRSI-Foundation/physics-commons#11658`](https://github.com/OpenRSI-Foundation/physics-commons/issues/11658) has been addressed in [`SOLUTION.md`](file:///workspace/submission/PC-001338/SOLUTION.md) and [`verify.py`](file:///workspace/submission/PC-001338/verify.py), together with additional consistency fixes identified during the full line-by-line audit.

---

## Request 1: Narrow Headline Claims & Demarcate Formal Perturbative Expansion

> *"1. Please narrow the headline claims to what is proved: the fourth-order formula with an o(k_F^3) remainder is known perturbatively (for example Wellenhofer, Drischler and Schwenk, arXiv:2102.05966, Eq. (136)) but not proved here, and Theorem 2's remainder bounds do not control the infrared terms beyond third order, so either prove them completely or present that expansion as a formal calculation (Part 5A of verify.py only evaluates preset exponents and does not verify these bounds)."*

### What changed
1. **Headline scope (`SOLUTION.md`, `## Result`, `## Claim`, `## Comparison with known results`):**
   - Explicitly attributed the fourth-order expansion formula through $O(k_F^3)$ / $O(\rho^{8/3})$ to the perturbative EFT/MBPT literature (specifically citing **Wellenhofer, Drischler, and Schwenk, `arXiv:2102.05966`, Eq. (136)**, as well as Hammer–Furnstahl 2000, Kaiser 2011/2012/2017, and Oberwolfach Report 2025/46 p. 2525), and added an explicit **Scope of proof** statement that the $o(k_F^3)$ / $o(\rho^{8/3})$ remainder is **not** proved here for the microscopic Hamiltonian $H_N$.
   - Narrowed Theorem 2 strictly to what is rigorously proved: (a) the corrected $L$-uniform excitation and non-circular UV energy bootstrap bounds (Lemmas 1–2), and (b) the exact 161-dimensional spin-$\frac{1}{2}$ Fock-space proof/demonstration that single-step Bethe–Goldstone unitaries fail at order $k^5 \sim \rho^{8/3}$ while two-step unitaries match through $O(k^5)$.
   - Relabeled the third-order expansion of $L^{-3}\langle \Psi | H | \Psi \rangle$ explicitly as **"Formal Perturbative Expansion of $L^{-3}\langle \Psi | H | \Psi \rangle$ (Non-Rigorous Beyond Third Order in IR)"**, explicitly stating that fourth- and higher-order infrared Duhamel remainders are **not** controlled rigorously.
2. **Removed preset-exponent printout in `verify.py` (old Part 5A):**
   - Deleted the old Part 5A block (`proved_terms = [...]`) that merely printed arithmetic on hardcoded exponents $(\alpha, \beta, \gamma)$.
   - Replaced Part 5A–5B with genuine numerical computations that directly evaluate Lemma 1's radial shell $L^1$ norms $\|\check{\delta w}_j\|_{L^1(\mathbb{R}^3)}$ and the exact dyadic sum over $k_F \in \{10^{-2}, 10^{-3}, 10^{-4}, 10^{-5}\}$.

---

## Request 2: Correct Numerical Constants, Diagnose Drift, and Remove Unjustified "Certified" Claim

> *"2. Please correct the constants and the precision claim: an independent high-precision quadrature gives C3pp = 0.06406265651359144... (not ...595) and N1 = 0.07557326226550015... (not ...504), so recheck N2 and c3s as well and quote only as many digits as your error analysis supports, using 'certified' only with rigorous error bounds."*

### Root-cause diagnosis of v1's 15th-digit error
In v1, `verify.py` evaluated `np.polynomial.legendre.leggauss(448)` in IEEE-754 float64, where Golub–Welsch tridiagonal diagonalization accumulates a moment drift of $\sum_i w_i x_i^2 - \frac{2}{3} = -6.362 \times 10^{-14}$. This polluted v1's `GL(448)` output by $+5.81 \times 10^{-15}$ on $C_2$ (moving it further from the exact analytical value than `GL(96)`!) and shifted `C3_pp`, `N1`, `N2`, and `c3s` by $2.6 \times 10^{-15}$ to $5.0 \times 10^{-15}$.

### Old vs. New Constants (recomputed in arbitrary-precision Python stdlib `decimal`)
All constants were recomputed in Python `decimal` (55–68 digits working precision) using two independent quadrature families—tanh–sinh ($h = 0.07$ at 60 digits; $h = 0.05$ at 68 digits) and Newton–Raphson quintic-mapped Gauss–Legendre ($N = 96$ at 55 digits), agreeing to $\le 1.26 \times 10^{-27}$—and cross-checked against two completely independent analytic integral representations from the literature (Kaiser 2011 quarter-disc integral for $N_1$, agreeing to $5.33 \times 10^{-28}$; Kaiser 2017 polar Euclidean polarization $Q_0^3$ integral for $N_2$, agreeing to $4.46 \times 10^{-20}$), the exact $C_2$ benchmark (error $2.11 \times 10^{-34}$), and raw unreduced 12D Monte Carlo.

| Constant | Old v1 Value (15 dec) | New Value (22 decimal places) | Error in Old v1 | `\|TS05 - GL96\|` |
| :--- | :--- | :--- | :--- | :--- |
| $C_2$ (benchmark) | `0.1113225182309029` (GL448) | `0.1113225182308971123503` | $+5.8 \times 10^{-15}$ | `1.14e-28` |
| $C_{3,\text{pp}}$ | `0.064062656513595` | `0.0640626565135914467974` | $+3.6 \times 10^{-15}$ | `3.33e-28` |
| $C_{3,\text{hh}}$ | `0.011510605751909` | `0.0115106057519087053516` | $+2.9 \times 10^{-16}$ | `5.57e-28` |
| $N_1 = C_{3,\text{pp}} + C_{3,\text{hh}}$ | `0.075573262265504` | `0.0755732622655001521490` | $+3.8 \times 10^{-15}$ | `8.90e-28` |
| $N_2 = C_{3,\text{ph}}$ | `0.057387912498991` | `0.0573879124989859782385` | $+5.0 \times 10^{-15}$ | `1.35e-28` |
| $c_{3,s} = \frac{5}{3}(N_1 - N_2)$ | `0.030308916277521` | `0.0303089162775236231841` | $-2.6 \times 10^{-15}$ | `1.26e-27` |
| $a^3 \rho^{8/3}$ coeff | `5.153354182995090` | `5.1533541829955230065920` | $-4.3 \times 10^{-13}$ | `2.14e-25` |
| $a^2 r_s \rho^{8/3}$ coeff | `9.020247641728457` | `9.0202476417284584256747` | $-1.4 \times 10^{-15}$ | exact |
| $a_p^3 \rho^{8/3}$ coeff | `54.121485850370732` | `54.1214858503707505540483` | $-1.9 \times 10^{-14}$ | exact |

### Terminology & precision discipline
- Removed the word **"certified"** everywhere in the title, `SOLUTION.md`, and `verify.py`. All numerical constants are now explicitly described as **22-decimal-place high-precision numerical values (NOT interval-certified bounds)**, quoting only digits with $> 500\times$ margin beyond the cross-method convergence difference ($\le 1.26 \times 10^{-27}$ for dimensionless constants, $\le 2.14 \times 10^{-25}$ for the $a^3 \rho^{8/3}$ coefficient).
- Checked against the reviewer's independent values: `C3pp = 0.06406265651359144...` and `N1 = 0.07557326226550015...` match every single digit.
- Also documented Kaiser (2011)'s 10-significant-digit $c_3 = 0.8787170548$ (refining $\delta c_3 = 2.1364746678588869 \times 10^{-8}$), Kaiser (2011) Eq. (6)'s sign typo (`[1+(s\pm\kappa)^2]` vs `[1-(s\pm\kappa)^2]`), and Kaiser (2017) Eqs. (1) & (15)'s $+1.05 \times 10^{-7}$ last-digit error ($\mathcal{N}_1 = 4.1925782946\dots$ vs `4.1925784`).

---

## Request 3: Fix Section 5 Prefactors, State $N_2$ Integral in Full, and Fix Lemma 1 Dyadic Sum ($\Delta < k_F$)

> *"3. Please fix the written derivation: the Section 5 prefactors for C2, C3pp and C3hh should read 96/pi^2, 192/pi^3 and 192/pi^3 (as in your code, not 12/pi^4, 24/pi^5 and 6/pi^5), the N2 integral needs to be stated in full, and the dyadic sum in Lemma 1 is not bounded by C Delta^(-1/2) when Delta < k_F, so correct the exponent 4.90 and the estimates that use it or give a valid proof."*

### What changed
1. **Section 5 prefactors (`SOLUTION.md`, Derivation Sec. 5):**
   - Old: $C_2$ had $\frac{12}{\pi^4}$, $C_{3,\text{pp}}$ had $\frac{24}{\pi^5}$, and $C_{3,\text{hh}}$ had $\frac{6}{\pi^5}$.
   - New: Derived explicitly with the center-of-mass/relative-momentum Jacobian $2^3 = 8$ and measure $128\pi^2 s^2 k^2 W(s, k)\,ds\,dk$, yielding the exact prefactors matching the code:
     - $C_2$: $\dfrac{96}{\pi^2}$
     - $C_{3,\text{pp}}$: $\dfrac{192}{\pi^3}$
     - $C_{3,\text{hh}}$: $\dfrac{192}{\pi^3}$
2. **Full statement and derivation of the $N_2 = C_{3,\text{ph}}$ integral (`SOLUTION.md`, Derivation Sec. 5):**
   - Added the complete 12D definition $I_{\text{ph}}$ and step-by-step reduction to the explicit 2D integral:
     $$N_2 = C_{3,\text{ph}} = \frac{3}{4\pi^3}\left[\int_0^2 dQ\left(\int_{-1}^{Q-1} (1 - z^2)\tilde{F}(Q, z)^2\,dz + \int_{Q-1}^{Q/2} Q(Q - 2z)\tilde{F}(Q, z)^2\,dz\right) + \int_2^\infty dQ \int_{-1}^1 (1 - z^2)\tilde{F}(Q, z)^2\,dz\right],$$
     with explicit transverse area weight $W_\perp(Q, z)$ and corrected variable definition $z := -\hat{\mathbf{Q}}\cdot\mathbf{h}_2/k_F \in [-1, 1]$ (fixing v1's erroneous unit-vector notation $\hat{\mathbf{Q}}\cdot\hat{\mathbf{h}}_2$).
3. **Lemma 1 dyadic sum when $\Delta < k_F$ and all downstream estimates (`SOLUTION.md`, Sec. 3–4; `verify.py`, Part 5):**
   - **Lemma 1 dyadic sum corrected:** For $\Delta = k_F^{11/10}a^{1/10} < k_F$, splitting $\sum_{j=1}^J \frac{\max(\Delta_j, k_F)^{1/2}}{\Delta_j} k_F^3$ into $\Delta_j \ge k_F$ and $\Delta \le \Delta_j < k_F$ gives $C(k_F^{5/2} + k_F^{7/2}/\Delta)$ (NOT $C k_F^3 \Delta^{-1/2}$). Squaring gives:
     - Old: $\langle \Phi_s | \mathcal{N}_> | \Phi_s \rangle \le C s^2 L^3 a^{19/10} k_F^{4.90}$, $\langle \Phi_s | \mathcal{N}_{\text{UV}} | \Phi_s \rangle \le C s^2 L^3 a^2 k_F^6/\Lambda$ (note: the old $\mathcal{N}_{\text{UV}}$ bound also omitted the dyadic shells $\delta w_j$ at $|p| \approx \Lambda > \Lambda/2$!).
     - New: $\langle \Phi_s | \mathcal{N}_> | \Phi_s \rangle \le C s^2 L^3 a^2(k_F^5 + k_F^7/\Delta^2) \le C s^2 L^3 a^{9/5} k_F^{4.80}$ and $\langle \Phi_s | \mathcal{N}_{\text{UV}} | \Phi_s \rangle \le C s^2 L^3 a^2(k_F^6/\Lambda + k_F^7/\Delta^2) \le C s^2 L^3 a^{9/5} k_F^{4.80}$.
     - Also fixed the core-piece $\tau$-integrability estimate in Lemma 1 using the sharp linear-dispersion CAR bound $\|\psi_{<,\tau,\sigma}^*\|_{\text{op}}^2 \le C\min(k_F^3, k_F/\tau)$ and $\|\psi_{>,\tau,\sigma}^*\|_{\text{op}} \le C\min(\Lambda^{3/2}, \tau^{-3/4} + k_F^{1/2}\tau^{-1/2})$, eliminating a spurious $\ln T$ divergence on $[k_F^{-2}, T]$.
   - **Lemma 2 updated consistently:**
     - Updated both $\langle \Psi_t | \mathcal{N}_{\text{UV}} | \Psi_t \rangle$ and $\langle \Psi_t | \mathcal{N}_> | \Psi_t \rangle$ to $\le C L^3 a^{9/5} k_F^{4.80}$.
     - Added the explicit smooth center-of-mass cutoff $\chi_{\text{cm}}(P)$ supported on $|P| \le \frac{3}{4}\Lambda$ to $B_{\text{UV}}$ (so $\|\psi_{\le 2\Lambda}\|_{\text{op}} \le C\Lambda^{3/2}$ and $|P/2 \pm q| \ge \frac{5}{8}\Lambda > \Lambda/2$ hold strictly) and supplied the $L^2$-Sobolev + Carlson–Beurling proof of $\sum_{j\ge 0}\Lambda_j^{3/2}\|\check{f}_{0,j}\|_{L^1} \le C a\Lambda^{-1/2}$.
     - Updated UV energy bootstrap intermediates: $F(0) \le C L^3 k_F^{6.40} \ll \|V\|_{L^1} L^3 k_F^6$, 2-body excited term $O(\|V\|_{L^1} L^3 \Lambda^3 k_F^{4.80}) = O(\|V\|_{L^1} L^3 k_F^{7.20}) \ll \|V\|_{L^1} L^3 k_F^6$, and 3-body term $O(\|V\|_{L^1}^{1/2} L^{3/2} a^{19/10}\Lambda k_F^{2.40}\sqrt{F(t)}) = O(\|V\|_{L^1}^{1/2} L^{3/2} k_F^{3.20}\sqrt{F(t)}) \ll k_F^3\sqrt{F(t)}$ (still strictly non-circular).
   - **Theorem 3 updated consistently:**
     - Using corrected Lemma 1 ($\sqrt{N(s)/L^3} \le C a^{9/10} k_F^{2.40}$): fourth-order $[Z, B_{\text{IR}}]$ bound is $C L^3 a^{39/10} k_F^{7.40}\Lambda^{3/2}/\epsilon = O(L^3 k_F^{7.45}) \gg L^3 k_F^8$ at $\alpha = 0.80, \epsilon = k_F^{1.15}$ (replacing old `7.45` $\to$ `7.40` and `7.50` $\to$ `7.45`).
     - Added the stronger parameter-free proof that **even under the ideal $N(s) \le C L^3 a^2 k_F^5$ scaling** ($\sqrt{N/L^3} \le C a k_F^{2.50}$), for every admissible $\alpha < 6/7$ and $\epsilon = o(k_F/|\ln k_F|)$ the exponent is strictly $< 7.50 + \frac{3}{2}(\frac{6}{7}) - 1 = 7.7857\dots < 8$ (while at Huang–Yang order $\rho^{7/3}$, $\Delta \sim \Lambda \gg k_F$ yields $k_F^{8.15} \ll k_F^7$, closing cleanly).
     - Fixed the `R_max = 12/eps` truncation in `verify.py` Part 5C to `R_max = 60/eps`, matching the exact stationary-phase constant $\frac{4}{\pi^2}\int_0^\infty |\widehat{\theta'}(y)|\,dy = 3.05677$ (previously truncated to `2.761`).

### Minor consistency & bibliography fixes
- Fixed Theorem 1 summary typo: overlapping smooth cutoffs fail at $O(a^2 \Lambda \rho^2) = O(k_F^{6.8})$ (matching the proof in Sec. 2 Step 2; v1 Result summary erroneously wrote $O(a^2 \Lambda^2 \rho^2)$).
- Corrected Kaiser (2011) DOI (`10.1016/j.nuclphysa.2011.05.005`, not `.04.004`) and Kaiser (2012) DOI (`10.1140/epja/i2012-12148-8`, not `-9`), and restricted `## Sources` strictly to directly opened primary sources with verified URLs/arXiv IDs/DOIs.
