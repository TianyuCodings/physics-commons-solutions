# Revision Summary for PC-003736 (Issue #11751)

All three reviewer requests from issue `#11751` (2026-12-29) have been addressed in full in the revised [`SOLUTION.md`](SOLUTION.md) and [`verify.py`](verify.py).

---

## 1. Withdrawal and Correction of the Tree-Level $s$-Wave $\eta\eta$ Unitarity Bound

- **Reviewer request:** Correct the unitarity bound for $m_\sigma = 500\,\text{MeV}$: at $\bar\lambda_3 = 0$, the contact term alone drives $\operatorname{Re} a_0(\eta\eta) \approx -0.80$ even at $\chi_2 = 0$, violating $|\operatorname{Re} a_0| \le 1/2$ independently of $\chi_2$ (only the upper side was tested), and the $\eta\eta$ threshold ($\approx 1.66\,\text{GeV}$) lies above the stated $0.8\text{–}1.2\,\text{GeV}$ matching scale; restrict or withdraw the bound and conclusions drawn from it.
- **What changed:**
  - **Before:** Section 1.2, `## Result`, Section 3.3, `## Verification`, and `## Comparison with known results` imposed $\max_{s > 4m_\eta^2} \operatorname{Re} a_0^{\eta\eta}(s) \le 1/2$ as an upper bound $\chi_2 \le 10.91$ ($b \le 0.281$) for $m_\sigma = 400\,\text{MeV}$ and $\chi_2 \le 12.14$ ($b \le 0.312$) for $m_\sigma = 500\,\text{MeV}$, and used this bound as evidence against $|Q| \ge 2$ dominance.
  - **After:** We **withdrew the $s$-wave $\eta\eta$ unitarity bound and all exclusion conclusions drawn from it** throughout `SOLUTION.md` and `verify.py`.
  - **Added two-sided perturbative-validity diagnostic (Section 1.2 & `verify.py` Pass 1B):** We explicitly check both sides of $|\operatorname{Re} a_0(s)| \le 1/2$ and verify:
    1. At $\bar\lambda_3 = 0$ and $m_\sigma = 500\,\text{MeV}$ ($D = 26.80$), the non-anomalous contact term alone gives $\operatorname{Re} a_0^{\eta\eta}(s\to\infty) = -3D/(32\pi) = -0.7997 < -1/2$ even at $\chi_2 = 0$, violating $|\operatorname{Re} a_0^{\eta\eta}| \le 1/2$ on the negative side independently of $\chi_2$ whenever $m_\sigma > 403.91\,\text{MeV}$.
    2. Even at $m_\sigma = 400\,\text{MeV}$ (where $-3D/(32\pi) = -0.4892$ barely clears $-1/2$), the strictly $\chi_2$-independent $I=0$ $\pi\pi \to \pi\pi$ channel already gives $\operatorname{Re} a_0^{I=0,\pi\pi}(\sqrt{s} = 1.0\,\text{GeV}) = -0.6805$ ($-1.1236$ at $m_\sigma = 500\,\text{MeV}$) and asymptotic contact amplitude $-5D/(32\pi) = -0.8153$ ($-1.3328$ at $500\,\text{MeV}$; critical $m_\sigma = 324.31\,\text{MeV}$).
    3. The $\eta\eta$ threshold $2m_\eta = 1.6621\,\text{GeV}$ (and the attractive $t,u$-channel $\sigma$-exchange peak at $\sqrt{s} \approx 1.73\text{–}1.80\,\text{GeV}$) lies strictly above the stated EFT matching scale $\Lambda \in [0.8, 1.2]\,\text{GeV}$.
    4. Loss of tree-level partial-wave unitarity is explicitly reframed as a strong-coupling diagnostic ($g_{\sigma\eta\eta} = 8.75\text{–}9.72\,\text{GeV}$ at $b = 0.5$), not an exclusion of large $\chi_2$. The exact tree-level vertex identities, Adler zero, exact $\delta\mathcal{M}_{\pi\pi\to\eta\eta}(s)$, and independent global BFB/CP-stability bounds (Theorem 1.3) remain intact.

---

## 2. Single Consistent Fourier-Harmonic Definition of $\chi_2$ for Finite-$(T, \mu_q)$ Nucleon Results

- **Reviewer request:** Use one definition of $\chi_2$ for the finite-$T$ and finite-$\mu_q$ nucleon results instead of the harmonic-contaminated local derivative of old Eqs. (30)–(32); revise the saturation-density values ($\approx 196$ vs. $60$ for $r_\eta = 0.3$), finite-$(T,\mu_q)$ values ($\approx 0.79$ vs. $1.8\times 10^{-4}$ at $T = 50\,\text{MeV}, \mu_q = 100\,\text{MeV}$), nonzero $T = 0$ shift below onset, exponential-suppression law, and Silver Blaze statement for $\chi_2$ accordingly.
- **What changed:**
  - **Unified definition (Section 2.1, Eq. (18)–(19) & Section 2.4, Eq. (29)):** All of Pillar 2 (1-loop mesonic thermal shift, multi-harmonic 4D LPA FRG, and 1-loop chiral-nucleon-meson finite-$(T,\mu_q)$ evaluation) now uses **one single definition**: the exact $U(1)_A$-orbit cosine Fourier harmonic
    $$c_n(s; T, \mu_q) = \frac{1}{\pi}\int_0^{2\pi} V(s, \phi; T, \mu_q)\cos(n\phi)\,d\phi, \qquad \chi_n = -\frac{c_n}{2(s^2/4)^n} \quad \Bigl(\chi_1 = -\frac{2c_1}{s^2},\; \chi_2 = -\frac{8c_2}{s^4}\Bigr).$$
    The harmonic-contaminated local-derivative formulas (old Eqs. (30)–(32)) for $\Delta\chi_{1,2}^{\text{nuc}}$ have been removed.
  - **Revised saturation-density values ($T = 0$, $n_0 = 0.16\,\text{fm}^{-3}$, $k_F = 263.0\,\text{MeV}$, $\mu_q = 325.0\,\text{MeV}$):**
    - $r_\eta = 0.3$: $\Delta\chi_2^{\text{nuc}}$ revised from $+60.30$ to **$+195.78$**, and $\Delta\chi_1^{\text{nuc}}$ from $-0.5809\,\text{GeV}^2$ to **$-1.3184\,\text{GeV}^2$**.
    - $r_\eta = 0.5$: $\Delta\chi_2^{\text{nuc}}$ revised from $+40.96$ to **$+115.51$**, and $\Delta\chi_1^{\text{nuc}}$ from $-0.4032\,\text{GeV}^2$ to **$-0.8159\,\text{GeV}^2$**.
    - Verified between adaptive quadrature and 2048-point FFT to $2.5\text{–}5.8\times 10^{-16}$, and verified that the full infinite harmonic sum $-\frac{4}{f_\pi^2}\sum_{n=1}^\infty n^2 c_n^{\text{nuc}}$ reproduces the exact $\phi = 0$ physical mass-splitting shift $\Delta m_{\eta,0}^2 = -8 g_1 g_2 F_0'(M_N^2) = -0.1187\,\text{GeV}^2$ ($r_\eta = 0.3$) / $-0.0978\,\text{GeV}^2$ ($r_\eta = 0.5$).
  - **Revised Silver Blaze statement & nonzero $T = 0$ sub-onset shift (Section 2.4, Eq. (30)):**
    - **Before:** Stated unconditionally that $\chi_{1,2}(0, \mu_q) \equiv \chi_{1,2}(0, 0)$ for all $|\mu_q| < M_N/3 \approx 313\,\text{MeV}$.
    - **After:** Explicitly separates physical $\theta = 0$ vacuum observables at $\phi = 0$ (which obey exact Silver Blaze up to $\mu_q^{\text{onset}} = (M_N - B_{\text{nm}})/3 \approx 308\,\text{MeV}$, or $M_N/3 = 313.0\,\text{MeV}$ for free nucleons) from the global $U(1)_A$-orbit Fourier harmonics $\chi_n(0, \mu_q)$ (which sample the full circle $\phi \in [0, 2\pi)$ where $M_N(\phi)$ drops to $M_{N,\min} = |r_\eta| M_N$ at $\phi = \pi$). Consequently, at $T = 0$, $\Delta\chi_2^{\text{nuc}}(0, \mu_q) \equiv 0$ holds strictly only for $|\mu_q| \le \mu_{q,\text{orb}} \equiv |r_\eta| M_N/3$ ($93.9\,\text{MeV}$ for $r_\eta = 0.3$; $156.5\,\text{MeV}$ for $r_\eta = 0.5$). In the intermediate window $\mu_{q,\text{orb}} < |\mu_q| < M_N/3$, an off-vacuum Fermi-sea arc opens around $\phi = \pi$, giving a nonzero $T = 0$ shift turning on cubically as $\Delta\chi_2^{\text{nuc}}(0, \mu_q) \sim \frac{8 M_{N,\min}^2}{3\pi^2 f_\pi^5\sqrt{g_1 g_2}}(3|\mu_q| - M_{N,\min})^3$ ($+0.00406$ at $100\,\text{MeV}$, $+3.953$ at $150\,\text{MeV}$, $+29.53$ at $200\,\text{MeV}$, $+90.32$ at $250\,\text{MeV}$, $+166.85$ at $300\,\text{MeV}$ for $r_\eta = 0.3$), while the infinite sum over all harmonics cancels identically at $\phi = 0$ ($\sum_{n=0}^\infty c_n = 0$, $\sum_{n=1}^\infty n^2 c_n = 0$, verified up to $N = 1000$), preserving physical $\theta = 0$ Silver Blaze. Also notes the model dependence of $M_{N,\min}$ in the pure-Yukawa ansatz without a chirally invariant mass core $M_0$.
  - **Revised finite-$(T, \mu_q)$ values and exponential-suppression law (Section 2.4, Eq. (31) & table):**
    - **Before:** Quoted $K_0(M_N/T)[\cosh(3\mu_q/T) - 1]$ controlled by $M_N(0) = 939\,\text{MeV}$, giving $+1.76\times 10^{-4}$ at $T = 50\,\text{MeV}, \mu_q = 100\,\text{MeV}$ and $+1.13$ at $T = 80\,\text{MeV}, \mu_q = 200\,\text{MeV}$ ($r_\eta = 0.3$).
    - **After:** Derived the exact Boltzmann Fourier integral $\frac{64 T^2}{\pi^3 f_\pi^4}[\cosh(3\mu_q/T)-1]\int_0^\pi M_N(\phi)^2 K_2(M_N(\phi)/T)\cos(2\phi)\,d\phi$ and its $T \to 0$ Laplace asymptotic $\frac{32 M_{N,\min}^2 T^3}{\pi^2 f_\pi^5\sqrt{g_1 g_2}}e^{-M_{N,\min}/T}[\cosh(3\mu_q/T)-1]$, showing exponential suppression holds only for $3|\mu_q| < M_{N,\min}$ and is controlled by $M_{N,\min} = |r_\eta| M_N$. Updated all quoted numbers (for $r_\eta = 0.3$: **$+0.7887$** at $T = 50\,\text{MeV}, \mu_q = 100\,\text{MeV}$; $+2.755$ at $T = 80, \mu_q = 100$; $+42.90$ at $T = 80, \mu_q = 200$; $+47.72$ at $T = 100, \mu_q = 200$; plus full table for $r_\eta = 0.3$ and $0.5$).

---

## 3. Weakening Overclaims Against $|Q| \ge 2$ Dominance & Conditional FRG UV Scan

- **Reviewer request:** Weaken the claim of strong quantitative evidence against $|Q| \ge 2$ dominance: loss of tree-level unitarity signals strong coupling rather than excluding it, and the FRG share depends on the undetermined UV input $\chi_2(\Lambda)$, so present it as a conditional, model-dependent estimate.
- **What changed:**
  - **Before:** `## Result`, Section 2.3, and Section 3.3 claimed "strong quantitative evidence **against** $|Q| \ge 2$ dominance" and called $|Q|\ge 2$ "decisively subdominant" based on the withdrawn unitarity bound and FRG runs restricted to $\chi_2(\Lambda) \in \{0, 1.852, 5.0\}$.
  - **After:** Removed all claims of "strong quantitative evidence against $|Q|\ge 2$ dominance" and "decisively subdominant" throughout `SOLUTION.md`. Explicitly reframed:
    1. Tree-level partial-wave unitarity breakdown signals strong coupling / breakdown of perturbative meson EFT rather than excluding $|Q|\ge 2$ dominance.
    2. The purely mesonic 4D LPA FRG share $f_{|Q|\ge 2}(0)$ is presented explicitly as a **conditional, model-dependent mesonic renormalization estimate** depending on the undetermined gluonic/quark UV input $\chi_2(\Lambda)$ at $\Lambda \sim 1\,\text{GeV}$.
    3. Expanded the FRG calculation and verification table across the full stable UV range $\chi_2(\Lambda) \in [0, 23]$ (for $m_\sigma = 500\,\text{MeV}$ and $[0, 20]$ for $m_\sigma = 400\,\text{MeV}$), explicitly showing both $|Q|=1$-dominated IR outcomes ($f_{|Q|\ge 2}(0) = 6.6\%\text{–}13.0\%$ for $\chi_2(\Lambda) \in [0, 1.852]$) and $|Q|\ge 2$-dominated IR outcomes ($f_{|Q|\ge 2}(0) = 49.9\%\text{–}50.5\%$ at $\chi_2(\Lambda) = 15$, $61.9\%\text{–}62.1\%$ at $\chi_2(\Lambda) = 20$, and $68.7\%$ at $\chi_2(\Lambda) = 23$). Mesonic fluctuations alone neither generate $|Q|\ge 2$ dominance from a $|Q|=1$-dominated UV action nor prevent it if $\chi_2(\Lambda) \gtrsim 15$ is generated above $\Lambda \sim 1\,\text{GeV}$.
    4. Retained the Pillar 3 open-subvolume conclusion in properly narrowed form: large open-patch variance $\langle Q_{\mathcal{V}_\chi}^2\rangle \sim 2$ at $R \sim 1\,\text{fm}$ is dominated by boundary fluctuations controlled by $\chi_{\text{quench}} = \frac{1}{4}f_\pi^2 m_{\eta,0}^2$, which is blind to the $\chi_1/\chi_2$ split and therefore does not by itself distinguish $|Q|\ge 2$ from $|Q|=1$ dominance.

---

## 4. Minor Additional Audit Cleanups

- Replaced raw TeX source line numbers previously mislabeled as equation numbers (`Eq. (406)`/`Eq. (487)` of arXiv:1511.02867 and `Eq. (247)` of arXiv:2603.04116) with their actual section/equation labels (`Sec. 2.1 \label{eq:l7}`, `Sec. 2.2 \label{eq:VaNLO}`, `Appendix A`, and `Sec. II / Table I`), verified directly against the downloaded arXiv TeX sources.
- Re-verified every single citation in `## Sources` directly against downloaded arXiv TeX/abstract sources and verified `verify.py` under both single-threaded (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`) and default-threaded `python3 -W error` runs (12.9 s, exit code 0, zero warnings).
